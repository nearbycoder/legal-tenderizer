using System;
using System.Collections.Generic;

namespace LT
{
    public enum Cat
    {
        Hands,
        Bucket,
        Shovel,
        Vacuum,
        Bag,
        Shredder,
        Move,
        Drones,
        Luck,
        Boosts
    }
    public enum Stat
    {
        GrabSpeed,
        GrabSize,
        HandCap,
        Reach,
        DropSpeed,
        ArmfulSize,
        ArmfulCd,
        BucketRate,
        BucketWidth,
        HeaveCd,
        HeavePay,
        ScoopSize,
        ScoopSpeed,
        ScoopWidth,
        PoundSize,
        PoundCd,
        VacRate,
        VacRange,
        VacWidth,
        OverPower,
        OverTime,
        OverCd,
        BagCap,
        ShredSpeed,
        Payout,
        Move,
        Sprint,
        Jump,
        JetFuel,
        JetPower,
        JetRefuel,
        DroneCount,
        DroneLoad,
        DroneSpeed,
        RallyTime,
        RallyCd,
        PumpCd,
        BundleValue,
        Income,
        CritChance,
        CritMult,
        LuckyChance,
        LuckyMult,
        XP,
        FlowMax,
        FlowBuild,
        FlowHold,
        BoostTime,
        BoostPower,
        BoostRate,
        EventRate,
        EventTime,
        ChestCash,
        Discount,
        GoldMult,
        // unlock flags
        UArmful,
        UBucket,
        UHeave,
        UShovel,
        UPound,
        UVacuum,
        UOverload,
        UJet,
        UDrones,
        URally,
        UPump,
        UFrenzy,
        Count
    }
    public enum Op
    {
        Add,
        Pct,
        Mul,
        Flag
    }
    public struct Fx
    {
        public Stat s;
        public Op op;
        public double v;
        public Fx(Stat s, Op op, double v)
        {
            this.s = s;
            this.op = op;
            this.v = v;
        }
    }

    /// final = (base + Σadd) × (1 + Σpct) × Πmul
    public class StatSheet
    {
        readonly double[] add = new double[(int)Stat.Count], pct = new double[(int)Stat.Count], mul = new double[(int)Stat.Count],
                          val = new double[(int)Stat.Count];
        public static readonly double[] Base = new double[(int)Stat.Count];
        static StatSheet()
        {
            void B(Stat s, double v) => Base[(int)s] = v;
            B(Stat.GrabSpeed, 2.4);
            B(Stat.GrabSize, 1);
            B(Stat.HandCap, 6);
            B(Stat.Reach, 2.6);
            B(Stat.DropSpeed, 1);
            B(Stat.ArmfulSize, 1.0);
            B(Stat.ArmfulCd, 14);
            B(Stat.BucketRate, 3500);
            B(Stat.BucketWidth, .55);
            B(Stat.HeaveCd, 12);
            B(Stat.HeavePay, 1.25);
            B(Stat.ScoopSize, 45000);
            B(Stat.ScoopSpeed, 1.1);
            B(Stat.ScoopWidth, .95);
            B(Stat.PoundSize, 4);
            B(Stat.PoundCd, 16);
            B(Stat.VacRate, 165000);
            B(Stat.VacRange, 5.5);
            B(Stat.VacWidth, 1.15);
            B(Stat.OverPower, 3);
            B(Stat.OverTime, 6);
            B(Stat.OverCd, 30);
            B(Stat.BagCap, 50000);
            B(Stat.ShredSpeed, 1);
            B(Stat.Payout, 1);
            B(Stat.Move, 4.6);
            B(Stat.Sprint, 1.5);
            B(Stat.Jump, 1.15);
            B(Stat.JetFuel, 2.4);
            B(Stat.JetPower, 1);
            B(Stat.JetRefuel, 1);
            B(Stat.DroneCount, 2);
            B(Stat.DroneLoad, 17000);
            B(Stat.DroneSpeed, 1);
            B(Stat.RallyTime, 12);
            B(Stat.RallyCd, 45);
            B(Stat.PumpCd, 60);
            B(Stat.BundleValue, 1);
            B(Stat.Income, 1);
            B(Stat.CritChance, .04);
            B(Stat.CritMult, 3);
            B(Stat.LuckyChance, .006);
            B(Stat.LuckyMult, 10);
            B(Stat.XP, 1);
            B(Stat.FlowMax, .6);
            B(Stat.FlowBuild, 1);
            B(Stat.FlowHold, .9);
            B(Stat.BoostTime, 14);
            B(Stat.BoostPower, 1);
            B(Stat.BoostRate, 1);
            B(Stat.EventRate, 1);
            B(Stat.EventTime, 1);
            B(Stat.ChestCash, 1);
            B(Stat.Discount, .2);
            B(Stat.GoldMult, 1);
        }
        public void Clear()
        {
            Array.Clear(add, 0, add.Length);
            Array.Clear(pct, 0, pct.Length);
            for (int i = 0; i < mul.Length; i++) mul[i] = 1;
        }
        public void Apply(Fx f, double level)
        {
            if (level <= 0) return;
            int i = (int)f.s;
            switch (f.op)
            {
            case Op.Add:
                add[i] += f.v * level;
                break;
            case Op.Pct:
                pct[i] += f.v * level;
                break;
            case Op.Mul:
                mul[i] *= Math.Pow(f.v, level);
                break;
            case Op.Flag:
                add[i] = 1;
                break;
            }
        }
        public void Bake()
        {
            for (int i = 0; i < val.Length; i++) val[i] = (Base[i] + add[i]) * Math.Max(.05, 1 + pct[i]) * mul[i];
        }
        public double this[Stat s] => val[(int)s];
        public float F(Stat s) => (float)val[(int)s];
        public bool Has(Stat s) => val[(int)s] >= 1;
        public StatSheet()
        {
            Clear();
            Bake();
        }
    }

    public static class Num
    {
        static readonly string[] S = { "", "k", "m", "b", "t", "qa", "qi", "sx", "sp", "oc" };
        public static string Short(double v)
        {
            if (v < 0) return "-" + Short(-v);
            if (v < 1000) return v < 100 && v % 1 > .004 ? v.ToString("0.##") : v.ToString("0");
            int i = 0;
            while (v >= 1000 && i < S.Length - 1)
            {
                v /= 1000;
                i++;
            }
            return (v < 10 ? v.ToString("0.00") : v < 100 ? v.ToString("0.0") : v.ToString("0")) + S[i];
        }
        public static string Money(double v) => "$" + Short(v);
        public static string Full(long v) => v.ToString("#,0", System.Globalization.CultureInfo.InvariantCulture);
        public static string Time(double s, bool tenths = false)
        {
            int t = (int)s;
            int h = t / 3600, m = t / 60 % 60, c = t % 60;
            var r = h > 0 ? $"{h}:{m:00}:{c:00}" : $"{m}:{c:00}";
            return tenths ? r + "." + (int)(s * 10 % 10) : r;
        }
        public static string Pct(double v)
        {
            v *= 100;
            return (Math.Abs(v) >= 10 ? v.ToString("0") : v.ToString("0.#")) + "%";
        }
    }
}
