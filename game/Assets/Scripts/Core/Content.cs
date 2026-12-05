using System;
using System.Collections.Generic;
using static LT.Stat;

namespace LT
{
    public class Upgrade
    {
        public string id, name, desc, icon, req;
        public Cat cat;
        public int max;
        public double t0, t1;
        public Fx[] fx;
        public int index;
        public double[] costs;
        public double CostAt(int lvl) => costs == null || lvl >= costs.Length ? 1e300 : costs[lvl];
        public double TimeAt(int lvl) => max == 1 ? t0 : t0 + (t1 - t0) * lvl / (max - 1);
    }
    public class Knack
    {
        public string id, name, icon;
        public Cat cat;
        public int col, row, max, price;
        public Fx fx;
        public int index;
        public bool special;
    }
    public class Relic
    {
        public string id, name, lore, mesh;
        public Fx fx;
    }
    public class Hat
    {
        public string id, name, perk, mesh, how = "Buried in a chest";
        public Fx fx;
    }
    public class Achievement
    {
        public string id, name, desc;
        public Func<GameState, double> value;
        public double goal;
        public int index;
    }

    /// All authored game data. Costs are tuned against EconomySim.
    public static class Content
    {
        public static readonly List<Upgrade> Upgrades = new List<Upgrade>();
        public static readonly Dictionary<string, Upgrade> U = new Dictionary<string, Upgrade>();
        public static readonly List<Knack> Knacks = new List<Knack>();
        public static readonly List<Achievement> Achievements = new List<Achievement>();
        public static readonly string[] CatIcon = { "hand-grabbing", "pail",         "shovel", "wind",   "bag",
                                                    "gear-six",      "sneaker-move", "drone",  "clover", "lightning" };
        static Fx A(Stat s, double v) => new Fx(s, Op.Add, v);
        static Fx P(Stat s, double v) => new Fx(s, Op.Pct, v);
        static Fx M(Stat s, double v) => new Fx(s, Op.Mul, v);
        static Fx Un(Stat s) => new Fx(s, Op.Flag, 1);
        static void Add(Cat c, string id, string name, string icon, double t0, double t1, int max, string req, string desc,
                        params Fx[] fx)
        {
            var u = new Upgrade { cat = c,   id = id,     name = name, icon = icon,           t0 = t0, t1 = t1, max = max,
                                  req = req, desc = desc, fx = fx,     index = Upgrades.Count };
            Upgrades.Add(u);
            U[id] = u;
        }
        static void K(Cat c, int col, params(string name, string icon, int max, int price, Fx fx)[] n)
        {
            for (int i = 0; i < n.Length; i++)
                Knacks.Add(new Knack { cat = c, col = col, row = i, id = $"{(int)c}.{col}.{i}", name = n[i].name,
                                       icon = n[i].icon, max = n[i].max, price = n[i].price, fx = n[i].fx, index = Knacks.Count,
                                       special = n[i].fx.op == Op.Flag });
        }

        static Content()
        {
            // ---------------- HANDS ----------------
            Add(Cat.Hands, "grip", "Grippy Gloves", "hand-palm", 0.4, 0.4, 1, null, "Rubber dots. Very professional.",
                A(HandCap, 4));
            Add(Cat.Hands, "quick", "Itchy Fingers", "hand-pointing", 1, 9, 6, "grip", "Snatch faster.", P(GrabSpeed, .22));
            Add(Cat.Hands, "pockets", "Cargo Pockets", "pants", 1.3, 12, 8, "grip", "Carry more bundles at once.",
                M(HandCap, 1.45));
            Add(Cat.Hands, "two", "Two at a Time", "hands-clapping", 2.5, 15, 10, "quick", "Each grab takes more bundles.",
                M(GrabSize, 1.45));
            Add(Cat.Hands, "long", "Long Arm of the Outlaw", "arrows-out-line-horizontal", 3, 14, 4, "pockets", "Reach further.",
                A(Reach, .45));
            Add(Cat.Hands, "butter", "Butterfingers", "hand-arrow-down", 4, 14, 5, "two",
                "Drop bundles into the shredder faster.", P(DropSpeed, .40));
            Add(Cat.Hands, "sleeves", "Stuffed Sleeves", "t-shirt", 7, 18, 8, "two", "More room up the jumper.", M(HandCap, 1.5));
            Add(Cat.Hands, "armful", "ARMFUL", "person-arms-spread", 9, 9, 1, "sleeves",
                "Signature move. Press [SIG] for one enormous hug.", Un(UArmful));
            Add(Cat.Hands, "bear", "Bear Hug", "heart", 10.5, 20, 5, "armful", "ARMFUL grabs a bigger heap.", P(ArmfulSize, .3));
            Add(Cat.Hands, "wind", "Second Wind", "wind", 11, 20, 5, "armful", "ARMFUL recharges sooner.", M(ArmfulCd, .86));
            Add(Cat.Hands, "octopus", "Octopus Technique", "hand-grabbing", 12, 22, 8, "armful",
                "Nobody knows how. Grab far more each time.", M(GrabSize, 1.5), M(HandCap, 1.2));
            // ---------------- BUCKET ----------------
            Add(Cat.Bucket, "bucket", "The Trusty Pail", "pail", 18, 18, 1, "armful", "Hold [FIRE] to plough through cash.",
                Un(UBucket));
            Add(Cat.Bucket, "rim", "Sharpened Rim", "knife", 18.6, 32, 6, "bucket", "Scoop faster.", M(BucketRate, 1.12));
            Add(Cat.Bucket, "wide", "Wide Mouth", "arrows-out-line-horizontal", 19.5, 34, 4, "bucket", "Scoop a wider patch.",
                P(BucketWidth, .16), M(BucketRate, 1.05));
            Add(Cat.Bucket, "swing", "Good Rhythm", "metronome", 21, 38, 5, "rim", "Find the groove. Scoop faster.",
                M(BucketRate, 1.12));
            Add(Cat.Bucket, "heave", "HEAVE", "arrow-bend-up-right", 28, 28, 1, "swing",
                "Signature move. Hold [SIG], then let go in the gold to hurl the whole load at Gus.", Un(UHeave));
            Add(Cat.Bucket, "arc", "Perfect Arc", "target", 29, 42, 5, "heave", "HEAVE pays a bigger trick-shot bonus.",
                P(HeavePay, .20));
            Add(Cat.Bucket, "elbow", "Elbow Grease", "drop", 30, 40, 4, "heave", "HEAVE recharges sooner.", M(HeaveCd, .84));
            Add(Cat.Bucket, "tin", "Double-Dip Bottom", "stack", 31, 48, 6, "heave", "It is somehow deeper now.",
                M(BucketRate, 1.12));
            // ---------------- SHOVEL ----------------
            Add(Cat.Shovel, "shovel", "Grave Robber's Friend", "shovel", 48, 48, 1, "heave",
                "Huge bites of the pile with every swing.", Un(UShovel));
            Add(Cat.Shovel, "blade", "Broader Blade", "arrows-out-line-horizontal", 48.6, 64, 5, "shovel",
                "Every scoop takes more.", M(ScoopSize, 1.055), P(ScoopWidth, .07));
            Add(Cat.Shovel, "backswing", "Lazy Backswing", "timer", 50, 66, 5, "shovel", "Swing more often.", P(ScoopSpeed, .06));
            Add(Cat.Shovel, "dig", "Dig Dug Deeper", "caret-double-down", 52, 72, 5, "blade", "Every scoop takes more.",
                M(ScoopSize, 1.055));
            Add(Cat.Shovel, "pound", "GROUND POUND", "hammer", 60, 60, 1, "dig",
                "Signature move. Press [SIG] to slam a crater straight into your bag.", Un(UPound));
            Add(Cat.Shovel, "crater", "Crater Maker", "circles-three", 61, 74, 5, "pound", "GROUND POUND blasts out more.",
                P(PoundSize, .15));
            Add(Cat.Shovel, "shock", "Shock Absorbers", "arrows-vertical", 62, 74, 4, "pound", "GROUND POUND recharges sooner.",
                M(PoundCd, .84));
            Add(Cat.Shovel, "titan", "Titanium Edge", "diamond", 63, 84, 5, "pound", "Every scoop takes more.",
                M(ScoopSize, 1.055));
            // ---------------- VACUUM ----------------
            Add(Cat.Vacuum, "vac", "Le Suck 3000", "wind", 86, 86, 1, "pound", "A vortex. For money. Hold [FIRE].", Un(UVacuum));
            Add(Cat.Vacuum, "motor", "Bigger Motor", "engine", 86.6, 102, 6, "vac", "Suck harder.", M(VacRate, 1.05));
            Add(Cat.Vacuum, "bell", "Trumpet Bell", "megaphone", 88, 104, 4, "vac", "A wider mouth.", P(VacWidth, .15),
                M(VacRate, 1.04));
            Add(Cat.Vacuum, "hose", "Longer Hose", "ruler", 89, 100, 4, "vac", "Pulls from further away.", P(VacRange, .15));
            Add(Cat.Vacuum, "turbine", "Jet Turbine", "fan", 92, 118, 6, "motor", "Suck much harder.", M(VacRate, 1.05));
            Add(Cat.Vacuum, "overload", "OVERLOAD", "fire", 106, 106, 1, "turbine",
                "Signature move. Press [SIG] and ignore the red light for a few seconds.", Un(UOverload));
            Add(Cat.Vacuum, "redlight", "Tape Over the Light", "warning", 107, 122, 4, "overload", "OVERLOAD is stronger.",
                P(OverPower, .25));
            Add(Cat.Vacuum, "coolant", "Coolant Loop", "thermometer-cold", 108, 122, 4, "overload",
                "OVERLOAD lasts longer and recharges sooner.", P(OverTime, .25), M(OverCd, .88));
            Add(Cat.Vacuum, "blackhole", "Pocket Black Hole", "planet", 110, 130, 4, "overload", "Insurance will not cover this.",
                M(VacRate, 1.10));
            // ---------------- BAG ----------------
            Add(Cat.Bag, "bag", "Bottomless-ish Bag", "bag", 19, 30, 6, "bucket", "The bag holds more.", M(BagCap, 1.30));
            Add(Cat.Bag, "seams", "Triple Stitching", "needle", 26, 44, 6, "bag", "The bag holds more.", M(BagCap, 1.20));
            Add(Cat.Bag, "wheels", "Tiny Wheels", "tire", 34, 50, 4, "seams", "A full bag, but make it nimble.", P(Move, .05),
                M(BagCap, 1.04));
            Add(Cat.Bag, "expand", "Clown Car Lining", "arrows-out", 49, 72, 6, "shovel", "Physics has left the chat.",
                M(BagCap, 1.10));
            Add(Cat.Bag, "fold", "Folded Space", "cube", 87, 106, 6, "vac", "There is a small town in here.", M(BagCap, 1.12));
            Add(Cat.Bag, "singular", "Event Horizon Pouch", "planet", 104, 128, 6, "fold", "Nothing escapes. Not even receipts.",
                M(BagCap, 1.12));
            // ---------------- SHREDDER ----------------
            Add(Cat.Shredder, "oil", "Oil Gus", "drop", 1.8, 10, 6, null, "Gus shreds faster. Gus is happy.", P(ShredSpeed, .30));
            Add(Cat.Shredder, "teeth", "Sharper Teeth", "tooth", 3, 20, 8, "oil", "Cleaner cuts pay better.", M(Payout, 1.28));
            Add(Cat.Shredder, "diet", "High-Fibre Diet", "carrot", 10, 26, 7, "teeth", "Gus shreds faster.", P(ShredSpeed, .35));
            Add(Cat.Shredder, "gold", "Gold Crowns", "crown", 20, 46, 8, "diet", "Dental work for a better payout.",
                M(Payout, 1.32));
            Add(Cat.Shredder, "stomach", "Second Stomach", "stack", 40, 62, 6, "gold", "Gus shreds much faster.",
                P(ShredSpeed, .45));
            Add(Cat.Shredder, "gourmet", "Refined Palate", "fork-knife", 54, 88, 8, "stomach",
                "He can taste the serial numbers. Better payout.", M(Payout, 1.34));
            Add(Cat.Shredder, "feast", "Bottomless Gus", "infinity", 90, 126, 7, "gourmet", "He is never full. Better payout.",
                M(Payout, 1.36));
            // ---------------- MOVE ----------------
            Add(Cat.Move, "shoes", "Soft Soles", "sneaker", 1.5, 11, 6, null, "Sneak faster.", P(Move, .07));
            Add(Cat.Move, "sprint", "Running From Something", "person-simple-run", 3.5, 14, 5, "shoes", "Sprint faster.",
                P(Sprint, .07));
            Add(Cat.Move, "springs", "Mattress Springs", "arrow-fat-up", 4.5, 14, 4, "shoes", "Jump higher.", P(Jump, .18));
            Add(Cat.Move, "jet", "Borrowed Jetpack", "rocket-launch", 36, 36, 1, "springs",
                "Hold [JUMP] in the air. Do not ask who owns it.", Un(UJet));
            Add(Cat.Move, "tank", "Bigger Tank", "gas-can", 37, 52, 5, "jet", "More flight time.", P(JetFuel, .35));
            Add(Cat.Move, "nozzle", "Hot Nozzles", "flame", 38, 54, 4, "jet", "Climb and cruise faster.", P(JetPower, .18));
            Add(Cat.Move, "mix", "Fizzy Fuel Mix", "flask", 39, 50, 4, "jet", "Refuels faster.", P(JetRefuel, .5));
            Add(Cat.Move, "blur", "Just a Blur", "lightning", 50, 80, 5, "sprint", "Move faster.", P(Move, .08));
            // ---------------- DRONES ----------------
            Add(Cat.Drones, "drones", "Magpie Drones", "drone", 56, 56, 1, "shovel",
                "They love shiny things. They bring them to Gus.", Un(UDrones));
            Add(Cat.Drones, "flock", "Bigger Flock", "bird", 57, 110, 12, "drones", "One more Magpie.", A(DroneCount, 1));
            Add(Cat.Drones, "claws", "Grabbier Claws", "hand-grabbing", 58, 104, 8, "drones", "Bigger loads.",
                M(DroneLoad, 1.14));
            Add(Cat.Drones, "wings", "Overclocked Wings", "fan", 59, 96, 6, "drones", "Faster flights.", P(DroneSpeed, .18));
            Add(Cat.Drones, "rally", "RALLY", "flag", 94, 94, 1, "flock", "Signature move. Hold [SIG], point, plunder.",
                Un(URally));
            Add(Cat.Drones, "chorus", "Louder Whistle", "speaker-high", 95, 112, 4, "rally",
                "RALLY lasts longer and recharges sooner.", P(RallyTime, .25), M(RallyCd, .88));
            Add(Cat.Drones, "pump", "Pneumatic Siphon", "pipe", 99, 99, 1, "rally",
                "Empties your bag into Gus from anywhere, now and then.", Un(UPump));
            Add(Cat.Drones, "pressure", "More Pressure", "gauge", 100, 118, 6, "pump", "The siphon recharges sooner.",
                M(PumpCd, .84));
            // ---------------- LUCK ----------------
            Add(Cat.Luck, "ink", "Fresh Ink", "money-wavy", 1.6, 12, 8, null, "Every bundle is worth more.",
                M(BundleValue, 1.25));
            Add(Cat.Luck, "study", "Night School", "graduation-cap", 4, 20, 6, "ink", "More XP from shredding.", P(XP, .22));
            Add(Cat.Luck, "sweet", "Sweet Spot", "crosshair", 5, 24, 6, "ink", "More critical shreds.", A(CritChance, .015));
            Add(Cat.Luck, "flow", "In the Zone", "waves", 6, 26, 6, "ink", "Higher top FLOW speed.", A(FlowMax, .12));
            Add(Cat.Luck, "crit", "Haymaker", "hand-fist", 9, 36, 8, "sweet", "Critical shreds pay more.", A(CritMult, .6));
            Add(Cat.Luck, "clover", "Pressed Clover", "clover", 10, 36, 6, "sweet", "More lucky bundles.", A(LuckyChance, .003));
            Add(Cat.Luck, "plates", "Stolen Plates", "printer", 14, 34, 8, "ink", "Every bundle is worth more.",
                M(BundleValue, 1.34));
            Add(Cat.Luck, "offshore", "Offshore Account", "island", 30, 62, 8, "plates", "All income up.", M(Income, 1.30));
            Add(Cat.Luck, "tycoon", "Insider Tip", "newspaper", 52, 90, 8, "offshore", "Every bundle is worth more.",
                M(BundleValue, 1.38));
            Add(Cat.Luck, "jackpot", "Loaded Dice", "dice-five", 56, 86, 5, "clover", "Lucky bundles pay more.", A(LuckyMult, 8));
            Add(Cat.Luck, "mint", "Own the Mint", "bank", 88, 128, 8, "tycoon", "All income up.", M(Income, 1.36));
            // ---------------- BOOSTS ----------------
            Add(Cat.Boosts, "fuse", "Long Fuse", "hourglass", 6.5, 40, 8, null, "Boosts last longer.", A(BoostTime, 2.5));
            Add(Cat.Boosts, "spot", "Bill Spotter", "binoculars", 8, 44, 7, "fuse", "Boost bills appear more often.",
                P(BoostRate, .14));
            Add(Cat.Boosts, "voltage", "Higher Voltage", "lightning", 12, 60, 8, "fuse", "Boosts hit harder.",
                A(BoostPower, .14));
            Add(Cat.Boosts, "party", "Party Planner", "confetti", 22, 50, 5, "spot", "Vault events happen more often.",
                P(EventRate, .15));
            Add(Cat.Boosts, "encore", "Encore", "repeat", 32, 56, 5, "party", "Vault events last longer.", P(EventTime, .2));
            Add(Cat.Boosts, "surge", "Surge Protector Removed", "plug", 58, 100, 6, "voltage", "Boosts hit much harder.",
                A(BoostPower, .22));

            // ---------------- KNACKS (skill trees) ----------------
            K(Cat.Hands, 0, ("Loose Change", "coins", 3, 1, A(HandCap, 3)), ("Nimble", "hand-pointing", 5, 1, P(GrabSpeed, .07)),
              ("Juggler", "hands-clapping", 5, 1, P(GrabSize, .08)), ("Deep Cuffs", "t-shirt", 5, 1, P(HandCap, .08)),
              ("Magician", "magic-wand", 4, 2, M(GrabSize, 1.1)));
            K(Cat.Hands, 1, ("Warm-Up", "hand-palm", 5, 1, P(GrabSpeed, .06)),
              ("Stretch", "arrows-out-line-horizontal", 3, 1, A(Reach, .2)), ("Big Spoon", "heart", 4, 1, P(ArmfulSize, .2)),
              ("Breather", "wind", 4, 2, M(ArmfulCd, .92)));
            K(Cat.Hands, 2, ("Flick", "hand-arrow-down", 5, 1, P(DropSpeed, .12)), ("Sticky", "bandaids", 4, 1, P(HandCap, .08)),
              ("Pickpocket", "fingerprint", 4, 2, M(HandCap, 1.08)));
            K(Cat.Bucket, 0, ("Scooper", "pail", 5, 1, P(BucketRate, .05)),
              ("Tilt", "arrow-elbow-right-down", 5, 1, P(BucketRate, .05)),
              ("Momentum", "fast-forward", 5, 2, M(BucketRate, 1.05)));
            K(Cat.Bucket, 1, ("Wide Stance", "arrows-out-line-horizontal", 4, 1, P(BucketWidth, .07)),
              ("Pitcher", "baseball", 4, 1, P(HeavePay, .10)), ("Loose Shoulder", "timer", 4, 2, M(HeaveCd, .92)));
            K(Cat.Bucket, 2, ("Plough", "caret-double-right", 5, 1, P(BucketRate, .05)),
              ("Pail Scholar", "book-open", 4, 2, M(BucketRate, 1.05)));
            K(Cat.Shovel, 0, ("Broad Bite", "shovel", 5, 1, P(ScoopSize, .05)), ("Leverage", "scales", 5, 1, P(ScoopSize, .05)),
              ("Undertaker", "cross", 4, 2, M(ScoopSize, 1.05)));
            K(Cat.Shovel, 1, ("Tempo", "metronome", 5, 1, P(ScoopSpeed, .05)), ("Frenzy", "fire", 1, 3, Un(UFrenzy)),
              ("Aftershock", "circles-three", 4, 2, P(PoundSize, .15)));
            K(Cat.Shovel, 2, ("Edge Work", "knife", 4, 1, P(ScoopWidth, .06)), ("Quick Reset", "timer", 4, 2, M(PoundCd, .92)));
            K(Cat.Vacuum, 0, ("Deep Breath", "wind", 5, 1, P(VacRate, .05)), ("Vortex", "tornado", 5, 1, P(VacRate, .05)),
              ("Hurricane", "hurricane", 5, 2, M(VacRate, 1.05)));
            K(Cat.Vacuum, 1, ("Wide Funnel", "funnel", 4, 1, P(VacWidth, .08)), ("Reach Around", "ruler", 4, 1, P(VacRange, .08)),
              ("Ignore Smoke", "fire", 4, 2, P(OverPower, .12)));
            K(Cat.Vacuum, 2, ("Filter Cleaner", "funnel", 4, 1, P(VacRate, .05)),
              ("Cool Head", "thermometer-cold", 4, 2, M(OverCd, .92)));
            K(Cat.Bag, 0, ("Packer", "package", 5, 1, P(BagCap, .05)), ("Squash It", "arrows-in", 5, 1, P(BagCap, .05)),
              ("Origami", "paper-plane", 5, 2, M(BagCap, 1.05)));
            K(Cat.Bag, 1, ("Extra Pouch", "bag", 5, 1, P(BagCap, .05)), ("Hoarder", "archive", 4, 2, M(BagCap, 1.05)));
            K(Cat.Shredder, 0, ("Gus Whisperer", "ear", 5, 1, P(ShredSpeed, .08)), ("Fine Cut", "scissors", 5, 1, P(Payout, .08)),
              ("Cross Cut", "grid-four", 5, 2, M(Payout, 1.07)));
            K(Cat.Shredder, 1, ("Snack Time", "cookie", 5, 1, P(ShredSpeed, .08)),
              ("Good Boy", "paw-print", 5, 1, P(Payout, .08)), ("Best Friends", "handshake", 4, 2, M(Payout, 1.08)));
            K(Cat.Move, 0, ("Light Feet", "footprints", 5, 1, P(Move, .03)),
              ("Getaway", "person-simple-run", 5, 1, P(Sprint, .04)), ("Parkour", "arrow-fat-up", 3, 1, P(Jump, .10)));
            K(Cat.Move, 1, ("Fuel Sipper", "gas-can", 4, 1, P(JetFuel, .12)), ("Afterburn", "flame", 4, 1, P(JetPower, .08)),
              ("Pit Crew", "wrench", 3, 2, P(JetRefuel, .2)));
            K(Cat.Drones, 0, ("Bird Seed", "grains", 5, 1, P(DroneLoad, .12)), ("Nest Egg", "egg", 4, 2, M(DroneLoad, 1.12)),
              ("Plus One", "plus-circle", 2, 3, A(DroneCount, 1)));
            K(Cat.Drones, 1, ("Tailwind", "wind", 5, 1, P(DroneSpeed, .08)), ("Conductor", "flag", 4, 2, P(RallyTime, .12)),
              ("Low Pressure", "gauge", 4, 2, M(PumpCd, .92)));
            K(Cat.Luck, 0, ("Haggler", "chats", 5, 1, P(BundleValue, .08)), ("Forger", "pen-nib", 5, 1, P(BundleValue, .08)),
              ("Counterfeit Counter", "calculator", 6, 2, M(BundleValue, 1.08)));
            K(Cat.Luck, 1, ("Sharp Eye", "eye", 5, 1, A(CritChance, .008)), ("Big Finish", "star", 5, 1, A(CritMult, .25)),
              ("Horseshoe", "magnet", 5, 2, A(LuckyChance, .002)), ("Golden Touch", "sparkle", 3, 2, P(GoldMult, .15)));
            K(Cat.Luck, 2, ("Bookworm", "book-open", 5, 1, P(XP, .07)), ("Flow State", "waves", 5, 1, A(FlowMax, .05)),
              ("Keep It Going", "infinity", 4, 1, A(FlowHold, .25)),
              ("Compound Interest", "chart-line-up", 6, 2, M(Income, 1.08)));
            K(Cat.Boosts, 0, ("Savour It", "hourglass", 5, 1, A(BoostTime, 1)),
              ("Extra Spicy", "pepper", 5, 1, A(BoostPower, .05)), ("Overtime", "clock", 4, 2, A(BoostTime, 2)));
            K(Cat.Boosts, 1, ("Good Timing", "eye", 4, 1, P(BoostRate, .08)), ("Party Favour", "gift", 4, 1, P(EventRate, .08)),
              ("Discount Code", "tag", 4, 2, A(Discount, .03)));
            BuildAchievements();
            Balance.Apply(Upgrades);
        }

        public static readonly Relic[] Relics = {
            new Relic { id = "watch", mesh = "PocketWatch", name = "The Keeper's Watch",
                        lore = "Forty-one years. Never once late.", fx = P(BoostTime, .15) },
            new Relic { id = "penny", mesh = "LuckyPenny", name = "First Lucky Cent", lore = "He kept it in his shoe.",
                        fx = P(LuckyChance, .5) },
            new Relic { id = "misprint", mesh = "Misprint", name = "The Misprint",
                        lore = "Priceless, because nobody will buy it.", fx = M(BundleValue, 1.10) },
            new Relic { id = "clip", mesh = "MoneyClip", name = "Tycoon's Clip", lore = "Engraved: 'mine'.",
                        fx = M(BagCap, 1.05) },
            new Relic { id = "stamp", mesh = "PaidStamp", name = "PAID IN FULL", lore = "Nobody ever was.",
                        fx = M(Payout, 1.10) },
            new Relic { id = "pig", mesh = "Piggy", name = "Sir Oinks", lore = "Retired. Still full.", fx = M(Income, 1.08) },
            new Relic { id = "gem", mesh = "Diamond", name = "The Cold One", lore = "Cut to one carat per crime.",
                        fx = P(CritMult, .20) },
            new Relic { id = "hat", mesh = "TopHat", name = "Travel-Size Topper", lore = "For very small occasions.",
                        fx = P(XP, .15) },
            new Relic { id = "ledger", mesh = "KeeperBook", name = "The Last Ledger", lore = "Final entry: 'good luck, you two.'",
                        fx = M(Income, 1.15) },
        };
        public static readonly Hat[] Hats = {
            new Hat { id = "none", name = "Bare Ears", perk = "Aerodynamic." },
            new Hat { id = "cap", mesh = "Hat_FlatCap", name = "Nickel's Spare", perk = "+5% move speed", fx = P(Move, .05) },
            new Hat { id = "cone", mesh = "Hat_TrafficCone", name = "Borrowed Cone", perk = "+10% shred speed",
                      fx = P(ShredSpeed, .10) },
            new Hat { id = "chef", mesh = "Hat_ChefHat", name = "Let Him Cook", perk = "+10% XP", fx = P(XP, .10) },
            new Hat { id = "prop", mesh = "Hat_Propeller", name = "Spinny", perk = "+25% jetpack fuel", fx = P(JetFuel, .25) },
            new Hat { id = "hard", mesh = "Hat_HardHat", name = "Safety Third", perk = "+5% bag size", fx = M(BagCap, 1.05) },
            new Hat { id = "wiz", mesh = "Hat_Wizard", name = "Tax Wizard", perk = "+5% critical chance",
                      fx = A(CritChance, .05) },
            new Hat { id = "top", mesh = "Hat_TopHat", name = "New Money", how = "Complete the Finds wall", perk = "+10% income",
                      fx = M(Income, 1.1) },
            new Hat { id = "crown", mesh = "Hat_Crown", name = "King of Nothing Left", how = "Finish a heist",
                      perk = "+20% income", fx = M(Income, 1.2) },
        };
        /// Gold Teller prizes, in order, then cycling.
        public static readonly(string name, string desc, string icon, Fx fx, double cashSeconds)[] Prizes = {
            ("Petty Cash", "A very large petty", "bag", default, 60),
            ("Roomier Bag", "+5% bag size, forever", "bag", M(BagCap, 1.05), 0),
            ("Crisp Notes", "+8% bundle value, forever", "money-wavy", M(BundleValue, 1.08), 0),
            ("Fast Teeth", "+15% shred speed, forever", "gear-six", P(ShredSpeed, .15), 0),
            ("Windfall", "Someone left this here", "coins", default, 90),
            ("Steady Hands", "+2% critical chance, forever", "crosshair", A(CritChance, .02), 0),
            ("Good Press", "+8% income, forever", "chart-line-up", M(Income, 1.08), 0),
            ("Long Weekend", "+2s boosts, forever", "hourglass", A(BoostTime, 2), 0),
            ("Windfall", "It keeps happening", "coins", default, 120),
            ("Gus Treat", "+8% payout, forever", "cookie", M(Payout, 1.08), 0),
        };

        static void Ac(string id, string name, string desc, Func<GameState, double> v,
                       double goal) => Achievements.Add(new Achievement { id = id, name = name, desc = desc, value = v,
                                                                          goal = goal, index = Achievements.Count });
        static void BuildAchievements()
        {
            void Tier(string id, Func<GameState, double> v, params(double g, string n, string d)[] t)
            {
                foreach (var x in t) Ac(id + x.g.ToString("0"), x.n, x.d, v, x.g);
            }
            Tier("hand", s => s.Get("grab"), (1, "Petty Theft", "Pocket your first bundle"),
                 (500, "Sticky Fingers", "Make 500 grabs by hand"), (5000, "Repeat Offender", "Make 5,000 grabs by hand"));
            Tier("shred", s => s.shredded, (1, "Destroying Evidence", "Feed Gus his first bundle"),
                 (500, "Paper Trail", "Shred 500 bundles"), (1e6, "Ream Dream", "Shred a million bundles"),
                 (1e7, "Confetti Cannon", "Shred 10 million bundles"), (1e8, "Ticker Tape Parade", "Shred 100 million bundles"),
                 (1e9, "Legal Tenderizer", "Shred a billion bundles"));
            Tier("earn", s => s.earned, (1000, "Pocket Money", "Earn $1k"), (1e6, "Six Zeroes", "Earn $1m"),
                 (1e9, "Old Money", "Earn $1b"), (1e12, "GDP Incident", "Earn $1t"), (1e15, "Economists Hate This", "Earn $1qa"),
                 (1e18, "Money Is Fake", "Earn $1qi"));
            Tier("spend", s => s.spent, (1e6, "Retail Therapy", "Spend $1m"), (1e12, "Business Expense", "Spend $1t"),
                 (1e15, "It's Deductible", "Spend $1qa"));
            Tier("lvl", s => s.level, (5, "Getting the Hang of It", "Reach level 5"), (25, "Career Criminal", "Reach level 25"),
                 (50, "Journeyman", "Reach level 50"), (100, "Made Raccoon", "Reach level 100"),
                 (150, "Legend of the Bins", "Reach level 150"));
            Tier("up", s => s.upgradesBought, (1, "Reinvesting", "Buy an upgrade"),
                 (25, "Accessory to the Crime", "Buy 25 upgrade levels"), (100, "Fully Kitted", "Buy 100 upgrade levels"),
                 (300, "No Receipt Needed", "Buy 300 upgrade levels"));
            Tier("kn", s => s.knacksLearned, (1, "Quick Study", "Learn a knack"), (25, "Bag of Tricks", "Learn 25 knacks"),
                 (150, "Master of Trades", "Learn 150 knacks"));
            Tier("boost", s => s.Get("boost"), (1, "Catch That Bill", "Catch a boost bill"),
                 (20, "Thrill Seeker", "Catch 20 boost bills"), (60, "Adrenaline Budget", "Catch 60 boost bills"));
            Tier("crit", s => s.Get("crit"), (1, "Clean Cut", "Land a critical shred"),
                 (1000, "Surgical", "Land 1,000 critical shreds"));
            Tier("lucky", s => s.Get("lucky"), (1, "Somebody Up There", "Shred a lucky bundle"),
                 (200, "House Always Loses", "Shred 200 lucky bundles"));
            Tier("relic", s => s.relics.Count, (1, "Finders Keepers", "Dig up a find"), (5, "Curator", "Dig up five finds"),
                 (9, "Museum Piece", "Complete the Finds wall"));
            Tier("note", s => s.Get("note"), (1, "Golden Ticket", "Feed the Gold Teller"),
                 (10, "Valued Customer", "Feed the Gold Teller ten times"),
                 (25, "Private Banking", "Feed the Gold Teller 25 times"));
            Tier("chest", s => s.Get("chest"), (1, "X Marks the Spot", "Open a buried chest"),
                 (5, "Every Last Trinket", "Open all five chests"));
            Tier("crate", s => s.Get("crate"), (1, "Special Delivery", "Feed Gus a jackpot crate"),
                 (5, "Return to Sender", "Feed Gus five jackpot crates"));
            Tier("drone", s => s.Get("drone"), (1, "Bird Brain", "Magpies deliver a load"),
                 (200, "Air Traffic", "Magpies deliver 200 loads"), (1000, "Murder of Magpies", "Magpies deliver 1,000 loads"));
            Tier("move", s => s.Get("sig"), (1, "Signature Style", "Use a signature move"),
                 (100, "Show-Off", "Use signature moves 100 times"));
            Tier("jump", s => s.Get("jump"), (200, "Leg Day", "Jump 200 times"));
            Tier("fly", s => s.Get("fly"), (120, "Unlicensed Pilot", "Fly for two minutes"));
            Tier("walk", s => s.Get("walk"), (1000, "Pacing", "Walk 1 km"), (10000, "Getaway Training", "Walk 10 km"));
            Tier("ride", s => s.Get("ride"), (1, "Free Ride", "Hitch a lift on a Magpie"));
            Tier("depth", s => s.Get("depth"), (5, "Going Down", "Stand 5 m below the lobby"),
                 (10, "Basement Dweller", "Stand 10 m below the lobby"), (19, "Rock Bottom", "Stand on the vault floor"));
            Tier("vacs", s => s.Get("vacsec"), (1200, "Deep Clean", "Run the vacuum for 20 minutes"));
            Ac("bucket", "Pail Rider", "Unlock the pail", s => s.Lvl("bucket"), 1);
            Ac("shovel", "Groundskeeper", "Unlock the shovel", s => s.Lvl("shovel"), 1);
            Ac("vac", "Nature Abhors", "Unlock the vacuum", s => s.Lvl("vac"), 1);
            Ac("jet", "Not a Flight Risk", "Unlock the jetpack", s => s.Lvl("jet"), 1);
            Ac("dr", "Flock Together", "Unlock the Magpies", s => s.Lvl("drones"), 1);
            Ac("bare", "Bare-Knuckle Banking", "Earn $1m before buying the pail", s => s.Get("barehands"), 1);
            Ac("deliv", "Hide!", "Survive a delivery", s => s.Get("delivery"), 1);
            Ac("sigs", "Full Repertoire", "Learn all five signature moves",
               s => s.Lvl("armful") + s.Lvl("heave") + s.Lvl("pound") + s.Lvl("overload") + s.Lvl("rally"), 5);
            Ac("clear", "Spotless", "Shred the very last bundle", s => s.Get("cleared"), 1);
            Ac("fast", "In and Out", "Empty the vault in under 3 hours", s => s.Get("clearedfast"), 1);
            Ac("end", "Follow the Light", "Open the big door", s => s.Get("ending"), 1);
            Ac("pet", "Who's a Good Shredder", "Pat Gus", s => s.Get("pat"), 1);
        }
        /// A stat as the shop shows it: "6 bundles", "12s", "x1.5".
        public static string Val(Stat s, double v)
        {
            switch (s)
            {
            case HandCap:
            case GrabSize:
            case ScoopSize:
            case BagCap:
            case DroneLoad:
            case DroneCount:
                return Num.Short(Math.Floor(v));
            case BucketRate:
            case VacRate:
            case GrabSpeed:
                return Num.Short(v) + "/s";
            case CritChance:
            case LuckyChance:
            case FlowMax:
            case Discount:
                return Num.Pct(v);
            case Reach:
            case VacRange:
            case BucketWidth:
            case ScoopWidth:
            case VacWidth:
            case Jump:
                return v.ToString("0.0") + "m";
            case ArmfulCd:
            case HeaveCd:
            case PoundCd:
            case OverCd:
            case RallyCd:
            case PumpCd:
            case OverTime:
            case RallyTime:
            case BoostTime:
            case FlowHold:
            case JetFuel:
                return v.ToString("0.0") + "s";
            case HeavePay:
                return "+" + Num.Pct(v - 1);
            case Stat.Move:
                return v.ToString("0.0") + "m/s";
            default:
                return "x" + Num.Short(Math.Round(v, 2));
            }
        }
        public static string FxText(Fx f, double lv = 1)
        {
            string n = StatName(f.s);
            switch (f.op)
            {
            case Op.Flag:
                return "Unlocks " + n;
            case Op.Mul:
            {
                double v = Math.Pow(f.v, lv);
                return (v >= 1 ? "+" : "") + Num.Pct(v - 1) + " " + n;
            }
            case Op.Pct:
                return (f.v >= 0 ? "+" : "") + Num.Pct(f.v * lv) + " " + n;
            default:
                double a = f.v * lv;
                if (f.s == CritChance || f.s == LuckyChance || f.s == FlowMax || f.s == BoostPower || f.s == Discount)
                    return "+" + Num.Pct(a) + " " + n;
                string unit = f.s == Reach                          ? "m"
                              : f.s == BoostTime || f.s == FlowHold ? "s"
                              : f.s == CritMult || f.s == LuckyMult ? "x"
                                                                    : "";
                return "+" + a.ToString("0.##") + unit + " " + n;
            }
        }
        public static string StatName(Stat s) => s switch { GrabSpeed => "grab speed",
                                                            GrabSize => "bundles per grab",
                                                            HandCap => "bundles in hand",
                                                            Reach => "reach",
                                                            DropSpeed => "drop speed",
                                                            ArmfulSize => "ARMFUL size",
                                                            ArmfulCd => "ARMFUL cooldown",
                                                            BucketRate => "scoop speed",
                                                            BucketWidth => "scoop width",
                                                            HeaveCd => "HEAVE cooldown",
                                                            HeavePay => "HEAVE bonus",
                                                            ScoopSize => "bundles per scoop",
                                                            ScoopSpeed => "swing speed",
                                                            ScoopWidth => "dig width",
                                                            PoundSize => "GROUND POUND size",
                                                            PoundCd => "GROUND POUND cooldown",
                                                            VacRate => "suction",
                                                            VacRange => "suction range",
                                                            VacWidth => "nozzle width",
                                                            OverPower => "OVERLOAD power",
                                                            OverTime => "OVERLOAD time",
                                                            OverCd => "OVERLOAD cooldown",
                                                            BagCap => "bag size",
                                                            ShredSpeed => "shred speed",
                                                            Payout => "shredder payout",
                                                            Stat.Move => "move speed",
                                                            Sprint => "sprint speed",
                                                            Jump => "jump height",
                                                            JetFuel => "jetpack fuel",
                                                            JetPower => "jetpack thrust",
                                                            JetRefuel => "refuel speed",
                                                            DroneCount => "Magpie",
                                                            DroneLoad => "Magpie load",
                                                            DroneSpeed => "Magpie speed",
                                                            RallyTime => "RALLY time",
                                                            RallyCd => "RALLY cooldown",
                                                            PumpCd => "siphon cooldown",
                                                            BundleValue => "bundle value",
                                                            Income => "all income",
                                                            CritChance => "critical chance",
                                                            CritMult => "critical payout",
                                                            LuckyChance => "lucky chance",
                                                            LuckyMult => "lucky payout",
                                                            XP => "XP",
                                                            FlowMax => "max FLOW",
                                                            FlowBuild => "FLOW build-up",
                                                            FlowHold => "FLOW memory",
                                                            BoostTime => "boost time",
                                                            BoostPower => "boost power",
                                                            BoostRate => "boost bills",
                                                            EventRate => "event frequency",
                                                            EventTime => "event length",
                                                            ChestCash => "chest cash",
                                                            Discount => "sale discount",
                                                            GoldMult => "golden bill value",
                                                            UArmful => "ARMFUL",
                                                            UBucket => "the pail",
                                                            UHeave => "HEAVE",
                                                            UShovel => "the shovel",
                                                            UPound => "GROUND POUND",
                                                            UVacuum => "the vacuum",
                                                            UOverload => "OVERLOAD",
                                                            UJet => "the jetpack",
                                                            UDrones => "Magpie drones",
                                                            URally => "RALLY",
                                                            UPump => "the siphon",
                                                            UFrenzy => "the Frenzy boost",
                                                            _ => s.ToString() };
    }
}
