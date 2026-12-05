using System;
using System.Text;
using UnityEditor;

namespace LT.EditorTools
{
    /// Abstract playthrough used to tune costs: greedy buyer, realistic trips, average boosts.
    public static class EconomySim
    {
        static readonly double[] dv = { 1, 3, 10, 34, 120 }, th = { .49, .24, .095, .023, -1 };
        public struct Trip
        {
            public double load, cyc, pay, xp;
        }
        /// One collect-and-deposit loop with the best available tool.
        public static Trip Cycle(GameState g, double rem, double skill)
        {
            var s = g.stats;
            double boostV = 1.45 + s[Stat.BoostPower] * .25, flow = 1 + s[Stat.FlowMax] * .5,
                   speed = s[Stat.Move] * s[Stat.Sprint] * (s.Has(Stat.UJet) ? 1.15 : 1), frac = rem / 1e9,
                   dist = 10 + 24 * Math.Min(1, Math.Max(0, 1 - frac) * 6), travel = 2 * dist / speed + 2.5 / skill, best = 0;
            var r = new Trip { cyc = 8 };
            void Try(double rate, double cap, double burst)
            {
                rate *= flow * 1.2 * 1.15 * skill;
                cap = Math.Min(cap * 1.2, rem);
                double c = Math.Max(0, cap - burst) / rate, dep = Math.Max(.7, 5.0 / s[Stat.ShredSpeed]);
                double cy = c + travel + Math.Min(dep, cap / (6 * s[Stat.DropSpeed]));
                if (cap / cy > best)
                {
                    best = cap / cy;
                    r.load = cap;
                    r.cyc = cy;
                }
            }
            double hc = s[Stat.HandCap], arm = s.Has(Stat.UArmful) ? hc * s[Stat.ArmfulSize] : 0;
            Try(s[Stat.GrabSpeed] * s[Stat.GrabSize], hc + arm, arm);
            if (s.Has(Stat.UBucket)) Try(s[Stat.BucketRate], s[Stat.BagCap] + hc, 0);
            if (s.Has(Stat.UShovel))
                Try(s[Stat.ScoopSize] * s[Stat.ScoopSpeed], s[Stat.BagCap],
                    s.Has(Stat.UPound) ? s[Stat.ScoopSize] * s[Stat.PoundSize] : 0);
            if (s.Has(Stat.UVacuum)) Try(s[Stat.VacRate], s[Stat.BagCap], 0);
            if (s.Has(Stat.UDrones)) r.load += s[Stat.DroneCount] * s[Stat.DroneLoad] / (22 / s[Stat.DroneSpeed]) * r.cyc;
            r.load = Math.Min(rem, Math.Max(1, r.load));
            int d = 0;
            while (frac < th[d]) d++;
            r.pay = r.load * dv[d] * 1.12 * g.ValueMult * boostV * (1 + s[Stat.CritChance] * (s[Stat.CritMult] - 1)) *
                    (1 + s[Stat.LuckyChance] * (s[Stat.LuckyMult] - 1));
            r.xp = r.load * Math.Sqrt(dv[d]);
            return r;
        }
        static void Knacks(GameState g)
        {
            for (int n = 0; n < 30; n++)
            {
                Knack pk = null;
                foreach (var k in Content.Knacks)
                    if (g.CanLearn(k) &&
                        (pk == null || g.kn[k.index] * 3 + k.row + k.price < g.kn[pk.index] * 3 + pk.row + pk.price))
                        pk = k;
                if (pk == null) break;
                g.Learn(pk);
            }
        }
        static double Wt((double t, Upgrade u, int lvl)e) => e.u.max == 1 && e.u.id != "grip" ? (e.t < 900 ? 3 : 4) : 1;
        static double LevelAt(double min) => 1 + 12 * Math.Log(1 + min * .6) + 1.0 * min;

        /// Plays the authored schedule and writes the prices that make it true.
        public static string Design(double skill = 1)
        {
            var ev = new System.Collections.Generic.List<(double t, Upgrade u, int lvl)>();
            foreach (var u in Content.Upgrades)
                for (int i = 0; i < u.max; i++) ev.Add((u.TimeAt(i) * 60, u, i));
            ev.Sort((a, b) => a.t != b.t ? a.t.CompareTo(b.t) : a.u.index.CompareTo(b.u.index));
            var incs = new System.Collections.Generic.List<double>();
            var costs = new System.Collections.Generic.Dictionary<string, double[]>();
            foreach (var u in Content.Upgrades) costs[u.id] = new double[u.max];
            var g = new GameState();
            g.Recalc();
            double t = 0, rem = 1e9, acc = 0, xp = 0;
            int lv = 1, dl = 0;
            var xpc = new System.Collections.Generic.List<double>();
            double xpPrev = 0;
            var sb = new StringBuilder();
            int e = 0;
            double log = 0, endT = 0;
            var rate = new System.Collections.Generic.Queue<(double, double)>();
            while (e < ev.Count || rem > 0)
            {
                var c = Cycle(g, Math.Max(rem, 1e6), skill);
                double next = e < ev.Count ? ev[e].t : t + 5, dt = Math.Max(0, next - t);
                double inc = c.pay / c.cyc;
                t = next;
                acc += inc * dt;
                xp += c.xp / c.cyc * dt;
                rem -= c.load / c.cyc * dt;
                if (dl == 0 && rem < 5.5e8)
                {
                    dl++;
                    rem += 3e8;
                    sb.AppendLine(Num.Time(t) + " delivery1");
                }
                else if (dl == 1 && rem < 2.5e8)
                {
                    dl++;
                    rem += 5e8;
                    sb.AppendLine(Num.Time(t) + " delivery2");
                }
                while (lv < LevelAt(t / 60))
                {
                    xpc.Add(Math.Max(lv == 1 ? 2 : xpc[^1] * 1.01, xp - xpPrev));
                    xpPrev = xp;
                    lv++;
                    g.points += GameState.PointsFor(lv);
                }
                Knacks(g);
                if (e < ev.Count)
                {
                    incs.Add(inc); // price = what was earned since the last purchase, smoothed, and weighted up for unlocks
                    var (et, u, l) = ev[e];
                    double W = 0;
                    for (int k = Math.Max(0, e - 60); k < Math.Min(ev.Count, e + 60); k++)
                        if (Math.Abs(ev[k].t - et) < 75) W += Wt(ev[k]);
                    double span = Math.Min(150, et + 75);
                    costs[u.id][l] =
                        Balance.Nice(Math.Max(l > 0 ? costs[u.id][l - 1] * 1.12 : 1, inc * Wt(ev[e]) * span / W * .92));
                    acc = 0;
                    g.up[u.index]++;
                    g.Recalc();
                    e++;
                }
                if (rem <= 0 && endT == 0) endT = t;
                if (t > log)
                {
                    log += 600;
                    sb.AppendLine(
                        $"  [{Num.Time(t)}] rem={rem / 1e9:P1} rate={Num.Short(c.load / c.cyc)}/s load={Num.Short(c.load)} cyc={c.cyc:0.0} inc={Num.Short(inc)}/s lv={lv}");
                }
                if (t > 5 * 3600) break;
            }
            while (xpc.Count < 260) xpc.Add(xpc[^1] * 1.05);
            var data = new Balance.Data { inc = incs.ToArray(), t = ev.ConvertAll(x => x.t).ToArray(), xp = xpc.ToArray(),
                                          rows = new Balance.Row[Content.Upgrades.Count] };
            for (int i = 0; i < data.rows.Length; i++)
                data.rows[i] = new Balance.Row { id = Content.Upgrades[i].id, c = costs[Content.Upgrades[i].id] };
            System.IO.File.WriteAllText("Assets/Resources/balance.json", UnityEngine.JsonUtility.ToJson(data));
            AssetDatabase.ImportAsset("Assets/Resources/balance.json", ImportAssetOptions.ForceSynchronousImport);
            Balance.Apply(Content.Upgrades);
            sb.AppendLine("design end " + Num.Time(endT));
            return sb.ToString();
        }

        public static string Run(double skill = 1, bool verbose = true)
        {
            var g = new GameState();
            g.Recalc();
            double t = 0, rem = 1e9;
            var sb = new StringBuilder();
            int deliveries = 0;
            double nextLog = 0;
            double lastBuy = 0, maxGap = 0, gapAt = 0;
            var tools =
                new[] { "bucket", "shovel", "vac", "armful", "heave", "pound", "overload", "jet", "drones", "rally", "pump" };
            var seen = new bool[tools.Length];
            while (rem > 0 && t < 8 * 3600)
            {
                var c = Cycle(g, rem, skill);
                double load = c.load, cyc = c.cyc;
                g.money += c.pay;
                g.earned += c.pay;
                g.shredded += (long)load;
                rem -= load;
                t += cyc;
                g.AddXp(c.xp);
                if (deliveries == 0 && rem < 5.5e8)
                {
                    deliveries++;
                    rem += 3e8;
                    sb.AppendLine($"{Num.Time(t)}  DELIVERY 1");
                }
                else if (deliveries == 1 && rem < 2.5e8)
                {
                    deliveries++;
                    rem += 5e8;
                    sb.AppendLine($"{Num.Time(t)}  DELIVERY 2");
                }
                // shop roughly every 25s of play
                for (int n = 0; n < 40; n++)
                {
                    Upgrade pick = null;
                    foreach (var u in Content.Upgrades)
                        if (g.CanBuy(u) && (pick == null || Prio(g, u) < Prio(g, pick))) pick = u;
                    if (pick == null) break;
                    if (t - lastBuy > maxGap)
                    {
                        maxGap = t - lastBuy;
                        gapAt = t;
                    }
                    lastBuy = t;
                    g.Buy(pick);
                }
                Knacks(g);
                for (int i = 0; i < tools.Length; i++)
                    if (!seen[i] && g.Lvl(tools[i]) > 0)
                    {
                        seen[i] = true;
                        sb.AppendLine(
                            $"{Num.Time(t)}  {tools[i]}  rem={rem / 1e9:P1} lvl={g.level} earned={Num.Short(g.earned)}");
                    }
                if (verbose && t > nextLog)
                {
                    nextLog += 600;
                    int left = 0;
                    foreach (var u in Content.Upgrades) left += u.max - g.up[u.index];
                    sb.AppendLine(
                        $"   [{Num.Time(t)}] rem={rem / 1e9:P1} lvl={g.level} $={Num.Short(g.money)} rate={Num.Short(load / cyc)}/s load={Num.Short(load)} cyc={cyc:0.0}s upsLeft={left} pts={g.points}");
                }
            }
            int l2 = 0, tot = 0;
            foreach (var u in Content.Upgrades)
            {
                l2 += u.max - g.up[u.index];
                tot += u.max;
            }
            sb.AppendLine(
                $"DONE {Num.Time(t)} lvl={g.level} earned={Num.Short(g.earned)} upgrades {tot - l2}/{tot} knacks {g.knacksLearned} maxGap={maxGap:0}s at {Num.Time(gapAt)}");
            return sb.ToString();
        }
        static double Prio(GameState g, Upgrade u)
        {
            double c = g.Cost(u);
            if (u.max == 1) c *= .35;
            if (u.cat == Cat.Move || u.cat == Cat.Boosts) c *= 2.5;
            return c;
        }
    }
}
