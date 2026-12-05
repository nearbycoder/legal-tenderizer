using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using UnityEngine.UIElements;
using Cursor = UnityEngine.Cursor;

namespace LT
{
    /// Every menu. All of them work with a mouse, a finger and a controller.
    public partial class Ui
    {
        public string screen;
        public bool AutoBuy;
        public static readonly string[] CatName = { "Hands", "Pail",  "Shovel",  "Vacuum", "Bag",
                                                    "Gus",   "Moves", "Magpies", "Luck",   "Boosts" };
        static readonly string[] CatIcons = { "hand",  "pail",   "shovel",   "vacuum", "tote", "gear", "person-simple-run",
                                              "drone", "clover", "lightning" };
        static readonly string[] Pages = { "shop", "knacks", "ledger" }, LedgerTabs = { "stats", "ach", "finds" };
        VisualElement layer;
        Volume blur;
        bool screenDirty, hideMax, hadLock;
        Action refresh, allAction;
        int cat, kcat;
        Upgrade sel;
        Knack ksel;
        string ltab = "stats", detKey;
        float refT;
        (string title, string text, string yes, Action act, string back) ask;

        static bool Web => Application.platform == RuntimePlatform.WebGLPlayer;
        static bool Paused(string s) => s == "pause" || s == "settings" || s == "hats" || s == "sure" || s == "about";
        public void Pick(int c)
        {
            cat = kcat = c;
            sel = null;
            ksel = null;
        }
        public string Tab => ltab;
        public void PickTab(string t) => ltab = t;

        void BuildMenus()
        {
            layer = root.E("fill layer");
            layer.Show(false);
            flash.BringToFront();
            blur = new GameObject("Menu blur").AddComponent<Volume>();
            blur.transform.SetParent(transform);
            blur.isGlobal = true;
            blur.priority = 50;
            blur.weight = 0;
            var d = blur.profile.Add<DepthOfField>(true);
            d.mode.value = Web || Application.isMobilePlatform ? DepthOfFieldMode.Gaussian : DepthOfFieldMode.Bokeh;
            d.gaussianStart.value = 0;
            d.gaussianEnd.value = .1f;
            d.gaussianMaxRadius.value = 1.5f;
            d.focusDistance.value = .1f;
            d.focalLength.value = 90;
            d.aperture.value = 2;
        }

        public void Open(string s) => Open(s, null, true);

        void Open(string s, string focusName, bool keepScroll)
        {
            bool same = s == screen && s != null;
            float keep = same && keepScroll ? layer.Q<ScrollView>()?.scrollOffset.y ?? 0 : 0;
            lastName = focusName ?? (same && keepScroll ? lastName : null);
            screen = s;
            layer.Clear();
            at = null;
            refresh = allAction = null;
            detKey = null;
            layer.Show(s != null);
            In.Menu = s != null;
            Time.timeScale = Paused(s) && Game.I.playing ? 0 : 1;
            Pointer();
            if (s == null)
            {
                In.Hush();
                Sfx.Play("close", .4f);
                return;
            }
            if (!same) Sfx.Play("open", .5f);
            In.StopRumble();
            var v = layer.E((s == "menu" ? "fill" : "fill veil") + (same ? "" : " pre"), true);
            if (!same) v.schedule.Execute(() => v.RemoveFromClassList("pre")).StartingIn(20);
            switch (s)
            {
            case "shop":
                Shop(Frame(v, 0));
                break;
            case "knacks":
                KnackTree(Frame(v, 1));
                break;
            case "ledger":
                Ledger(Frame(v, 2));
                break;
            case "pause":
                Pause(v);
                break;
            case "settings":
                SettingsMenu(v);
                break;
            case "hats":
                Wardrobe(v);
                break;
            case "menu":
                MainMenu(v);
                break;
            case "about":
                About(v);
                break;
            case "sure":
                Sure(v);
                break;
            case "credits":
                Credits(v);
                break;
            }
            refresh?.Invoke();
            if (keep > 0 && layer.Q<ScrollView>() is ScrollView sv)
                sv.schedule.Execute(() => sv.scrollOffset = new Vector2(0, keep)).StartingIn(1);
        }
        void Pointer()
        {
            if (In.Bot) return;
            bool free = screen != null || !Game.I || !Game.I.playing;
            Cursor.lockState = free || In.Device == Device.Touch ? CursorLockMode.None : CursorLockMode.Locked;
            Cursor.visible = free && In.Arrow;
            hadLock = false;
        }
        /// A browser gives the pointer back on Escape without telling the game, and only takes it again on a click.
        void WebPointer()
        {
            if (!Web || In.Bot || In.Device != Device.Keys || !Game.I.playing || screen != null) return;
            bool locked = Cursor.lockState == CursorLockMode.Locked;
            if (hadLock && !locked && !Director.I.Busy)
                Open("pause");
            else if (!locked && UnityEngine.InputSystem.Mouse.current?.leftButton.wasPressedThisFrame == true)
                Cursor.lockState = CursorLockMode.Locked;
            hadLock = locked;
        }
        void Menus()
        {
            var g = Game.I;
            blur.weight = Mathf.MoveTowards(blur.weight, screen != null && screen != "menu" ? 1 : 0, Time.unscaledDeltaTime * 6);
            WebPointer();
            if (!In.Bot && screen != null) Cursor.visible = In.Arrow;
            Navigate();
            Hints();
            if (!g.playing)
            {
                if (In.Esc) Back();
                return;
            }
            if (screen == "credits") return;
            if (Director.I.Busy)
            {
                if (In.Esc && screen == null && Time.timeScale > 0 && talk.ClassListContains("out"))
                    Open("pause");
                else if (In.Esc && screen != null)
                    Back();
                return;
            }
            bool pad = In.Device == Device.Pad,
                 free = screen == null || !pad; // on a controller the same buttons do other things inside a menu
            if (free && !Paused(screen) && In.Shop)
                Open(screen == "shop" ? null : "shop");
            else if (free && !Paused(screen) && In.Knacks)
                Open(screen == "knacks" ? null : "knacks");
            else if (free && !Paused(screen) && In.Ledger)
                Open(screen == "ledger" ? null : "ledger");
            else if (In.Esc)
            {
                if (screen == null)
                    Open("pause");
                else
                    Back();
            }
            refT -= Time.unscaledDeltaTime;
            if (screen != null && refresh != null && (screenDirty || refT < 0))
            {
                screenDirty = false;
                refT = .25f;
                refresh();
            }
            if (AutoBuy && screen == null && Time.frameCount % 40 == 0) BuyAll(6);
        }

        // ---------------- moving between screens ----------------
        void Back()
        {
            string home = Game.I.playing ? "pause" : "menu";
            switch (screen)
            {
            case null:
            case "menu":
            case "credits":
                return;
            case "settings":
                PlayerPrefs.Save();
                Open(home);
                break;
            case "hats":
            case "about":
                Open(home);
                break;
            case "sure":
                Open(ask.back);
                break;
            default:
                Open(null);
                break;
            }
        }
        void Page(int d)
        {
            int i = Array.IndexOf(Pages, screen);
            if (i >= 0)
            {
                string page = Pages[(i + d + Pages.Length) % Pages.Length];
                Open(page, at?.ClassListContains("tab") == true ? "page-" + page : null, false);
            }
        }
        void Category(int d)
        {
            if (screen == "shop")
            {
                int c = cat;
                do c = (c + d + 10) % 10;
                while (!CatOpen(c));
                SetCat(c);
            }
            else if (screen == "knacks")
                SetCat((kcat + d + 10) % 10);
            else if (screen == "ledger")
                SetLedgerTab(LedgerTabs[(Array.IndexOf(LedgerTabs, ltab) + d + LedgerTabs.Length) % LedgerTabs.Length]);
        }
        void SetCat(int c)
        {
            Sfx.Play("click", .7f);
            if (screen == "shop")
            {
                cat = c;
                sel = null;
            }
            else
            {
                kcat = c;
                ksel = null;
            }
            Open(screen, at?.ClassListContains("cat") == true ? "category-" + c : null, false);
        }
        void SetLedgerTab(string id)
        {
            ltab = id;
            Open("ledger", "ledger-" + id, false);
        }
        void Ask(string title, string text, string yes, Action act)
        {
            ask = (title, text, yes, act, screen);
            Open("sure");
        }

        /// The big three-page book: upgrades, knacks and the ledger.
        VisualElement Frame(VisualElement v, int on)
        {
            var b = v.E("book", true);
            b.E("rosette");
            var h = b.E("head");
            void Tab(int i, string t, string ic)
            {
                var e = h.E("tab" + (i == on ? " on" : ""), true);
                e.name = "page-" + Pages[i];
                e.Ic(ic);
                e.L(t, "h");
                e.Go(() =>
                     {
                         if (i != on) Open(Pages[i], e.name, false);
                     });
            }
            h.L(In.PadSay("<sprite name=\"pad_lb\">"), "pic padonly");
            Tab(0, "Upgrades", "shopping-bag");
            Tab(1, "Knacks", "sparkle");
            Tab(2, "Ledger", "book-open");
            h.L(In.PadSay("<sprite name=\"pad_rb\">"), "pic padonly");
            h.E("grow");
            var c = h.L("", "purse h");
            refresh += () =>
                c.Set(on == 1 ? Game.I.S.points + (Game.I.S.points == 1 ? " point" : " points") : Num.Money(Game.I.S.money));
            var x = h.E("close", true);
            x.name = "close-book";
            x.Ic("x");
            x.Go(() => Open(null));
            b.E("weave");
            return b.E("page");
        }
        VisualElement Cats(VisualElement p, int on, Func<int, bool> open, Func<int, (string n, int badge)> info)
        {
            var cats = p.E("cats");
            for (int i = 0; i < 10; i++)
            {
                int k = i;
                var c = cats.E("cat" + (i == on ? " on" : ""), true);
                c.name = "category-" + k;
                c.Ic(CatIcons[i]);
                var x = c.E("grow");
                x.L(CatName[i], "t h");
                var n = x.L("", "n");
                var b = c.L("", "badge m");
                c.Go(() =>
                     {
                         if (!open(k))
                         {
                             Sfx.Play("deny");
                             return;
                         }
                         SetCat(k);
                     });
                refresh += () =>
                {
                    var v = info(k);
                    c.On("shut", !open(k));
                    n.Set(open(k) ? v.n : "Locked");
                    b.Show(v.badge > 0 && open(k));
                    b.Set(v.badge.ToString());
                };
            }
            return cats;
        }

        // ---------------- upgrades ----------------
        public int BuyAll(int max = 400)
        {
            var g = Game.I;
            int n = 0;
            while (n < max)
            {
                Upgrade b = null;
                foreach (var u in Content.Upgrades)
                    if (g.S.CanBuy(u) && (b == null || g.S.Cost(u) < g.S.Cost(b))) b = u;
                if (b == null) break;
                g.S.Buy(b);
                n++;
            }
            if (n > 0)
            {
                Sfx.Play("buy");
                Game.Dirty();
            }
            return n;
        }
        bool CatOpen(int c)
        {
            foreach (var u in Content.Upgrades)
                if ((int)u.cat == c && Game.I.S.Revealed(u)) return true;
            return false;
        }

        void Shop(VisualElement p)
        {
            var g = Game.I;
            Cats(p, cat, CatOpen,
                 i =>
                 {
                     int have = 0, tot = 0, can = 0;
                     foreach (var u in Content.Upgrades)
                         if ((int)u.cat == i)
                         {
                             have += g.S.up[u.index];
                             tot += u.max;
                             if (g.S.CanBuy(u)) can++;
                         }
                     return ($"{have} / {tot}", can);
                 });
            var mid = p.E("grow shrink");
            var bar = mid.E("toolbar");
            bar.L(CatName[cat], "h1 h grow");
            allAction = () =>
            {
                if (BuyAll() == 0) Sfx.Play("deny");
                screenDirty = true;
            };
            bar.B("Buy everything", () => allAction(), "small").name = "buy-all";
            var ab = bar.B("",
                           () =>
                           {
                               AutoBuy = !AutoBuy;
                               screenDirty = true;
                           },
                           "small ghost");
            var hm = bar.B("",
                           () =>
                           {
                               hideMax = !hideMax;
                               Open("shop");
                           },
                           "small ghost");
            ab.name = "auto";
            hm.name = "max";
            var grid =
                new ScrollView(ScrollViewMode.Vertical) { horizontalScrollerVisibility = ScrollerVisibility.Hidden }.Cls("grid");
            mid.Add(grid);
            var det = p.E("detail", true);
            bool first = true, removeMaxed = false;
            Upgrade fallback = null;
            foreach (var u in Content.Upgrades)
            {
                if ((int)u.cat != cat || hideMax && g.S.up[u.index] >= u.max) continue;
                var e = grid.contentContainer.E("card" + (Sig(u) ? " sig" : "") + (first ? " first" : ""), true);
                first = false;
                fallback ??= u;
                e.name = "u-" + u.id;
                var r = e.E("row");
                r.E("disc").Ic(u.icon);
                r.L(u.name, "t h");
                e.E("grow");
                var pr = e.E("pips");
                var pips = new VisualElement[u.max];
                for (int i = 0; i < u.max; i++) pips[i] = pr.E("pip");
                var price = e.L("", "price h");
                void Buy(bool all)
                {
                    int n = 0;
                    while (g.TryBuy(u))
                    {
                        n++;
                        if (!all) break;
                    }
                    if (n == 0)
                        Sfx.Play("deny", .6f);
                    else
                    {
                        e.AddToClassList("bought");
                        e.schedule.Execute(() => e.RemoveFromClassList("bought")).StartingIn(110);
                    }
                    screenDirty = true;
                }
                e.Go(
                    () =>
                    {
                        if (In.Device == Device.Touch && sel != u)
                        {
                            sel = u;
                            Sfx.Play("hover", .5f);
                            refresh();
                        }
                        else
                            Buy(false);
                    },
                    () =>
                    {
                        sel = u;
                        Detail(det);
                    },
                    () => Buy(true));
                refresh += () =>
                {
                    int l = g.S.up[u.index];
                    bool mx = l >= u.max, rv = g.S.Revealed(u);
                    if (hideMax && mx) removeMaxed = true;
                    e.On("can", g.S.CanBuy(u));
                    e.On("max", mx);
                    e.On("shut", !rv);
                    e.On("sel", sel == u);
                    price.Set(mx ? "Maxed" : !rv ? "Needs " + Content.U[u.req].name : Num.Money(g.S.Cost(u)));
                    for (int i = 0; i < pips.Length; i++) pips[i].On("on", i < l);
                };
            }
            if (sel == null || grid.Q("u-" + sel.id) == null)
            {
                sel = fallback;
                if (lastName?.StartsWith("detail-") == true) lastName = sel == null ? "max" : "u-" + sel.id;
            }
            if (fallback == null)
            {
                hm.AddToClassList("first");
                grid.contentContainer.L("Everything here is maxed out.", "none h");
            }
            refresh += () =>
            {
                if (removeMaxed)
                {
                    Open("shop");
                    return;
                }
                ab.Text(AutoBuy ? "Auto-buy: on" : "Auto-buy: off");
                hm.Text(hideMax ? "Show maxed" : "Hide maxed");
                Detail(det);
            };
        }
        static bool Sig(Upgrade u) => u.fx[0].op == Op.Flag;
        void Detail(VisualElement d)
        {
            var u = sel;
            var g = Game.I;
            if (u == null)
            {
                d.Clear();
                detKey = null;
                return;
            }
            int l = g.S.up[u.index];
            bool mx = l >= u.max, can = g.S.CanBuy(u), rv = g.S.Revealed(u);
            string key = $"{u.id}{l}{can}{g.S.Cost(u)}{g.S.points}";
            if (key == detKey) return; // rebuilding under the mouse would eat the click
            detKey = key;
            d.Clear();
            Hero(d, u.icon);
            d.L(u.name, "t h");
            d.L(In.Say(u.desc), "d pic");
            d.L(u.max == 1 ? "One-time upgrade" : $"Level {l} of {u.max}", "lv h");
            var next = mx ? null : g.S.With(u, null);
            foreach (var f in u.fx)
            {
                if (f.op == Op.Flag)
                {
                    Line(d, "Unlocks", Cap(Content.StatName(f.s)), null);
                    continue;
                }
                Line(d, Cap(Content.StatName(f.s)), Content.Val(f.s, g.St[f.s]),
                     next == null ? null : Content.Val(f.s, next[f.s]));
            }
            d.E("grow");
            if (mx)
            {
                d.L("Nothing left to improve.", "foot");
                return;
            }
            if (!rv)
            {
                d.L("Buy " + Content.U[u.req].name + " first.", "foot");
                return;
            }
            void Do(bool all)
            {
                int n = 0;
                while (g.TryBuy(u))
                {
                    n++;
                    if (!all) break;
                }
                if (n == 0) Sfx.Play("deny", .6f);
                screenDirty = true;
            }
            d.B("Buy  " + Num.Money(g.S.Cost(u)), () => Do(false), can ? "wide" : "wide off").name = "detail-buy";
            if (u.max - l > 1)
                d.B("Buy as many as you can", () => Do(true), can ? "wide ghost" : "wide ghost off").name = "detail-buy-max";
        }
        static void Hero(VisualElement d, string icon)
        {
            var h = d.E("hero");
            h.E("seal");
            h.Ic(icon);
        }
        static void Line(VisualElement d, string k, string a, string b)
        {
            var r = d.E("line");
            r.L(k, "a");
            r.L(a, b == null ? "b new h" : "b h");
            if (b == null) return;
            r.Ic("caret-right");
            r.L(b, "b new h");
        }
        static string Cap(string s) => s.Length == 0 ? s : char.ToUpperInvariant(s[0]) + s.Substring(1);

        // ---------------- knacks ----------------
        void KnackTree(VisualElement p)
        {
            var g = Game.I;
            Cats(p, kcat,
                 _ => true,
                 i =>
                 {
                     int have = 0, tot = 0, can = 0;
                     foreach (var k in Content.Knacks)
                         if ((int)k.cat == i)
                         {
                             have += g.S.kn[k.index];
                             tot += k.max;
                             if (g.S.CanLearn(k)) can++;
                         }
                     return ($"{have} / {tot}", can);
                 });
            var mid = p.E("grow shrink");
            var bar = mid.E("toolbar");
            bar.L(CatName[kcat], "h1 h");
            bar.L("Level up to earn points. Knacks are yours for good.", "sub");
            var tree = mid.E("tree");
            var det = p.E("detail", true);
            for (int c = 0; c < 3; c++)
            {
                VisualElement col = null;
                foreach (var k in Content.Knacks)
                {
                    if ((int)k.cat != kcat || k.col != c) continue;
                    col ??= tree.E("kcol");
                    var link = k.row > 0 ? col.E("link") : null;
                    var e = col.E("node" + (k.special ? " sp" : "") + (c == 0 && k.row == 0 ? " first" : ""), true);
                    e.name = "k-" + k.id;
                    var o = e.E("orb");
                    o.Ic(k.icon);
                    var x = e.E("grow shrink");
                    x.L(k.name, "kn h");
                    var l = x.L("", "lv");
                    ksel ??= k;
                    void Learn(bool all)
                    {
                        int n = 0;
                        while (g.S.Learn(k))
                        {
                            n++;
                            if (!all) break;
                        }
                        Sfx.Play(n > 0 ? "learn" : "deny");
                        if (n > 0) Game.Dirty();
                        screenDirty = true;
                    }
                    e.Go(
                        () =>
                        {
                            if (In.Device == Device.Touch && ksel != k)
                            {
                                ksel = k;
                                Sfx.Play("hover", .5f);
                                refresh();
                            }
                            else
                                Learn(false);
                        },
                        () =>
                        {
                            ksel = k;
                            KnackDetail(det);
                        },
                        () => Learn(true));
                    refresh += () =>
                    {
                        int n = g.S.kn[k.index];
                        bool open = g.S.KnackOpen(k);
                        e.On("open", open);
                        e.On("can", g.S.CanLearn(k));
                        e.On("some", n > 0);
                        e.On("max", n >= k.max);
                        e.On("sel", ksel == k);
                        l.Set(n >= k.max ? "Mastered" : $"{n} of {k.max}");
                        link?.On("on", open);
                    };
                }
            }
            refresh += () => KnackDetail(det);
        }
        void KnackDetail(VisualElement d)
        {
            var k = ksel;
            if (k == null) return;
            var g = Game.I;
            int l = g.S.kn[k.index];
            bool can = g.S.CanLearn(k), open = g.S.KnackOpen(k);
            string key = $"{k.id}{l}{can}{g.S.points}{g.S.upgradesBought}";
            if (key == detKey) return;
            detKey = key;
            d.Clear();
            Hero(d, k.icon);
            d.L(k.name, "t h");
            d.L(Content.FxText(k.fx) + (k.fx.op == Op.Flag ? "." : " for every point."), "d");
            d.L($"Level {l} of {k.max}", "lv h");
            if (k.fx.op == Op.Flag)
                Line(d, "Unlocks", Cap(Content.StatName(k.fx.s)), null);
            else
                Line(d, Cap(Content.StatName(k.fx.s)), Content.Val(k.fx.s, g.St[k.fx.s]),
                     l >= k.max ? null : Content.Val(k.fx.s, g.S.With(null, k)[k.fx.s]));
            d.E("grow");
            if (l >= k.max)
            {
                d.L("Mastered.", "foot");
                return;
            }
            if (!open)
            {
                d.L("Learn the knack above it first.", "foot");
                return;
            }
            var b = d.B($"Learn  {k.price} point{(k.price > 1 ? "s" : "")}",
                        () =>
                        {
                            if (g.S.Learn(k))
                            {
                                Sfx.Play("learn");
                                Game.Dirty();
                            }
                            else
                                Sfx.Play("deny");
                            screenDirty = true;
                        },
                        can ? "wide" : "wide off");
            b.name = "detail-learn";
            d.L(g.S.points == 1 ? "You have 1 point." : $"You have {g.S.points} points.", "foot");
        }

        // ---------------- ledger ----------------
        void Ledger(VisualElement p)
        {
            var g = Game.I;
            var s = g.S;
            p.AddToClassList("col");
            var tabs = p.E("toolbar");
            void T(string id, string t)
            {
                var b = tabs.B(t, () => SetLedgerTab(id), ltab == id ? "ledger-tab small first" : "ledger-tab small ghost");
                b.name = "ledger-" + id;
            }
            T("stats", "Books");
            T("ach", $"Rap sheet  {s.done.Count}/{Content.Achievements.Count}");
            T("finds", $"Finds  {s.relics.Count}/9");
            var sv =
                new ScrollView(ScrollViewMode.Vertical) { horizontalScrollerVisibility = ScrollerVisibility.Hidden }.Cls("grow");
            p.Add(sv);
            var w = sv.contentContainer.E("sheet");
            if (ltab == "stats")
            {
                VisualElement cur = null;
                void Sec(string n)
                {
                    cur = w.E("stats");
                    cur.L(n, "sec h");
                }
                void St(string ic, string k, string v)
                {
                    var e = cur.E("stat");
                    e.Ic(ic);
                    e.L(k, "k grow");
                    e.L(v, "v h");
                }
                Sec("Money");
                St("money", "Earned", Num.Money(s.earned));
                St("shopping-bag", "Spent", Num.Money(s.spent));
                St("chart-bar", "Most at once", Num.Money(s.Get("peak")));
                St("lightning", "Right now, each second", Num.Money(g.recentRate));
                St("crosshair", "Critical shreds", Num.Short(s.Get("crit")));
                St("clover", "Lucky bundles", Num.Short(s.Get("lucky")));
                Sec("The vault");
                St("confetti", "Bundles shredded", Num.Short(s.shredded));
                St("broom", "Cleared", Num.Pct(Math.Max(0, 1 - Pile.I.Remaining / (double)VaultLayout.TotalBundles)));
                St("map-trifold", "Deepest floor", World.LevelName[World.I.seenLevel]);
                St("money-wavy", "Golden notes cashed", s.Get("note").ToString("0"));
                St("treasure-chest", "Chests opened", s.Get("chest") + " of 5");
                St("bird", "Magpie deliveries", Num.Short(s.Get("drone")));
                Sec("You");
                St("timer", "On the clock", Num.Time(s.played));
                St("star", "Level", s.level.ToString());
                St("arrow-fat-line-up", "Upgrades bought", s.upgradesBought.ToString());
                St("sparkle", "Knacks learned", s.knacksLearned.ToString());
                St("fire", "Signature moves", Num.Short(s.Get("sig")));
                St("person-simple-run", "Walked", Num.Short(s.Get("walk")) + " m");
            }
            else if (ltab == "ach")
            {
                foreach (var pass in new[] { true, false })
                    foreach (var a in Content.Achievements)
                    {
                        bool d = s.done.Contains(a.id);
                        if (d != pass) continue;
                        var e = w.E("ach" + (d ? " got" : ""));
                        e.E("disc").Ic(d ? "trophy" : "lock-simple");
                        var t = e.E("grow shrink");
                        t.L(a.name, "k h");
                        t.L(a.desc, "v");
                        if (d || a.goal <= 1) continue;
                        t.Bar().f.Frac((float)(a.value(s) / a.goal));
                    }
            }
            else
                foreach (var r in Content.Relics)
                {
                    bool d = s.relics.Contains(r.id);
                    var e = w.E("find" + (d ? " got" : ""));
                    var im = e.E("photo");
                    if (d)
                        im.Pic("Pics/find_" + r.id, "im");
                    else
                        im.Ic("magnifying-glass");
                    var t = e.E("grow shrink");
                    t.L(d ? r.name : "Still buried", "k h");
                    t.L(d ? r.lore : "Keep digging.", "v");
                    if (d) t.L(Content.FxText(r.fx), "fx h");
                }
        }

        // ---------------- small windows ----------------
        VisualElement Box(VisualElement v, string title, string c = "")
        {
            var b = v.E("box " + c, true);
            b.E("rosette");
            b.L(title, "mt h");
            b.E("weave");
            return b;
        }
        void Pause(VisualElement v)
        {
            var g = Game.I;
            var b = Box(v, "Lying low");
            b.L(Director.I.Current is TaskDef t && Ending.Override == null ? In.Say(t.text) : "Catch your breath.", "sub c pic");
            b.B("Back to work", () => Open(null), "first", "play");
            b.B("Wardrobe", () => Open("hats"), "ghost", "baseball-cap");
            b.B("Settings", () => Open("settings"), "ghost", "gear-six");
            if (!Director.I.Busy)
                b.B("I'm stuck",
                    () =>
                    {
                        Open(null);
                        World.I.Express(-1);
                    },
                    "ghost", "map-pin");
            b.B("Save and quit to menu",
                () =>
                {
                    Open(null);
                    g.Save();
                    g.playing = false;
                    UnityEngine.SceneManagement.SceneManager.LoadScene(0);
                },
                "red", "sign-out");
        }
        void Sure(VisualElement v)
        {
            var b = Box(v, ask.title);
            b.L(ask.text, "sub c");
            b.B(ask.yes, () => ask.act(), "red");
            b.B("Never mind", () => Open(ask.back), "ghost first");
        }
        void SettingsMenu(VisualElement v)
        {
            var b = Box(v, "Settings", "wide");
            var sv =
                new ScrollView(ScrollViewMode.Vertical) { horizontalScrollerVisibility = ScrollerVisibility.Hidden }.Cls("sets");
            b.Add(sv);
            var w = sv.contentContainer;
            void Slide(string n, float lo, float hi, float step, Func<float> get, Action<float> set, Func<float, string> fmt)
            {
                var r = w.E("set", true);
                r.name = "s-" + n;
                r.L(n, "sl h");
                var minus = r.E("nub", true);
                minus.Ic("minus");
                var track = r.E("track", true);
                var rail = track.E("bar");
                var fill = rail.E("f");
                var knob = track.E("knob");
                var plus = r.E("nub", true);
                plus.Ic("plus");
                var val = r.L("", "sv h");
                void Show()
                {
                    float k = Mathf.InverseLerp(lo, hi, get());
                    fill.Frac(k);
                    knob.style.left = Length.Percent(k * 100);
                    val.Set(fmt(get()));
                }
                void To(float x)
                {
                    x = Mathf.Clamp(Mathf.Round(x / step) * step, lo, hi);
                    if (Mathf.Approximately(x, get())) return;
                    set(x);
                    Show();
                    Sfx.Play("hover", .5f);
                }
                void Drag(Vector3 p) =>
                    To(Mathf.Lerp(lo, hi, Mathf.InverseLerp(track.worldBound.xMin, track.worldBound.xMax, p.x)));
                track.RegisterCallback<PointerDownEvent>(e =>
                                                         {
                                                             track.CapturePointer(e.pointerId);
                                                             Drag(e.position);
                                                             e.StopPropagation();
                                                         });
                track.RegisterCallback<PointerMoveEvent>(e =>
                                                         {
                                                             if (track.HasPointerCapture(e.pointerId)) Drag(e.position);
                                                         });
                track.RegisterCallback<PointerUpEvent>(e => track.ReleasePointer(e.pointerId));
                minus.RegisterCallback<ClickEvent>(
                    _ => To(get() - step));
                plus.RegisterCallback<ClickEvent>(
                    _ => To(get() + step));
                r.Go(null, null, null, d => To(get() + d * step));
                Show();
            }
            void Flip(string n, Func<bool> get, Action<bool> set)
            {
                var r = w.E("set", true);
                r.name = "s-" + n;
                r.L(n, "sl h");
                r.E("grow");
                var sw = r.E("switch");
                sw.E("knob");
                void Show() => sw.On("on", get());
                void Do()
                {
                    set(!get());
                    Show();
                    Sfx.Play("click", .6f);
                }
                r.Go(Do, null, null,
                     _ => Do());
                Show();
            }
            string P(float x) => Num.Pct(x);
            w.L("Sound", "sec h");
            Slide("Sound effects", 0, 1, .05f, () => Settings.Sfx, x => Settings.Sfx = x, P);
            Slide("Music", 0, 1, .05f, () => Settings.Music, x => Settings.Music = x, P);
            Slide("Voices", 0, 1, .05f, () => Settings.Voice, x => Settings.Voice = x, P);
            w.L("Looking around", "sec h");
            Slide("Look speed", .2f, 3, .1f, () => Settings.Sens, x => Settings.Sens = x, x => x.ToString("0.0"));
            Flip("Look upside down", () => Settings.InvertY, x => Settings.InvertY = x);
            Slide("Field of view", 60, 105, 5, () => Settings.Fov, x => Settings.Fov = x, x => x.ToString("0"));
            Flip("Head bob", () => Settings.Bob, x => Settings.Bob = x);
            Slide("Screen shake", 0, 1, .1f, () => Settings.Shake, x => Settings.Shake = x, P);
            Flip("Controller rumble", () => Settings.Rumble,
                 x =>
                 {
                     Settings.Rumble = x;
                     if (x) In.Rumble(.4f, .4f, .2f);
                 });
            w.L("Picture", "sec h");
            Slide("Money detail", .5f, 1.6f, .1f, () => Settings.Quality, x => Settings.Quality = x, P);
            Slide("Text size", .8f, 1.3f, .05f, () => Settings.Ui, x => Settings.Ui = x, P);
            if (!Application.isMobilePlatform) Flip("Full screen", () => Screen.fullScreen, x => Screen.fullScreen = x);
#if UNITY_IOS
            w.L("Help", "sec h");
            w.B("Game support", () => Application.OpenURL(Links.Support), "ghost");
            w.B("Privacy policy", () => Application.OpenURL(Links.Privacy), "ghost");
#endif
            b.B("Done", Back);
        }
        void Wardrobe(VisualElement v)
        {
            var g = Game.I;
            var b = Box(v, "Wardrobe", "wide");
            var sv =
                new ScrollView(ScrollViewMode.Vertical) { horizontalScrollerVisibility = ScrollerVisibility.Hidden }.Cls("sets");
            b.Add(sv);
            var w = sv.contentContainer.E("hats");
            foreach (var h in Content.Hats)
            {
                bool own = g.S.hats.Contains(h.id), on = g.S.hat == h.id;
                var e = w.E("hat" + (on ? " on first" : "") + (own ? "" : " shut"), true);
                e.name = "h-" + h.id;
                var im = e.E("photo");
                if (!own)
                    im.Ic("lock-simple");
                else if (h.mesh == null)
                    im.Ic("ear");
                else
                    im.Pic("Pics/hat_" + h.id, "im");
                e.L(h.name, "k h");
                e.L(own ? h.perk : h.how, "v");
                e.Go(() =>
                     {
                         if (!own)
                         {
                             Sfx.Play("deny");
                             return;
                         }
                         g.S.hat = h.id;
                         g.S.Recalc();
                         Sfx.Play("learn", .6f);
                         Game.Dirty();
                         lastName = "h-" + h.id;
                         Open("hats");
                     });
            }
            b.B("Done", Back);
        }

        // ---------------- main menu ----------------
        void MainMenu(VisualElement v)
        {
            v.E("menushade");
            var m = v.E("menu");
            m.E("logo");
            m.L("One vault. Two raccoons. A billion bundles to shred.", "tag");
            if (Game.HasSave) m.B("Continue", () => Director.I.Begin(true), "first", "play");
            m.B(Game.HasSave ? "New heist" : "Start the heist",
                () =>
                {
                    if (!Game.HasSave)
                        Director.I.Begin(false);
                    else
                        Ask("Start again?", "Your old vault will be refilled, right to the brim. All progress in it is lost.",
                            "Wipe it and start", () => Director.I.Begin(false));
                },
                Game.HasSave ? "ghost" : "first", Game.HasSave ? "arrow-clockwise" : "play");
            m.B("Settings", () => Open("settings"), "ghost", "gear-six");
            m.B("Credits", () => Open("about"), "ghost", "hand-heart");
            if (!Web && !Application.isMobilePlatform) m.B("Quit", Application.Quit, "ghost", "sign-out");
            if (Record.Best > 0) v.L("Best heist  " + Num.Time(Record.Best, true), "best h");
            v.L("v" + Application.version, "ver");
        }
        void About(VisualElement v)
        {
            var b = Box(v, "Credits", "wide");
            void P(string k, string t)
            {
                var r = b.E("line");
                r.L(k, "a");
                r.L(t, "b h");
            }
            P("Models", "Blender");
            P("Engine", "Unity");
            P("Voices, sound and music", "ElevenLabs");
            P("Lettering", "Lilita One and Nunito");
            P("Icons", "Phosphor");
            b.L("Legal Tenderizer is free and open source.", "sub c");
            b.B("See how it's made", () => Application.OpenURL(Links.Code), "ghost", "github-logo");
#if !UNITY_IOS
            b.B("Buy me a coffee", () => Application.OpenURL(Links.Coffee), "", "coffee");
#endif
            b.B("Back", Back, "ghost first");
        }
        void Credits(VisualElement v)
        {
            var s = Game.I.S;
            var b = Box(v, "Debt settled", "wide");
            b.L("The vault is empty. Gus is full. You are, technically, in prison.", "sub c");
            void R(string k, string t) => Line(b, k, t, null);
            R("Time on the clock", Num.Time(s.played, true));
            if (Record.Best > 0 && Record.Best < s.played) R("Your best", Num.Time(Record.Best, true));
            R("Bundles shredded", Num.Full(s.shredded));
            R("Money earned", Num.Money(s.earned));
            R("Rap sheet", s.done.Count + " of " + Content.Achievements.Count);
            R("Finds", s.relics.Count + " of 9");
            b.L("New hat for your next heist: King of Nothing Left", "fx h c");
            b.B("Back to the menu",
                () =>
                {
                    Open(null);
                    Game.I.playing = false;
                    Game.WipeSave();
                    UnityEngine.SceneManagement.SceneManager.LoadScene(0);
                },
                "first");
#if !UNITY_IOS
            b.B("Buy me a coffee", () => Application.OpenURL(Links.Coffee), "ghost", "coffee");
#endif
        }
    }

    public static class Links
    {
        public const string Code = "https://github.com/nearbycoder/legal-tenderizer",
                            Support = "https://nearbycoder.github.io/legal-tenderizer/support/",
                            Privacy = "https://nearbycoder.github.io/legal-tenderizer/privacy/",
                            Coffee = "https://buymeacoffee.com/nearbycoder";
    }
    /// What survives from one heist to the next.
    public static class Record
    {
        public static float Best
        {
            get => PlayerPrefs.GetFloat("best", 0);
            set => PlayerPrefs.SetFloat("best", value);
        }
        public static bool Crown
        {
            get => PlayerPrefs.GetInt("crown", 0) == 1;
            set => PlayerPrefs.SetInt("crown", value? 1: 0);
        }
    }
}
