using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace LT
{
    /// The heads-up display, dialogue and everything that pops up while playing. Menus live in Menus.cs.
    [DefaultExecutionOrder(90)]
    public partial class Ui : MonoBehaviour
    {
        public static Ui I;
        public static bool HudHidden;
        public UIDocument doc;
        public VisualElement Hud => hud;

        /// Parts of the display that can be tapped on a touchscreen.
        public struct Tap
        {
            public VisualElement e;
            public string id;
            public int slot;
        }
        public readonly List<Tap> Taps = new List<Tap>();

        class Slot
        {
            public VisualElement e, cd, icon, sig;
            public Label cdt;
        }
        class Carry
        {
            public VisualElement box, f;
            public Label t;
        }
        class Row
        {
            public VisualElement e, f;
            public Label a, b;
            public int seen;
        }
        class Pop
        {
            public Label l;
            public Vector3 w;
            public float t;
        }

        VisualElement root, hud, left, right, boosts, slots, banner, toasts, tip, talk, flash, taskBox, taskIc, pops, arc, arcP,
            cross, promptBox, flowBox, fuelBox, sigBox, keys, tipFace, talkFace, lvlBox;
        Label tipN, count, clock, cash, lvl, payLine, taskK, taskT, taskN, banB, banS, tipT, talkT, talkN, talkGo, promptT,
            pointsB, buysB, sigT, flowT;
        VisualElement xpF, taskF, vaultF, flowF, fuelF;
        readonly Slot[] sl = new Slot[5];
        Carry handC, bagC;
        readonly Dictionary<string, Row> rows = new Dictionary<string, Row>();
        readonly List<Label> tokens = new List<Label>();
        readonly Queue<Action> toastQ = new Queue<Action>();
        readonly List<Pop> popL = new List<Pop>();
        int toastLive;
        double shownCash, payAcc;
        float popT, bannerT, tipLeft, tipType, payT, payLineT;
        bool payCrit, payLuck, dirty = true;
        Vector3 payAt;
        string tipFull = "", promptRaw, taskRaw;

        void Awake()
        {
            I = this;
            root = doc.rootVisualElement;
            root.styleSheets.Add(Resources.Load<StyleSheet>("UI/Main"));
            root.Cls("root");
            root.pickingMode = PickingMode.Ignore;
            Fit();
            BuildHud();
            BuildMenus();
            Game.Toast += OnToast;
            Game.Banner += OnBanner;
            Game.Paid += OnPaid;
            Game.LevelUp += OnLevel;
            Game.Unlocked += OnAch;
            Game.Changed += OnChanged;
            Game.Tip += OnTip;
            Director.OnFlash += OnFlash;
            In.Changed += OnDevice;
            In.Unplugged += OnUnplugged;
            OnDevice();
        }
        void OnDestroy()
        {
            Game.Toast -= OnToast;
            Game.Banner -= OnBanner;
            Game.Paid -= OnPaid;
            Game.LevelUp -= OnLevel;
            Game.Unlocked -= OnAch;
            Game.Changed -= OnChanged;
            Game.Tip -= OnTip;
            Director.OnFlash -= OnFlash;
            In.Changed -= OnDevice;
            In.Unplugged -= OnUnplugged;
        }
        void OnChanged()
        {
            dirty = true;
            screenDirty = true;
        }

        // ---------------- fitting the screen ----------------
        Vector4 fitted;
        /// Everything is drawn for 1920x1080 and grows to fit. Phones get bigger text and buttons, and keep clear of the notch.
        void Fit()
        {
            var ps = doc.panelSettings;
            var rt = ps.targetTexture;
            float w = rt ? rt.width : Screen.width, h = rt ? rt.height : Screen.height;
            bool phone = In.Device == Device.Touch && (Small ?? (Screen.dpi > 0 && Mathf.Min(w, h) / Screen.dpi < 4.6f));
            float k = Mathf.Clamp(TestScale ?? Settings.Ui, .8f, 1.3f) * (phone ? 1.34f : 1);
            var safe = rt ? new Rect(0, 0, w, h) : Screen.safeArea;
            var now = new Vector4(w, h, k, safe.x + safe.width * 7);
            if (now == fitted) return;
            fitted = now;
            ps.screenMatchMode = PanelScreenMatchMode.Expand;
            ps.referenceResolution = new Vector2Int(Mathf.RoundToInt(1920 / k), Mathf.RoundToInt(1080 / k));
            float s = Mathf.Max(1920 / k / w, 1080 / k / h);
            root.style.paddingLeft = root.style.paddingRight = 0;
            if (hud != null)
            {
                hud.style.left = safe.x * s;
                hud.style.right = (w - safe.xMax) * s;
            }
            root.On("compact", h * s < 900);
            root.On("tall", h > w);
            root.On("narrow", w * s < 1650); // the Duo's screens, small windows and split-screen iPads
        }
        /// Lets screenshots pretend to be a phone.
        public static bool? Small;
        /// Lets tests try a menu size without changing the player's settings.
        public static float? TestScale;

        void OnDevice()
        {
            if (hud == null) return;
            bool t = In.Device == Device.Touch;
            root.On("touch", t);
            root.On("pad", In.Device == Device.Pad);
            root.On("keysmouse", In.Device == Device.Keys);
            if (t)
                right.Insert(1, keys);
            else
                hud.Add(keys);
            foreach (var l in tokens) l.Set(In.Say((string)l.userData));
            promptRaw = taskRaw = null;
            dirty = true;
            Fit();
            if (screen == "shop" || screen == "knacks" || screen == "settings") Open(screen);
        }
        void OnUnplugged()
        {
            if (Game.I && Game.I.playing && screen == null && !Director.I.Busy)
            {
                Open("pause");
                Game.Notify("game-controller", "CONTROLLER UNPLUGGED", "Plug it back in, or carry on with keyboard and mouse.");
            }
        }
        void OnApplicationFocus(bool on)
        {
            if (!on && !In.Bot && !Application.isEditor && !Album.On && Game.I && Game.I.playing && screen == null &&
                !Director.I.Busy)
                Open("pause");
        }

        /// A label whose [NAMES] turn into pictures of the right buttons, and follow the player when they change controller.
        Label Token(VisualElement p, string t, string c)
        {
            var l = p.L(In.Say(t), c);
            l.userData = t;
            tokens.Add(l);
            return l;
        }

        static readonly string[] SlotIcon = { "hand", "pail", "shovel", "vacuum", "drone" };
        void BuildHud()
        {
            hud = root.E("fill hud");
            hud.E("topshade");
            hud.E("footshade");
            pops = hud.E("fill");
            cross = hud.E("cross");

            var top = hud.E("top");
            var plate = top.E("plate");
            plate.Ic("money");
            var cg = plate.E("cg");
            cg.L("BUNDLES LEFT", "tiny h");
            count = cg.L("1,000,000,000", "count h");
            vaultF = cg.Bar("vault").f;
            var ck = plate.E("clockbox");
            ck.L("TIME", "tiny h");
            clock = ck.L("0:00", "clock h");

            right = hud.E("right");
            var w = right.E("wallet");
            cash = w.L("$0", "cash h");
            var r = w.E("row");
            lvlBox = r.E("lvl");
            lvl = lvlBox.L("1", "h");
            xpF = r.Bar("xp").f;
            payLine = right.L("", "payline h");
            toasts = right.E("toasts");

            left = hud.E("left");
            taskBox = left.E("task out");
            taskIc = taskBox.E("disc").Ic("target");
            var tg = taskBox.E("grow shrink");
            taskK = tg.L("NEXT JOB", "tiny h");
            var tr = tg.E("row");
            taskT = tr.L("", "t h grow pic");
            taskN = tr.L("", "n h");
            taskF = tg.Bar().f;
            boosts = left.E("boosts");

            var tray = hud.E("tray");
            sigBox = tray.E("move");
            sigT = sigBox.L("", "h pic");
            slots = tray.E("slots");
            for (int i = 0; i < 5; i++)
            {
                var s = sl[i] = new Slot { e = slots.E("slot") };
                s.cd = s.e.E("cd");
                s.icon = s.e.Ic(SlotIcon[i]);
                s.cdt = s.e.L("", "cdt h");
                s.sig = s.e.E("dot");
                s.e.L((i + 1).ToString(), "num h");
                Taps.Add(new Tap { e = s.e, slot = i });
            }

            var mid = hud.E("mid");
            flowBox = mid.E("flow");
            flowT = flowBox.L("FLOW", "h");
            flowF = flowBox.Bar().f;
            fuelBox = mid.E("flow fuel");
            fuelBox.L("FUEL", "h");
            fuelF = fuelBox.Bar().f;
            Carry C(string ic)
            {
                var c = new Carry { box = mid.E("carry") };
                c.box.Ic(ic);
                var g = c.box.E("grow");
                c.t = g.L("", "ct h");
                c.f = g.Bar().f;
                return c;
            }
            bagC = C("bag");
            handC = C("hand");

            keys = hud.E("keys");
            Label Hint(string id, string tok, string t, string ic, string badge)
            {
                var h = keys.E("hint h-" + id);
                h.Ic(ic, "ti");
                Token(h, tok, "pic");
                h.L(t, "h tx");
                Taps.Add(new Tap { e = h, id = id, slot = -1 });
                return badge == null ? null : h.L("", "badge " + badge);
            }
            buysB = Hint("shop", "[SHOP]", "Upgrades", "shopping-bag", "m");
            pointsB = Hint("knacks", "[KNACKS]", "Knacks", "sparkle", "");
            Hint("ledger", "[LEDGER]", "Ledger", "book-open", null);
            Hint("pause", "[PAUSE]", "Pause", "pause", null);

            promptBox = hud.E("prompt");
            promptT = promptBox.E("pill").L("", "h pic");
            arc = hud.E("arc");
            arc.E("y");
            arc.E("g");
            arcP = arc.E("p");

            banner = hud.E("banner out");
            banB = banner.L("", "b h");
            banS = banner.L("", "s h");

            tip = hud.E("tip out");
            tipFace = tip.E("face").E("im");
            tipFace.style.backgroundImage = Resources.Load<Texture2D>("Portraits/nickel_talk");
            var bb = tip.E("bubble");
            tipN = bb.L("NICKEL", "n h");
            tipT = bb.L("", "tx");

            talk = root.E("talk out");
            talkFace = talk.E("im");
            var tb = talk.E("tb");
            talkN = tb.L("NICKEL", "n h");
            talkT = tb.L("", "tx");
            talkGo = Token(tb, "[NEXT]", "go pic");
            flash = root.E("sweep");
        }

        // ---------------- money and messages ----------------
        void OnPaid(double v, bool crit, bool lucky, Vector3 at)
        {
            payAcc += v;
            payCrit |= crit;
            payLuck |= lucky;
            payAt = at;
            if (payT <= 0) payT = .14f;
        }
        void FlushPay()
        {
            popT = .09f;
            cash.AddToClassList("pop");
            if (payCrit || payLuck)
            {
                PayLine((payLuck ? "LUCKY!  +" : "CRITICAL!  +") + Num.Money(payAcc), payLuck ? "luck" : "crit");
                Sfx.Play(payLuck ? "lucky" : "crit", .7f);
            }
            if (popL.Count < 12)
            {
                var l = pops.L("+" + Num.Money(payAcc), "floating-payout h" + (payLuck ? " luck" : payCrit ? " crit" : ""));
                popL.Add(new Pop { l = l, w = payAt + new Vector3(UnityEngine.Random.Range(-1.1f, 1.1f),
                                                                  UnityEngine.Random.Range(.3f, .9f), .6f) });
            }
            Sfx.Play("cash", .42f, .08f);
            payAcc = 0;
            payCrit = payLuck = false;
        }
        void PayLine(string t, string c)
        {
            payLine.Set(t);
            payLine.On("crit", c == "crit");
            payLine.On("luck", c == "luck");
            payLine.On("up", c == "up");
            payLine.AddToClassList("on");
            payLineT = 2;
        }
        void OnLevel(int n)
        {
            int p = n * GameState.PointsFor(Game.I.S.level);
            PayLine($"LEVEL {Game.I.S.level}!  +{p} knack point{(p == 1 ? "" : "s")}", "up");
            lvlBox.AddToClassList("pop");
            lvlBox.schedule.Execute(() => lvlBox.RemoveFromClassList("pop")).StartingIn(220);
        }
        void OnToast(string ic, string t, string d) => Toast(ic, t, d, "");
        void OnAch(Achievement a) => Toast("trophy", a.name, a.desc, "medal");
        void Toast(string ic, string t, string d, string c)
        {
            void Go()
            {
                toastLive++;
                var e = toasts.E("toast out " + c);
                e.Ic(ic);
                var g = e.E("grow shrink");
                g.L(t, "t h");
                g.L(In.Say(d), "d");
                e.schedule.Execute(() => e.RemoveFromClassList("out")).StartingIn(30);
                e.schedule.Execute(() => e.AddToClassList("out")).StartingIn(4800);
                e.schedule
                    .Execute(() =>
                             {
                                 e.RemoveFromHierarchy();
                                 toastLive--;
                                 if (toastQ.Count > 0) toastQ.Dequeue()();
                             })
                    .StartingIn(5150);
            }
            if (toastLive < (In.Device == Device.Touch ? 2 : 3))
                Go();
            else if (toastQ.Count < 8)
                toastQ.Enqueue(Go);
        }
        void OnBanner(string t, string s)
        {
            banB.Set(t);
            banS.Set(s);
            banS.Show(!string.IsNullOrEmpty(s));
            banner.RemoveFromClassList("out");
            bannerT = 3;
        }
        public bool TipShowing => tipLeft > 0;
        void OnTip(string t, float s, string who)
        {
            tipFull = t;
            tipType = 0;
            tipN.Set(who == "gus" ? "GUS" : who == "tannoy" ? "GILDED TRUST" : "NICKEL");
            tip.On("gus", who == "gus");
            tip.On("tannoy", who == "tannoy");
            tipFace.style.backgroundImage = Resources.Load<Texture2D>(who == "gus"      ? "Portraits/gus_hungry"
                                                                      : who == "tannoy" ? "Icons/megaphone"
                                                                                        : "Portraits/nickel_talk");
            float v = Voice.Say(t, who);
            tipLeft = Mathf.Max(s, 2.2f + t.Length * .055f, v + .6f);
            tip.RemoveFromClassList("out");
            if (v <= 0 && who == "nickel") Sfx.Play("nickel", .5f, .12f);
        }
        Color flashC;
        float flashT, flashD;
        void OnFlash(Color c, float t)
        {
            flashC = c;
            flashT = flashD = t;
        }
        public void Fade(float a, Color c)
        {
            flashT = 0;
            flash.style.backgroundColor = c;
            flash.style.opacity = a;
        }

        // ---------------- conversations ----------------
        /// Full-width dialogue used for the intro and ending. A face is "smile" for Nickel or "gus_happy" for Gus.
        public IEnumerator Dialogue(params(string face, string text)[] lines)
        {
            In.Scene = true;
            talk.RemoveFromClassList("out");
            foreach (var l in lines)
            {
                bool gus = l.face.StartsWith("gus");
                talkN.Set(gus ? "GUS" : "NICKEL");
                talkFace.style.backgroundImage = Resources.Load<Texture2D>("Portraits/" + (gus ? l.face : "nickel_" + l.face));
                talkFace.AddToClassList("hop");
                float n = 0, v = Voice.Say(l.text, gus ? "gus" : "nickel"), t = 0;
                talkT.text = "";
                if (v <= 0) Sfx.Play("nickel", .6f, .12f);
                yield return null;
                talkFace.RemoveFromClassList("hop");
                while (true)
                {
                    if (screen != null)
                    {
                        yield return null;
                        continue;
                    } // paused over the top of a conversation
                    float p = n, dt = Time.unscaledDeltaTime;
                    t += dt;
                    n += dt * (v > 0 ? Mathf.Clamp(l.text.Length / v * 1.15f, 14, 60) : 46);
                    if (v <= 0 && (int)(p / 9) != (int)(n / 9) && n < l.text.Length) Sfx.Play("nickel", .35f, .2f);
                    talkT.Set(l.text.Substring(0, Mathf.Min((int)n, l.text.Length)));
                    talkGo.On("ready", n >= l.text.Length);
                    if (In.Bot ? n > l.text.Length + 12 : In.Next)
                    {
                        if (n >= l.text.Length) break;
                        n = 9999;
                    }
                    yield return null;
                }
                Voice.Stop();
            }
            while (screen != null) yield return null;
            EndDialogue();
            In.Hush();
            yield return null;
        }
        public void EndDialogue()
        {
            talk.AddToClassList("out");
            In.Scene = false;
        }

        VisualElement cap, ttl;
        Label capA, capB, ttlT;
        public void Caption(string a, string b, bool counter = false)
        {
            if (cap == null)
            {
                cap = root.E("caption");
                capA = cap.L("", "ca h");
                capB = cap.L("", "cb h");
            }
            cap.Show(a != null);
            cap.On("cnt", counter);
            if (a != null)
            {
                capA.Set(a);
                capB.Set(b);
            }
        }
        public void Title(string a)
        {
            if (ttl == null)
            {
                ttl = root.E("fill endtitle");
                ttlT = ttl.L("", "h");
            }
            ttl.Show(a != null);
            if (a != null)
            {
                ttlT.Set(a);
                ttl.BringToFront();
            }
        }

        // ---------------- every frame ----------------
        void Update()
        {
            var g = Game.I;
            if (!g) return;
            float dt = Time.unscaledDeltaTime;
            if (Time.frameCount % 12 == 0) Fit();
            Menus();
            bool show = g.playing && !HudHidden && screen == null;
            if (hud.ClassListContains("hide") == show) hud.Show(show);
            if (flashT > 0)
            {
                flashT -= dt;
                flash.style.backgroundColor = new Color(flashC.r, flashC.g, flashC.b);
                flash.style.opacity = flashC.a * Mathf.Clamp01(flashT / flashD);
            }
            bannerT -= dt;
            if (bannerT < 0 && bannerT > -1)
            {
                banner.AddToClassList("out");
                bannerT = -2;
            }
            if (tipLeft > 0 && screen == null)
            {
                tipLeft -= dt;
                tipType += dt * 48;
                tipT.Set(tipFull.Substring(0, Mathf.Min((int)tipType, tipFull.Length)));
                if (tipLeft <= 0) tip.AddToClassList("out");
            }
            if (payT > 0)
            {
                payT -= dt;
                if (payT <= 0 && payAcc > 0) FlushPay();
            }
            if (popT > 0)
            {
                popT -= dt;
                if (popT <= 0) cash.RemoveFromClassList("pop");
            }
            if (payLineT > 0)
            {
                payLineT -= dt;
                if (payLineT <= 0) payLine.RemoveFromClassList("on");
            }
            if (!g.playing) return;

            var s = g.S;
            var t = Tools.I;
            shownCash =
                Math.Abs(shownCash - s.money) < 1 ? s.money : shownCash + (s.money - shownCash) * (1 - Math.Exp(-11 * dt));
            cash.Set(Num.Money(shownCash < 100 ? Math.Round(shownCash) : shownCash));
            lvl.Set(s.level.ToString());
            xpF.Frac((float)(s.xp / GameState.XpNeed(s.level)));
            count.Set(Num.Full(World.I.TotalLeft));
            vaultF.Frac((float)(1 - Pile.I.Remaining / (double)VaultLayout.TotalBundles));
            clock.Set(Num.Time(s.played));
            Pops(dt);
            if (!show) return;
            Carries(g, t);
            Task();
            Boosts(g);
            cross.On("hot", t.atGus || World.I.focus != null);
            string pr = In.Scene ? null : World.I.prompt;
            promptBox.Show(pr != null);
            if (pr != promptRaw)
            {
                promptRaw = pr;
                if (pr != null) promptT.Set((World.I.focus?.use != null ? In.Say("[USE] ") : "") + In.Say(pr));
            }
            arc.Show(t.charge > 0);
            if (t.charge > 0) arcP.style.left = Length.Percent(Mathf.PingPong(t.arc, 1) * 100);
            flowBox.On("on", g.flow > .03f);
            flowT.Set("FLOW  +" + Num.Pct(Math.Round(g.flow, 2)));
            flowF.Frac(g.flow / g.St.F(Stat.FlowMax));
            fuelBox.Show(g.St.Has(Stat.UJet) && Player.I.fuel < .995f);
            fuelF.Frac(Player.I.fuel);
            if (Time.frameCount % 5 == 0 || dirty) SlotsTick(t);
            if (dirty || Time.frameCount % 30 == 0)
            {
                dirty = false;
                int can = 0;
                foreach (var u in Content.Upgrades)
                    if (s.CanBuy(u)) can++;
                buysB.Show(can > 0);
                buysB.Set(can.ToString());
                pointsB.Show(s.points > 0);
                pointsB.Set(s.points.ToString());
            }
        }
        void SlotsTick(Tools t)
        {
            for (int i = 0; i < 5; i++)
            {
                var s = sl[i];
                bool own = t.Owned(i), sig = t.SigOwned(i);
                s.e.Show(i < 4 || own);
                s.e.On("on", t.slot == i);
                s.e.On("cool", t.cd[i] > 0);
                s.e.On("locked", !own);
                s.icon.SetIcon(own ? SlotIcon[i] : "lock-simple");
                s.sig.Show(own && sig && t.slot != i);
                s.sig.On("wait", t.cd[i] > 0);
                s.cd.style.height = Length.Percent(t.CdFrac(i) * 100);
                s.cdt.Set(t.cd[i] > 0 ? Mathf.CeilToInt(t.cd[i]).ToString() : "");
            }
            int k = t.slot;
            bool has = t.SigOwned(k);
            sigBox.On("on", has);
            if (!has) return;
            bool wait = t.cd[k] > 0, over = k == 3 && t.over > 0;
            sigBox.On("wait", wait);
            sigT.Set(wait                        ? $"{Tools.SigName[k]}  {Mathf.CeilToInt(t.cd[k])}s"
                     : over                      ? $"OVERLOAD  {Mathf.CeilToInt(t.over)}s"
                     : In.Device == Device.Touch ? Tools.SigName[k]
                                                 : In.Say("[SIG] " + Tools.SigName[k]));
        }
        void Carries(Game g, Tools t)
        {
            void C(Carry c, double n, double cap, bool vis)
            {
                c.box.Show(vis);
                if (!vis) return;
                c.t.Set(cap < 100000 ? Num.Full((long)n) + " / " + Num.Full((long)cap) : Num.Short(n) + " / " + Num.Short(cap));
                c.f.Frac((float)(n / cap));
                c.box.On("full", n >= cap);
            }
            bool bag = g.St.Has(Stat.UBucket);
            C(bagC, g.bag.count, g.BagCap, bag && (t.UsesBag || g.bag.count > 0));
            C(handC, g.hand.count, g.HandCap, !t.UsesBag && t.slot != 4 || g.hand.count > 0);
        }
        void Task()
        {
            var d = Director.I;
            var tk = d.Current;
            if (Ending.Override != null)
            {
                taskBox.On("out", false);
                taskBox.On("done", false);
                taskK.Set("ONE LAST JOB");
                taskT.Set(Ending.Override);
                taskN.Set("");
                taskIc.SetIcon("key");
                taskF.Frac(0);
                taskRaw = null;
                return;
            }
            taskBox.On("out", tk == null || d.swapping);
            if (tk == null) return;
            if (taskRaw != tk.text)
            {
                taskRaw = tk.text;
                taskT.Set(In.Say(tk.text));
            }
            taskK.Set(tk.done ? "DONE!" : $"JOB {d.task + 1} OF {d.Tasks}");
            taskIc.SetIcon(tk.done ? "check-fat" : tk.icon);
            taskBox.On("done", tk.done);
            float v = Mathf.Min(tk.goal, tk.now);
            taskN.Set(tk.goal == 100            ? Mathf.FloorToInt(v) + "%"
                      : tk.goal > 1 && tk.count ? $"{Num.Full((long)v)} / {Num.Full((long)tk.goal)}"
                                                : "");
            taskF.Frac(v / tk.goal);
        }
        void Boosts(Game g)
        {
            void R(string id, string ic, string a, string b, float f, string c = "")
            {
                if (!rows.TryGetValue(id, out var r))
                {
                    var e = boosts.E("boost " + c);
                    e.E("disc").Ic(ic);
                    var x = e.E("grow");
                    var top = x.E("row");
                    r = rows[id] = new Row { e = e, a = top.L("", "b1 h grow"), b = top.L("", "b2 h") };
                    r.f = x.Bar().f;
                }
                r.a.Set(a);
                r.b.Set(b);
                r.f.parent.Show(f >= 0);
                r.f.Frac(f);
                r.seen = Time.frameCount;
            }
            foreach (var b in g.boosts)
                R(b.id, b.icon, b.id == "bag" ? "Bigger bag" : Num.Short(Math.Round(b.mult, 2)) + "x " + BoostName(b.id),
                  Mathf.CeilToInt(b.left) + "s", b.left / b.dur);
            var w = World.I;
            if (w.evt != null)
                R("evt" + w.evt,
                  w.evt == "gold"   ? "crown"
                  : w.evt == "sale" ? "tag"
                                    : "package",
                  w.evt == "gold"   ? "Gold rush"
                  : w.evt == "sale" ? "Prices -" + Num.Pct(g.S.discount)
                  : w.crateHeld     ? "Feed it to Gus!"
                                    : "Jackpot crate",
                  w.crateHeld ? "" : Mathf.CeilToInt(w.evtLeft) + "s", w.crateHeld ? -1 : w.evtLeft / w.evtDur, "ev");
            if (Flock.I.Rallying)
                R("rally", "bird", "Rally", Mathf.CeilToInt(Flock.I.RallyLeft) + "s", Flock.I.RallyLeft / g.St.F(Stat.RallyTime));
            if (w.notesHeld > 0)
                R("notes", "money-wavy", w.notesHeld + " golden note" + (w.notesHeld > 1 ? "s" : ""), "", -1, "note");
            string dead = null;
            foreach (var r in rows)
                if (r.Value.seen != Time.frameCount) dead = r.Key;
            if (dead != null)
            {
                rows[dead].e.RemoveFromHierarchy();
                rows.Remove(dead);
            }
        }
        static string BoostName(string id) => id switch { "money" => "money",
                                                          "value" => "bundle value",
                                                          "speed" => "speed",
                                                          "shred" => "shredder",
                                                          "frenzy" => "frenzy",
                                                          "all" => "everything",
                                                          "warp" => "cooldowns",
                                                          _ => id };
        void Pops(float dt)
        {
            var cam = Player.I.cam;
            for (int i = popL.Count - 1; i >= 0; i--)
            {
                var p = popL[i];
                p.t += dt;
                if (p.t > 1.1f)
                {
                    p.l.RemoveFromHierarchy();
                    popL.RemoveAt(i);
                    continue;
                }
                var v = cam.WorldToViewportPoint(p.w + Vector3.up * (p.t * 1.3f));
                p.l.style.left = Length.Percent(v.x * 100 - 3);
                p.l.style.top = Length.Percent((1 - v.y) * 100);
                float s = p.t < .12f ? p.t / .12f * 1.25f : 1.25f - Mathf.Min(.25f, (p.t - .12f) * 1.5f);
                p.l.style.scale = new Scale(Vector3.one * s);
                p.l.style.opacity = v.z > 0 ? Mathf.Clamp01((1.1f - p.t) * 2.5f) : 0;
            }
        }
    }
}
