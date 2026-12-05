using System;
using UnityEngine;

namespace LT
{
    /// All collecting, depositing and signature moves.
    [DefaultExecutionOrder(0)]
    public class Tools : MonoBehaviour
    {
        public static Tools I;
        public int slot;
        public float work, swing, charge, pound, over, throwT = 9, lookClick;
        public bool slamming, aimRally, atGus, overSpun;
        public readonly float[] cd = new float[5];
        public Vector3 hit;
        public bool hasHit;
        public float arc;
        public int arcZone;
        public bool depositing;
        float grabAcc, tickAcc, flyAcc, depAcc, fullTip;
        bool scooped, rallyHeld;
        float swingLen = 1;
        AudioHandle suck, shred;
        double flowing;
        public static readonly Stat[] SigStat = { Stat.UArmful, Stat.UHeave, Stat.UPound, Stat.UOverload, Stat.URally },
                                      CdStat = { Stat.ArmfulCd, Stat.HeaveCd, Stat.PoundCd, Stat.OverCd, Stat.RallyCd };
        public static readonly string[] SigName = { "ARMFUL", "HEAVE", "GROUND POUND", "OVERLOAD", "RALLY" };
        static readonly Stat[] UnlockStat = { Stat.Count, Stat.UBucket, Stat.UShovel, Stat.UVacuum, Stat.UDrones };
        void Awake() => I = this;
        public bool Owned(int s) => s == 0 || Game.I.St.Has(UnlockStat[s]);
        public bool SigOwned(int s) => Game.I.St.Has(SigStat[s]);
        public float CdFrac(int s) => Mathf.Clamp01(cd[s] / Mathf.Max(.1f, Game.I.St.F(CdStat[s])));
        public bool UsesBag => slot >= 1 && slot <= 3;
        Game G => Game.I;
        Player P => Player.I;
        ViewModel VM => ViewModel.I;
        /// Looking slows down a little when a controller is pointing at something worth pointing at.
        public bool Sticky => World.I && (World.I.focus != null || World.I.Pointed(P.Aim, 2.2f));

        public void Select(int s)
        {
            if (s == slot || !Owned(s))
            {
                if (!Owned(s)) Sfx.Play("deny", .5f);
                return;
            }
            slot = s;
            swing = 0;
            charge = 0;
            work = 0;
            pound = 0;
            Sfx.Play("swap", .5f);
        }
        void Update()
        {
            if (!G || !G.playing || Time.deltaTime <= 0) return;
            float dt = Mathf.Min(Time.deltaTime, .1f);
            int s = In.Slot;
            if (s >= 0) Select(s);
            int cy = In.Cycle;
            if (cy != 0)
            {
                int k = slot;
                for (int i = 0; i < 5; i++)
                {
                    k = (k + cy + 5) % 5;
                    if (Owned(k)) break;
                }
                Select(k);
            }
            float warp = G.Mult("warp");
            for (int i = 0; i < 5; i++)
                if (cd[i] > 0)
                {
                    cd[i] -= dt * warp;
                    if (cd[i] <= 0)
                    {
                        cd[i] = 0;
                        Sfx.Play("ready", .5f);
                    }
                }
            throwT += dt;
            lookClick = Mathf.Max(0, lookClick - dt);
            fullTip -= dt;
            float reach = G.St.F(Stat.Reach) + .5f;
            if (slot == 3) reach = G.St.F(Stat.VacRange) + 1;
            if (slot == 4) reach = 60;
            hasHit = Pile.I.Raycast(P.Aim, reach, out hit) && (Pile.I.CountAt(hit.x, hit.z) > 0 || Near(ref hit));
            var gus = Shredder.I;
            atGus = gus && gus.Aimed(P.Aim);
            bool want = In.Fire && !P.riding;
            float tw = 0;
            depositing = false;
            if (want && atGus && G.hand.count + G.bag.count > 0)
            {
                Deposit(dt);
            }
            else if (want && !atGus && World.I && World.I.TryClick(P.Aim, In.FireDown))
            {
                lookClick = .3f;
            }
            else
                switch (slot)
                {
                case 0:
                    if (want) Hands(dt);
                    break;
                case 1:
                    if (want && hasHit)
                    {
                        if (Room())
                        {
                            tw = 1;
                            Continuous(dt, G.St[Stat.BucketRate], G.St.F(Stat.BucketWidth), 9, 10);
                        }
                    }
                    break;
                case 2:
                    Shovel(dt, want);
                    break;
                case 3:
                    if (want && (hasHit || over > 0)) tw = 1;
                    if (want && hasHit && Room())
                    {
                        In.Rumble(.08f, over > 0 ? .3f : .12f, .08f);
                        Continuous(dt, G.St[Stat.VacRate] * (over > 0 ? G.St[Stat.OverPower] : 1), G.St.F(Stat.VacWidth), 24,
                                   150);
                        G.S.Inc("vacsec", dt);
                    }
                    break;
                }
            if (!depositing)
            {
                depAcc = 0;
                if (gus) gus.Feeding(false);
            }
            work = Mathf.Lerp(work, tw, 1 - Mathf.Exp(-9 * dt));
            Loops();
            Signature(dt);
        }
        bool Near(ref Vector3 h)
        {
            for (int i = 1; i < 18; i++)
            {
                float a = i * 2.4f, r = .17f * Mathf.Sqrt(i);
                float x = h.x + Mathf.Cos(a) * r, z = h.z + Mathf.Sin(a) * r;
                if (Pile.I.CountAt(x, z) > 0 && Mathf.Abs(Pile.I.HeightAt(x, z) - h.y) < 1)
                {
                    h = new Vector3(x, Pile.I.HeightAt(x, z), z);
                    return true;
                }
            }
            return false;
        }
        AudioHandle jetS;
        void Loops()
        {
            jetS ??= Sfx.Loop("jet");
            jetS.Set(Player.I.jetting ? .5f : 0, .9f + Player.I.Speed01 * .2f);
            suck ??= Sfx.Loop("vacuum");
            shred ??= Sfx.Loop("grind");
            suck.Set(slot == 3 ? work * .8f : 0, (over > 0 ? 1.35f : 1) * (.9f + work * .12f));
            shred.Set(depositing ? .75f : 0, Shredder.I ? .92f + Shredder.I.heat * .25f : 1);
        }
        bool Room()
        {
            if (G.BagRoom > 0) return true;
            Full("Bag's full. Gus is hungry.");
            return false;
        }
        void Full(string t)
        {
            if (fullTip > 0) return;
            fullTip = 9;
            Game.Say(t, 3);
            Sfx.Play("deny", .6f);
        }

        // ---------------- collecting ----------------
        void Hands(float dt)
        {
            if (!hasHit)
            {
                grabAcc = Mathf.Min(grabAcc, .5f);
                return;
            }
            if (G.HandRoom <= 0)
            {
                Full("My paws are full. Take it to Gus!");
                return;
            }
            G.FlowTick();
            grabAcc += dt * G.St.F(Stat.GrabSpeed) * G.CollectMult;
            if (grabAcc < 1) return;
            int n = Mathf.Min((int)grabAcc, 8);
            grabAcc -= n;
            long amt = Math.Max(1, (long)Math.Round(G.St[Stat.GrabSize] * n));
            amt = Math.Min(amt, G.HandRoom);
            var h = Pile.I.Take(hit, .12f + .10f * Mathf.Log10(amt + 1), amt);
            if (h.count == 0) return;
            h.count = Math.Min(h.count, long.MaxValue);
            G.hand.Add(h);
            G.S.Inc("grab", n);
            VM.Grab(hit);
            In.Rumble(.05f, .22f, .06f);
            Fly.Send(hit + Vector3.up * .05f, .12f, VM.HandAnchor, Vector3.zero,
                     Mathf.Clamp(1 + (int)Mathf.Log(h.count, 3), 1, 14), h.denom, h.gold, .30f, .16f, .95f, .55f);
            Sfx.Play("grab", .8f, .10f);
            if (h.gold) Vfx.Spark(hit, 4, Vfx.Gold);
            if (h.count > 50) Vfx.Dust(hit, 2, new Color(.5f, .85f, .35f, .25f), .8f, .4f);
        }
        void Continuous(float dt, double rate, float width, float ticksPerSec, int vis)
        {
            G.FlowTick();
            tickAcc += dt;
            if (tickAcc < 1 / ticksPerSec) return;
            float t = Mathf.Min(tickAcc, .2f);
            tickAcc = 0;
            long amt = Math.Min(G.BagRoom, Math.Max(1, (long)(rate * t * G.CollectMult)));
            var h = Pile.I.Take(hit, width, amt, true);
            if (h.count == 0) return;
            G.bag.Add(h);
            bool v = slot == 3;
            var to = v ? VM.Nozzle : VM.BagAnchor;
            flyAcc += vis * t * (over > 0 ? 2 : 1);
            int n = (int)flyAcc;
            flyAcc -= n;
            Fly.Send(hit, width * .85f, to, Vector3.zero, n, h.denom, h.gold, v ? .62f : .34f, v ? .3f : .45f, v ? 1.75f : 1.1f,
                     v ? .55f : .7f, v ? .85f : 0);
            if (UnityEngine.Random.value < .5f) Vfx.Dust(hit, 1, new Color(.5f, .9f, .4f, .22f), 1.4f, .8f, .7f);
            if (UnityEngine.Random.value < .25f) Vfx.Confetti(hit, 2, Vector3.up * 2, 1.5f, .05f, 1.2f, true);
            if (h.gold) Vfx.Spark(hit, 2, Vfx.Gold, 2.5f);
            if (!v) Sfx.Play("scoop", .5f, .12f);
        }
        void Shovel(float dt, bool want)
        {
            if (swing <= 0)
            {
                if (!want || !hasHit || pound > 0 || !Room()) return;
                swing = .001f;
                scooped = false;
                swingLen = 1 / (G.St.F(Stat.ScoopSpeed) * G.CollectMult);
                Sfx.Play("swing", .45f, .1f);
            }
            G.FlowTick();
            swing += dt / swingLen;
            if (!scooped && swing > .38f)
            {
                scooped = true;
                if (hasHit)
                {
                    long amt = Math.Min(G.BagRoom, (long)G.St[Stat.ScoopSize]);
                    var h = Pile.I.Take(hit, G.St.F(Stat.ScoopWidth), amt);
                    G.bag.Add(h);
                    Spray(h, 26, G.St.F(Stat.ScoopWidth));
                    VM.Kick(new Vector3(0, -.25f, -.5f));
                    P.Shake(.2f);
                    Sfx.Play("dig", .9f, .08f);
                }
            }
            if (swing >= 1)
            {
                swing = 0;
                if (want && hasHit && G.BagRoom > 0)
                {
                    float carry = 0;
                    swing = .001f + carry;
                    scooped = false;
                    swingLen = 1 / (G.St.F(Stat.ScoopSpeed) * G.CollectMult);
                }
            }
        }
        void Spray(Haul h, int n, float w)
        {
            if (h.count == 0) return;
            Fly.Send(hit, w * .8f, VM.BagAnchor, Vector3.zero, n, h.denom, h.gold, .55f, 1.1f, 1.15f, .8f);
            Vfx.Dust(hit, 6, new Color(.5f, .9f, .4f, .28f), 2.6f, 1f);
            Vfx.Confetti(hit, 14, Vector3.up * 3.2f, 2f, .06f, 1.6f, true);
            if (h.gold) Vfx.Spark(hit, 14, Vfx.Gold, 3.5f, .2f);
        }

        // ---------------- depositing ----------------
        void Deposit(float dt)
        {
            depositing = true;
            In.Rumble(.16f, .06f, .08f);
            G.FlowTick();
            G.flow = Mathf.Max(0, G.flow - dt * .02f);
            var gus = Shredder.I;
            gus.Feeding(true);
            double shredMult = G.Mult("shred"), cap = G.HandCap + (G.St.Has(Stat.UBucket) ? G.BagCap : 0),
                   dep = Math.Max(.7, 5.0 / (G.St[Stat.ShredSpeed])) / shredMult;
            double rate = Math.Max(cap / dep, 6 * G.St[Stat.DropSpeed] * shredMult);
            depAcc += (float)dt;
            double due = rate * depAcc;
            if (due < 1 || depAcc < .07f) return;
            depAcc = 0;
            long n = (long)Math.Max(1, due);
            bool first = G.hand.count > 0;
            var l = first ? G.hand.Take(n) : G.bag.Take(n);
            long extra = n - l.count;
            Feed(l, first);
            if (extra > 0 && first && G.bag.count > 0) Feed(G.bag.Take(extra), false);
            VM.Toss();
        }
        void Feed(Load l, bool fromHand)
        {
            if (l.count <= 0) return;
            var gus = Shredder.I;
            int vis = Mathf.Clamp(1 + (int)(Mathf.Log(l.count, 2.6f)), 1, 12);
            var from = P.cam.transform.TransformPoint(new Vector3(fromHand ? -.15f : .15f, -.28f, .7f));
            Fly.Send(from, .08f, gus.mouth, UnityEngine.Random.insideUnitSphere * .3f, vis, l.denom, l.gold, .34f, .55f, .8f, 1);
            G.Shred(l, gus.mouth.position);
            gus.Chew(l.count, l.gold);
        }
        public void DumpBag(float mult, bool hands)
        {
            var l = G.bag.Take(G.bag.count);
            if (hands)
            {
                var h = G.hand.Take(G.hand.count);
                l.count += h.count;
                l.value += h.value;
            }
            if (l.count == 0) return;
            l.value *= mult;
            G.Shred(l, Shredder.I.mouth.position);
            Shredder.I.Chew(l.count, l.gold, true);
        }

        // ---------------- signature moves ----------------
        void Used(int s)
        {
            cd[s] = G.St.F(CdStat[s]);
            G.S.Inc("sig");
            G.flow = G.St.F(Stat.FlowMax);
            G.flowIdle = 0;
            Game.Dirty();
        }
        void Signature(float dt)
        {
            if (over > 0)
            {
                over -= dt;
                if (over <= 0)
                {
                    cd[3] = G.St.F(Stat.OverCd);
                    Sfx.Play("steam");
                }
            }
            aimRally = false;
            if (slot > 4 || !SigOwned(slot))
            {
                charge = 0;
                return;
            }
            bool alt = In.Alt, down = In.AltDown, ready = cd[slot] <= 0 && !P.riding;
            if (down && !ready && slot != 3) Sfx.Play("deny", .4f);
            switch (slot)
            {
            case 0:
                if (down && ready && hasHit)
                {
                    long a = (long)Math.Max(2, G.St[Stat.HandCap] * G.St[Stat.ArmfulSize]);
                    var h = Pile.I.Take(hit, .5f + .08f * Mathf.Log10(a), a);
                    if (h.count == 0) break;
                    G.hand.Add(h);
                    VM.Hug();
                    Used(0);
                    Fly.Send(hit, .6f, VM.HandAnchor, Vector3.zero, 40, h.denom, h.gold, .6f, .5f, 1, .6f);
                    Vfx.Confetti(hit, 26, Vector3.up * 3, 2, .06f, 1.6f, true);
                    Vfx.Ring(hit, Vfx.Mint, 3);
                    Sfx.Play("hug");
                    P.Shake(.3f);
                }
                break;
            case 1:
                if (alt && ready && G.bag.count + G.hand.count > 0)
                {
                    if (charge <= 0) arc = 0;
                    charge = Mathf.MoveTowards(charge, 1, dt * 5);
                    arc += dt * .95f;
                    float v = Mathf.PingPong(arc, 1);
                    arcZone = v > .66f && v < .82f ? 2 : v > .46f && v < .93f ? 1 : 0;
                }
                else if (charge > 0)
                {
                    if (!alt) Heave();
                    charge = 0;
                }
                break;
            case 2:
                if (pound <= 0 && down && ready)
                {
                    pound = .01f;
                    slamming = false;
                    P.vel.y = 8.5f;
                    P.grounded = false;
                    Sfx.Play("jump");
                }
                if (pound > 0)
                {
                    pound += dt * 3.2f;
                    if (!slamming && pound > 1 && (P.vel.y < 1.2f))
                    {
                        slamming = true;
                        P.vel.y = -24;
                        Sfx.Play("whoosh");
                    }
                    if (slamming)
                    {
                        P.vel.y = Mathf.Min(P.vel.y, -18);
                        if (P.grounded) Slam();
                    }
                    if (pound > 8)
                    {
                        pound = 0;
                        slamming = false;
                    }
                }
                break;
            case 3:
                if (down && ready && over <= 0)
                {
                    over = G.St.F(Stat.OverTime);
                    G.S.Inc("sig");
                    Sfx.Play("overload");
                    P.Shake(.4f);
                    Game.Big("OVERLOAD", "Ignore the light.");
                }
                break;
            case 4:
                if (alt && ready && hasHit)
                {
                    aimRally = true;
                    rallyHeld = true;
                }
                else if (rallyHeld)
                {
                    rallyHeld = false;
                    if (!alt && ready && hasHit)
                    {
                        Flock.I.Rally(hit);
                        VM.Whistle();
                        Used(4);
                        Sfx.Play("whistle");
                        Vfx.Ring(hit, Vfx.Gold, 6, 1);
                    }
                }
                break;
            }
        }
        void Heave()
        {
            int z = arcZone;
            throwT = 0;
            var gus = Shredder.I;
            var from = P.cam.transform.TransformPoint(new Vector3(.1f, .1f, 1));
            float d = Vector3.Distance(from, gus.mouth.position);
            Sfx.Play("whoosh");
            if (z == 0)
            {
                cd[1] = G.St.F(Stat.HeaveCd) * .35f;
                G.S.Inc("sig");
                Game.Say("Airball! The bag boomeranged back. Let go in the gold.", 3);
                return;
            }
            long n = G.bag.count;
            bool gold = G.bag.gold;
            float time = .7f + d * .022f, mult = z == 2 ? G.St.F(Stat.HeavePay) : 1;
            Fly.Send(from, .35f, gus.mouth, Vector3.zero, 90, G.bag.denom, gold, time, 3 + d * .16f, 1.2f, 1.1f);
            var l = G.bag.Take(n);
            var h = G.hand.Take(G.hand.count);
            l.count += h.count;
            l.value = (l.value + h.value) * mult;
            Used(1);
            if (l.count > 0) StartCoroutine(Land(l, time, z == 2));
        }
        System.Collections.IEnumerator Land(Load l, float t, bool perfect)
        {
            inFlight = l;
            yield return new WaitForSeconds(t);
            inFlight = default;
            var m = Shredder.I.mouth.position;
            G.Shred(l, m);
            Shredder.I.Chew(l.count, l.gold, true);
            if (perfect)
            {
                Game.Big("NOTHING BUT TEETH", "+" + Num.Pct(G.St[Stat.HeavePay] - 1) + " trick-shot bonus");
                Vfx.Jackpot(m + Vector3.forward);
            }
        }
        public Load inFlight;
        void Slam()
        {
            pound = 0;
            slamming = false;
            var at = P.transform.position + P.transform.forward * .8f;
            at.y = Pile.I.HeightAt(at.x, at.z);
            Used(2);
            P.Shake(1);
            Sfx.Play("slam");
            Vfx.Ring(at, Vfx.Mint, 9, .6f);
            Vfx.Dust(at, 12, new Color(.6f, .9f, .5f, .2f), 7, 1.2f, .8f);
            hit = at;
            long a = Math.Min(G.BagRoom, (long)(G.St[Stat.ScoopSize] * G.St[Stat.PoundSize]));
            var h = Pile.I.Take(at, 2.6f, a);
            if (h.count == 0) return;
            G.bag.Add(h);
            Fly.Send(at, 2.4f, VM.BagAnchor, Vector3.zero, 160, h.denom, h.gold, .9f, 2.8f, 1.3f, .9f);
            Vfx.Confetti(at, 60, Vector3.up * 5, 3.5f, .07f, 2.2f, true);
        }
    }
}
