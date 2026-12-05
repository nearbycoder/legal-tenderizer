using System.Collections.Generic;
using System.IO;
using UnityEngine;

namespace LT
{
    /// Plays the real game through the input layer: used to verify pacing and that a run can be finished.
    public class Bot : MonoBehaviour
    {
        public static string LogPath;
        public float skill = 1;
        int mode;
        Vector3 goal, lastP;
        float miss, stuckT, modeT, shopT, logT, aimT;
        public int stucks, trips, rescues;
        float seenTask = -1;
        readonly HashSet<string> seen = new HashSet<string>();
        Vector3 aim;
        int startDel;
        public static Bot Run(string log)
        {
            LogPath = log;
            File.WriteAllText(log, "");
            In.Bot = true;
            return new GameObject("Bot").AddComponent<Bot>();
        }
        static void Log(string s) => File.AppendAllText(LogPath, $"[{Num.Time(Game.I.S.played)}] {s}\n");
        static readonly string[] Marks = { "grip",   "armful", "bucket", "heave", "jet",  "shovel",
                                           "drones", "pound",  "vac",    "rally", "pump", "overload" };
        void Update()
        {
            var g = Game.I;
            var p = Player.I;
            var t = Tools.I;
            if (!g.playing) return;
            float dt = Time.deltaTime;
            In.bFire = In.bAlt = In.bJump = In.bSprint = false;
            In.bMove = Vector2.zero;
            In.bCrouch = Director.I.task == 1;
            if (Director.I.Busy) return;
            foreach (var m in Marks)
                if (!seen.Contains(m) && g.S.Lvl(m) > 0)
                {
                    seen.Add(m);
                    Log("unlock " + m + $" left={World.I.TotalLeft / 1e9:P1}");
                }
            if (Director.I.task != seenTask)
            {
                seenTask = Director.I.task;
                Log("task " + Director.I.Current?.text);
            }
            logT -= dt;
            if (logT < 0)
            {
                logT = 120;
                Log($"left={World.I.TotalLeft / 1e9:P2} lvl={g.S.level} ${Num.Short(g.S.money)} rate=${Num.Short(g.recentRate)}/s trips={trips} stuck={stucks} rescue={rescues} y={p.transform.position.y:0.0} notes={g.S.Get("note")} relics={g.S.relics.Count} chests={g.S.Get("chest")} boosts={g.S.Get("boost")} ach={g.S.done.Count} drones={Flock.I.Count} gov={g.S.gov:0.000} ups={g.S.upgradesBought} slow={Num.Short(g.slowRate)} want={Num.Short(Balance.Income(g.S.upgradesBought))} bag={Num.Short(g.BagCap)} blocked={In.Blocked} hand={g.hand.count} mode={mode} pos={p.transform.position}");
            }
            shopT -= dt;
            if (shopT < 0)
            {
                shopT = 25;
                Ui.I.BuyAll();
                for (int n = 0; n < 40; n++)
                {
                    Knack pk = null;
                    foreach (var k in Content.Knacks)
                        if (g.S.CanLearn(k) &&
                            (pk == null || g.S.kn[k.index] * 3 + k.row + k.price < g.S.kn[pk.index] * 3 + pk.row + pk.price))
                            pk = k;
                    if (pk == null) break;
                    g.S.Learn(pk);
                }
                Game.Dirty();
            }
            if (g.cleared)
            {
                Finale(p);
                return;
            }
            modeT += dt;
            if (World.I.focus != null && World.I.prompt != null &&
                (World.I.prompt.StartsWith("Pocket") || World.I.prompt.StartsWith("Take") || World.I.prompt.StartsWith("Open") ||
                 World.I.prompt.StartsWith("Insert")))
            {
                In.bInteract = true;
            }
            int best = t.Owned(3) ? 3 : t.Owned(2) ? 2 : t.Owned(1) ? 1 : 0;
            double load = g.hand.count + g.bag.count;
            bool full = best == 0 ? g.HandRoom <= 0 : g.BagRoom <= 0;
            if (World.I.Bills > 0 && mode == 0 && Random.value < dt * .5f)
            {
                Look(p, World.I.BillPos, 1);
                In.bFire = true;
                return;
            }
            if (mode == 0)
            { // collect
                aimT -= dt;
                if (aimT <= 0 || Pile.I.CountAt(aim.x, aim.z) == 0)
                {
                    aimT = 5;
                    var from = p.transform.position;
                    if (from.z < -31.5f) from = new Vector3(from.x, 0, -31.2f);
                    var rnd = Random.insideUnitCircle * (Pile.I.Remaining > 3e6 ? 5 : 0);
                    if (!Pile.I.FindMoney(from + new Vector3(rnd.x, 0, Mathf.Abs(rnd.y)), out aim, 1))
                    {
                        if (load > 0)
                        {
                            mode = 1;
                            modeT = 0;
                        }
                        return;
                    }
                }
                var d = aim - p.transform.position;
                d.y = 0;
                if (d.magnitude > 1.9f)
                    Walk(p, aim, dt);
                else
                {
                    stuckT = 0;
                    Look(p, new Vector3(aim.x, Pile.I.HeightAt(aim.x, aim.z), aim.z), dt * 14);
                    miss = t.hasHit ? 0 : miss + dt;
                    if (miss > .35f) In.bMove = new Vector2(0, 1);
                    if (miss > 1.5f)
                    {
                        aimT = 0;
                        miss = 0;
                    }
                }
                In.bFire = t.hasHit && !t.atGus || d.magnitude < 2.2f;
                if (t.slot != best) In.bSlot = best;
                if (t.SigOwned(t.slot) && t.cd[t.slot] <= 0 && t.slot != 1 && t.hasHit && Random.value < dt * 2 * skill)
                    In.bAlt = true;
                if (full || (modeT > 90 && load > 0))
                {
                    mode = 1;
                    modeT = 0;
                }
                if (modeT > 120)
                {
                    modeT = 0;
                    Rescue(p);
                }
            }
            else
            { // deposit
                var gus = Shredder.I.transform.position + new Vector3(0, 0, 3.6f);
                if (load == 0 && modeT > .3f)
                {
                    mode = 0;
                    modeT = 0;
                    aimT = 0;
                    trips++;
                    if (World.I.notesHeld > 0)
                    {
                        p.Teleport(World.I.teller.position + World.I.teller.forward * 1.9f);
                        Look(p, World.I.teller.position + Vector3.up * 1.4f, 1);
                    }
                    return;
                }
                if (p.transform.position.y < -3 && p.transform.position.z > -32)
                {
                    if (World.I.seenLevel > 0 && modeT < 1)
                    {
                        World.I.Express(-1);
                        return;
                    }
                }
                Vector3 via = gus;
                if (p.transform.position.z > -31.8f) via = new Vector3(Mathf.Clamp(p.transform.position.x, -2.5f, 7), 0, -33.5f);
                var d = gus - p.transform.position;
                d.y = 0;
                if (d.magnitude > 1.2f && !t.atGus)
                    Walk(p, via, dt);
                else
                {
                    Look(p, Shredder.I.mouth.position, dt * 14);
                    In.bFire = true;
                }
                if (t.atGus) In.bFire = true;
                if (modeT > 40)
                {
                    modeT = 0;
                    Rescue(p);
                }
            }
        }
        void Look(Player p, Vector3 at, float k)
        {
            var d = at - p.cam.transform.position;
            var q = Quaternion.LookRotation(d).eulerAngles;
            float pi = q.x > 180 ? q.x - 360 : q.x;
            p.yaw = Mathf.LerpAngle(p.yaw, q.y, Mathf.Clamp01(k));
            p.pitch = Mathf.Lerp(p.pitch, pi, Mathf.Clamp01(k));
        }
        void Walk(Player p, Vector3 to, float dt)
        {
            Look(p, to + Vector3.up * .3f, dt * 10);
            var yawD = Mathf.Abs(Mathf.DeltaAngle(
                p.yaw, Quaternion
                           .LookRotation(new Vector3(to.x - p.transform.position.x, 0, to.z - p.transform.position.z) +
                                         Vector3.forward * .001f)
                           .eulerAngles.y));
            if (yawD < 60) In.bMove = new Vector2(0, 1);
            In.bSprint = true;
            stuckT += dt;
            if (stuckT > .5f)
            {
                if ((p.transform.position - lastP).magnitude < .35f)
                {
                    if (Time.frameCount % 20 < 10) In.bJump = true;
                    if (stuckT > 4)
                    {
                        stucks++;
                        stuckT = 0;
                        Rescue(p);
                    }
                }
                else
                    stuckT = 0;
                if (stuckT == 0) lastP = p.transform.position;
            }
            if (Game.I.St.Has(Stat.UJet) && to.y > p.transform.position.y + 1) In.bJump = Time.frameCount % 40 > 3;
        }
        void Rescue(Player p)
        {
            rescues++;
            Vector3 to = mode == 0 ? aim : Shredder.I.transform.position + new Vector3(0, .1f, 4.5f);
            if (mode == 0) to.y = Player.Ground(to.x, to.z) + .3f;
            p.Teleport(to);
        }
        void Finale(Player p)
        {
            if (seen.Add("cleared"))
                Log("CLEARED shredded=" + Game.I.S.shredded + " lvl=" + Game.I.S.level + " ach=" + Game.I.S.done.Count);
            if (Ending.Override == null) return;
            var nk = World.I.nickel.position;
            if (Vector3.Distance(p.transform.position, nk) > 5)
            {
                p.Teleport(new Vector3(0, -19.8f, 2));
                return;
            }
            Look(p, World.I.focus != null ? World.I.focus.Pos : new Vector3(0, -18, 8.2f), 1);
            if (Ending.Override.StartsWith("Open") && World.I.prompt != null)
            {
                In.bInteract = true;
                if (seen.Add("door")) Log("door");
            }
        }
    }
}
