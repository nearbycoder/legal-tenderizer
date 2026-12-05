using System;
using System.Collections.Generic;
using System.IO;
using UnityEngine;

namespace LT
{
    public struct Load
    {
        public long count;
        public double value;
        public int denom;
        public bool gold;
        public void Add(Haul h)
        {
            count += h.count;
            value += h.value;
            if (h.count > 0)
            {
                denom = h.denom;
                gold = h.gold;
            }
        }
        public Load Take(long n)
        {
            n = Math.Min(n, count);
            var r = new Load { count = n, value = count > 0 ? value * ((double)n / count) : 0, denom = denom, gold = gold };
            count -= n;
            value -= r.value;
            if (count == 0) value = 0;
            return r;
        }
    }
    public class Boost
    {
        public string id, name, icon;
        public float mult, left, dur;
    }

    /// Central game hub. Owns progression, carried loads, boosts and events. Everything else talks through here.
    [DefaultExecutionOrder(-100)]
    public class Game : MonoBehaviour
    {
        public static Game I { get; private set; }
        [NonSerialized]
        public GameState S;
        public Load hand, bag;
        public readonly List<Boost> boosts = new List<Boost>();
        public float flow, flowIdle;
        public bool playing, cleared;
        public static event Action<string, string, string> Toast; // icon, title, text
        public static event Action<string, string> Banner;
        public static event Action<double, bool, bool, Vector3> Paid;
        public static event Action<int> LevelUp;
        public static event Action<Achievement> Unlocked;
        public static event Action Changed;
        public static event Action<string, float, string> Tip; // small speech bubbles: text, seconds, who
        public StatSheet St => S.stats;
        double pendingCheck;
        float saveT;
        public double recentRate, slowRate;
        double rateAcc;
        float rateT;
        public static string TestDir;
        public static string Dir => TestDir ?? Application.persistentDataPath;
        public static string SaveFile => Path.Combine(Dir, "heist.json");
        static string PileFile => Path.Combine(Dir, "vault.bin");
        public static bool HasSave => File.Exists(SaveFile);
        public static bool NoSave;

        void Awake()
        {
            I = this;
            S = new GameState();
            S.Recalc();
        }
        public static void Say(string t, float s = 6, string who = "nickel") => Tip?.Invoke(t, s, who);
        public static void Notify(string i, string t, string d) => Toast?.Invoke(i, t, d);
        public static void Big(string t, string d) => Banner?.Invoke(t, d);
        public static void Dirty() => Changed?.Invoke();

        // ---- multipliers ----
        static bool Body(string id) => id == "speed" || id == "bag" || id == "frenzy";
        /// "All" boosts stack once per formula, and only lightly on physical stats, so they can't empty the vault by themselves.
        public float Mult(string id, bool all = true)
        {
            float m = 1;
            foreach (var b in boosts)
                if (b.id == id)
                    m *= b.mult;
                else if (all && b.id == "all")
                    m *= Body(id) ? 1 + (b.mult - 1) * .3f : b.mult;
            return m;
        }
        public float SpeedMult => Mult("speed");
        public float CollectMult => (1 + flow) * Mult("speed") * Mult("frenzy", false);
        public double BagCap => S.stats[Stat.BagCap] * Mult("bag");
        public double HandCap => Math.Floor(S.stats[Stat.HandCap] * Mult("bag"));
        public long BagRoom => Math.Max(0, (long)BagCap - bag.count);
        public long HandRoom => Math.Max(0, (long)HandCap - hand.count);

        public void AddBoost(string id, string name, string icon, float baseMult, float durMult = 1)
        {
            bool body = Body(id);
            float pw = St.F(Stat.BoostPower), m = 1 + (baseMult - 1) * (body ? 1 + (pw - 1) * .2f : pw),
                  d = St.F(Stat.BoostTime) * durMult;
            var b = boosts.Find(x => x.id == id);
            if (b == null)
            {
                b = new Boost { id = id };
                boosts.Add(b);
            }
            b.name = name;
            b.icon = icon;
            b.mult = Mathf.Max(b.mult, m);
            b.left = b.dur = Mathf.Max(b.left * .5f, 0) + d;
            S.Inc("boost");
            Sfx.Play("boost");
            Dirty();
        }
        public void FlowTick()
        {
            flowIdle = 0;
            flow = Mathf.Min(St.F(Stat.FlowMax), flow + Time.deltaTime * St.F(Stat.FlowMax) / 7f * St.F(Stat.FlowBuild));
        }

        // ---- income ----
        public double Price(double face) => face * S.ValueMult * Mult("money") * Mult("value", false) * S.gov;
        /// Feeds bundles to Gus. Each chunk rolls once for crit and lucky.
        public double Shred(Load l, Vector3 at, bool quiet = false)
        {
            if (l.count <= 0) return 0;
            double v = Price(l.value);
            bool crit = UnityEngine.Random.value < St[Stat.CritChance], lucky = UnityEngine.Random.value < St[Stat.LuckyChance];
            if (crit)
            {
                v *= St[Stat.CritMult];
                S.Inc("crit");
            }
            if (lucky)
            {
                v *= St[Stat.LuckyMult];
                S.Inc("lucky");
            }
            S.shredded += l.count;
            govRaw += v / S.gov;
            govIdle = 0;
            v = Soften(v);
            Earn(v);
            if (!quiet) Paid?.Invoke(v, crit, lucky, at);
            int up = S.AddXp(l.count * Math.Sqrt(l.value / Math.Max(1, l.count)));
            if (up > 0)
            {
                LevelUp?.Invoke(up);
                Sfx.Play("level");
                Dirty();
            }
            return v;
        }
        public void Earn(double v)
        {
            S.money += v;
            S.earned += v;
            rateAcc += v;
            S.Max("peak", S.money);
            if (S.Lvl("bucket") == 0) S.Max("barehands", S.earned >= 1e6 ? 1 : 0);
        }
        public bool TryBuy(Upgrade u)
        {
            if (!S.Buy(u)) return false;
            Sfx.Play("buy");
            Dirty();
            return true;
        }

        // ---- pacing governor: quietly keeps income near the authored curve, so skilled digging pays off without ending the game
        // an hour early ----
        double govRaw, govT, govIdle, credit = 60, over;
        const double Knee = 25;
        /// Soft limiter. Income up to a budget that refills with time is paid in full; anything past it still pays, with
        /// diminishing returns.
        double Soften(double v)
        {
            double want = Balance.Income(S.upgradesBought);
            if (want <= 0 || S.upgradesBought < 6) return v;
            double x = v / want, full = Math.Min(x, credit);
            credit -= full;
            x -= full;
            if (x <= 0) return v;
            double F(double o) => Knee * (Math.Pow(1 + o / Knee, .35) - 1);
            double a = F(over);
            over += x;
            return want * (full + F(over) - a);
        }
        void Govern(float dt)
        {
            double lead = Balance.Time(S.upgradesBought) * .7 / Math.Max(60, S.played);
            credit = Math.Min(credit + dt * 1.5 * (lead > 1 ? Math.Pow(lead, -3) : 1), 110);
            over *= Math.Exp(-dt / 45);
            govIdle += dt;
            if (govIdle > 70 || S.upgradesBought < 4)
            {
                if (govIdle > 70)
                {
                    govRaw = govT = 0;
                }
                return;
            }
            govT += dt;
            if (govT < 30 || govIdle > dt * 1.5f) return;
            double want = Balance.Income(S.upgradesBought);
            if (want <= 0 || govRaw <= 0) return;
            double k = Math.Min(6, Math.Pow(govRaw / govT / want, -.8)), ahead = Balance.Time(S.upgradesBought) * .66 / S.played;
            if (ahead > 1) k *= Math.Pow(ahead, -3.5);
            S.gov = Math.Exp(Math.Log(S.gov) * .45 + Math.Log(k) * .55);
            govRaw = govT = 0;
        }
        void Update()
        {
            if (!playing) return;
            float dt = Time.deltaTime;
            if (!cleared && !Director.I.Busy)
            {
                S.played += dt;
                Govern(dt);
            }
            for (int i = boosts.Count - 1; i >= 0; i--)
            {
                boosts[i].left -= dt;
                if (boosts[i].left <= 0) boosts.RemoveAt(i);
            }
            flowIdle += dt;
            if (flowIdle > St.F(Stat.FlowHold)) flow = Mathf.MoveTowards(flow, 0, dt * 2.2f);
            rateT += dt;
            if (rateT > 1)
            {
                recentRate = recentRate * .7 + rateAcc / rateT * .3;
                slowRate = slowRate * .985 + rateAcc / rateT * .015;
                rateAcc = 0;
                rateT = 0;
                CheckAchievements();
            }
            saveT += dt;
            if (saveT > 45)
            {
                saveT = 0;
                Save();
            }
        }
        public void CheckAchievements()
        {
            foreach (var a in Content.Achievements)
                if (!S.done.Contains(a.id) && a.value(S) >= a.goal)
                {
                    S.done.Add(a.id);
                    Unlocked?.Invoke(a);
                    Sfx.Play("achieve");
                }
        }

        // ---- persistence ----
        public void Save()
        {
            if (NoSave || !playing) return;
            S.Flush();
            try
            {
                var d = new SaveData { s = S,
                                       hand = hand,
                                       bag = bag,
                                       gold = Pile.I.gold,
                                       world = World.I ? World.I.Export() : null,
                                       pos = Player.I ? Player.I.transform.position : Vector3.zero,
                                       cleared = cleared };
                File.WriteAllText(SaveFile, JsonUtility.ToJson(d));
                File.WriteAllBytes(PileFile, Pile.I.Serialize());
                if (Timelapse.I) Timelapse.I.Save();
            }
            catch (Exception e)
            {
                Debug.LogWarning("save failed: " + e.Message);
            }
        }
        [Serializable]
        class SaveData
        {
            public GameState s;
            public long handC, bagC;
            public double handV, bagV;
            public Vector4[] gold;
            public string world;
            public Vector3 pos;
            public bool cleared;
            [NonSerialized]
            Load h, b;
            public Load hand
            {
                set {
                    handC = value.count;
                    handV = value.value;
                }
                get => new Load { count = handC, value = handV };
            }
            public Load bag
            {
                set {
                    bagC = value.count;
                    bagV = value.value;
                }
                get => new Load { count = bagC, value = bagV };
            }
        }
        public bool LoadGame()
        {
            try
            {
                var d = JsonUtility.FromJson<SaveData>(File.ReadAllText(SaveFile));
                S = d.s;
                if (S.up.Length != Content.Upgrades.Count) Array.Resize(ref S.up, Content.Upgrades.Count);
                if (S.kn.Length != Content.Knacks.Count) Array.Resize(ref S.kn, Content.Knacks.Count);
                S.Recalc();
                hand = d.hand;
                bag = d.bag;
                cleared = false; /* an emptied vault replays its ending */
                if (d.gold != null && d.gold.Length == 32) Pile.I.gold = d.gold;
                Pile.I.Deserialize(File.ReadAllBytes(PileFile));
                if (World.I) World.I.Import(d.world);
                if (Timelapse.I) Timelapse.I.Load();
                if (Player.I && d.pos != Vector3.zero) Player.I.Teleport(d.pos + Vector3.up * .2f);
                Dirty();
                return true;
            }
            catch (Exception e)
            {
                Debug.LogWarning("load failed: " + e.Message);
                return false;
            }
        }
        public static void WipeSave()
        {
            if (NoSave) return;
            try
            {
                File.Delete(SaveFile);
                File.Delete(PileFile);
            }
            catch
            {
            }
        }
        void OnApplicationQuit() => Save();
        // a phone or a browser tab can close the game without a word
        static bool Fickle => Application.isMobilePlatform || Application.platform == RuntimePlatform.WebGLPlayer;
        void OnApplicationPause(bool away)
        {
            if (away && Fickle) Save();
        }
        void OnApplicationFocus(bool here)
        {
            if (!here && Fickle) Save();
        }
    }
}
