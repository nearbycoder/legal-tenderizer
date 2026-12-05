using System;
using System.Collections;
using System.IO;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.LowLevel;
using UnityEngine.UIElements;

namespace LT
{
    /// `-lt-pad <logfile>` plugs in a pretend Xbox controller, plays with nothing else, and checks that every button on every
    /// screen can be reached.
    public class PadTest : MonoBehaviour
    {
        static string log;
        Gamepad pad;
        int bad;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Boot()
        {
            var a = Cli.Args;
            int i = System.Array.IndexOf(a, "-lt-pad");
            if (i < 0 || i + 1 >= a.Length) return;
            log = a[i + 1];
            File.WriteAllText(log, "");
            Game.NoSave = true;
            Application.runInBackground = true;
            InputSystem.settings.backgroundBehavior = InputSettings.BackgroundBehavior.IgnoreFocus;
            var g = new GameObject("PadTest");
            DontDestroyOnLoad(g);
            g.AddComponent<PadTest>();
        }
        void Say(string s) => File.AppendAllText(log, s + "\n");
        void Check(string what, bool ok, string more = "")
        {
            if (!ok) bad++;
            Say((ok ? "ok    " : "WRONG ") + what + (more == "" ? "" : "   " + more));
        }
        void Send(GamepadState s) => InputSystem.QueueStateEvent(pad, s);
        static WaitForSecondsRealtime W(float t) => new WaitForSecondsRealtime(t);
        IEnumerator Press(GamepadButton b, float hold = .06f)
        {
            Send(new GamepadState(b));
            yield return W(hold);
            Send(new GamepadState());
            yield return W(.15f);
        }
        IEnumerator Trigger(bool right, float hold)
        {
            Send(right ? new GamepadState { rightTrigger = 1 } : new GamepadState { leftTrigger = 1 });
            yield return W(hold);
            Send(new GamepadState());
            yield return W(.15f);
        }
        IEnumerator Screen(string n, bool reading = false)
        {
            yield return W(.45f);
            var (all, lost) = Ui.I.Audit();
            Check($"{n}: {all} buttons, all reachable", (all > 0 || reading) && lost.Count == 0, string.Join(" | ", lost));
        }

        IEnumerator Start()
        {
            var ui = Ui.I;
            AudioListener.volume = 0;
            Application.targetFrameRate = 60;
            Shot.UiOn(1920, 1080);
            yield return W(2.5f);
            ui = Ui.I;
            Check("starts without a controller", In.Device == Device.Keys);
            pad = InputSystem.AddDevice<Gamepad>();
            yield return W(.4f);
            Check("plugging one in switches the hints", In.Device == Device.Pad);
            yield return Screen("main menu");
            Say("      selected " + ui.Selected);
            for (int i = 0; i < 5 && !ui.Selected.Contains("Settings"); i++) yield return Press(GamepadButton.DpadDown);
            yield return Press(GamepadButton.A);
            Check("down, then A opens settings", ui.screen == "settings", ui.screen);
            yield return Screen("settings");
            float was = Settings.Sens, sound = Settings.Music;
            for (int i = 0; i < 4; i++)
            {
                yield return Press(GamepadButton.DpadRight);
                yield return Press(GamepadButton.DpadDown);
            }
            Check("right changes a setting", was != Settings.Sens || sound != Settings.Music, ui.Selected);
            yield return Press(GamepadButton.B);
            Check("B goes back", ui.screen == "menu", ui.screen);
            ui.Open("about");
            yield return Screen("credits page");
            yield return Press(GamepadButton.B);
            Check("B goes back", ui.screen == "menu", ui.screen);

            // start the game and talk through the intro
            ui.Open("menu");
            yield return W(.4f);
            for (int i = 0; i < 4; i++) yield return Press(GamepadButton.DpadUp);
            yield return Press(GamepadButton.A);
            yield return W(1);
            Check("A starts the heist", ui.screen == null, ui.screen + " " + ui.Selected);
            for (int i = 0; i < 60 && (Director.I.Busy || In.Scene); i++)
            {
                yield return Press(GamepadButton.A);
                yield return W(.25f);
            }
            Check("A gets through the conversation", !Director.I.Busy && !In.Scene);

            // playing
            var pl = Player.I;
            var at = pl.transform.position;
            Send(new GamepadState { leftStick = Vector2.up });
            yield return W(1);
            Send(new GamepadState());
            yield return W(.3f);
            Check("left stick walks", Vector3.Distance(at, pl.transform.position) > 1.5f,
                  (pl.transform.position - at).magnitude.ToString("0.0 m"));
            float yaw = pl.yaw;
            Send(new GamepadState { rightStick = Vector2.right });
            yield return W(.5f);
            Send(new GamepadState());
            yield return W(.2f);
            Check("right stick looks", Mathf.Abs(Mathf.DeltaAngle(yaw, pl.yaw)) > 20, (pl.yaw - yaw).ToString("0"));
            at = pl.transform.position;
            float top = at.y;
            Send(new GamepadState(GamepadButton.A));
            for (float t = 0; t < .4f; t += Time.deltaTime)
            {
                top = Mathf.Max(top, pl.transform.position.y);
                yield return null;
            }
            Send(new GamepadState());
            yield return W(.6f);
            Check("A jumps", top - at.y > .4f, (top - at.y).ToString("0.0 m"));
            float eye = pl.cam.transform.position.y;
            Send(new GamepadState(GamepadButton.B));
            yield return W(.5f);
            Check("B ducks", eye - pl.cam.transform.position.y > .2f, (eye - pl.cam.transform.position.y).ToString("0.0 m"));
            Send(new GamepadState());
            yield return W(.4f);

            Director.I.StopAllCoroutines();
            Director.I.Busy = false;
            In.Scene = false;
            pl.Teleport(new Vector3(0, 1, -26));
            pl.yaw = 12;
            pl.pitch = 30;
            yield return W(.8f);
            yield return Trigger(true, 1.5f);
            Check("right trigger grabs money", Game.I.hand.count > 0, Game.I.hand.count + " held");
            pl.Teleport(new Vector3(0, .2f, -41));
            pl.yaw = 180;
            pl.pitch = 4;
            yield return W(.8f);
            var wallet = ui.Hud.Q(className: "wallet");
            float walletHeight = wallet.layout.height, maxHeightChange = 0;
            void MeasureWallet(GeometryChangedEvent e) =>
                maxHeightChange = Mathf.Max(maxHeightChange, Mathf.Abs(e.newRect.height - walletHeight));
            wallet.RegisterCallback<GeometryChangedEvent>(MeasureWallet);
            int level = Game.I.S.level;
            Game.I.S.xp = GameState.XpNeed(level) - .5;
            double cash = Game.I.S.money;
            yield return Trigger(true, 1.2f);
            yield return W(.6f);
            wallet.UnregisterCallback<GeometryChangedEvent>(MeasureWallet);
            Check("right trigger feeds Gus", Game.I.S.money > cash, "$" + Game.I.S.money);
            Check("wallet stays in place through payouts and a level-up",
                  Game.I.S.level > level && walletHeight > 0 && maxHeightChange < .5f, $"height changed by {maxHeightChange:0.##}");

            // the menus in the game, with everything unlocked
            foreach (var u in Content.Upgrades)
                for (int i = 0; i < u.max && u.TimeAt(i) < 112; i++) Game.I.S.up[u.index]++;
            Game.I.S.Recalc();
            Game.I.S.money = 4e11;
            Game.I.S.points = 14;
            Game.I.S.level = 58;
            foreach (var r in Content.Relics) Game.I.S.relics.Add(r.id);
            foreach (var h in Content.Hats)
                if (!Game.I.S.hats.Contains(h.id)) Game.I.S.hats.Add(h.id);
            Director.I.task = 15;
            Game.Dirty();
            yield return W(.5f);
            int slot = Tools.I.slot;
            yield return Press(GamepadButton.RightShoulder);
            Check("RB changes tool", Tools.I.slot != slot, slot + " to " + Tools.I.slot);
            yield return Press(GamepadButton.LeftShoulder);
            Check("LB changes it back", Tools.I.slot == slot, Tools.I.slot.ToString());

            yield return Press(GamepadButton.Y);
            Check("Y opens the shop", ui.screen == "shop", ui.screen);
            for (int c = 0; c < 9; c++)
            {
                ui.Pick(c);
                ui.Open("shop");
                yield return Screen("shop page " + c);
            }
            foreach (var u in Content.Upgrades) Game.I.S.up[u.index] = Mathf.Min(Game.I.S.up[u.index], u.max - 1);
            Game.I.S.Recalc();
            Game.I.S.money = 1e30;
            ui.Pick(0);
            ui.Open("shop");
            yield return W(.4f);
            int had = Game.I.S.upgradesBought;
            yield return Press(GamepadButton.A);
            Check("A buys", Game.I.S.upgradesBought > had, ui.Selected);
            yield return Press(GamepadButton.RightShoulder);
            Check("RB turns the page", ui.screen == "knacks", ui.screen);
            for (int c = 0; c < 9; c++)
            {
                ui.Pick(c);
                ui.Open("knacks");
                yield return Screen("knacks page " + c);
            }
            yield return Press(GamepadButton.RightShoulder);
            Check("RB turns the page", ui.screen == "ledger", ui.screen);
            foreach (var t in new[] { "stats", "ach", "finds" })
            {
                ui.PickTab(t);
                ui.Open("ledger");
                yield return Screen("ledger " + t, true);
            }
            yield return Trigger(true, .06f);
            Check("RT changes the ledger page", ui.Tab == "stats", ui.Tab);
            yield return Press(GamepadButton.B);
            Check("B closes it", ui.screen == null, ui.screen);
            yield return Press(GamepadButton.DpadUp);
            Check("up opens knacks", ui.screen == "knacks", ui.screen);
            yield return Press(GamepadButton.B);
            yield return Press(GamepadButton.DpadRight);
            Check("right opens the ledger", ui.screen == "ledger", ui.screen);
            yield return Press(GamepadButton.B);
            yield return Press(GamepadButton.Start);
            Check("Menu pauses", ui.screen == "pause" && Time.timeScale == 0, ui.screen);
            yield return Screen("pause");
            foreach (var s in new[] { "settings", "hats", "credits" })
            {
                ui.Open(s);
                yield return Screen(s);
            }
            ui.Open("pause");
            yield return W(.4f);
            yield return Press(GamepadButton.Start);
            Check("Menu resumes", ui.screen == null && Time.timeScale == 1, ui.screen);

            // saving, and coming back
            Game.TestDir = Path.Combine(Application.temporaryCachePath, "padtest");
            Directory.CreateDirectory(Game.TestDir);
            Game.NoSave = false;
            var g = Game.I;
            g.S.money = 12345;
            g.bag.count = 777;
            int job = Director.I.task, ups = g.S.upgradesBought, relics = g.S.relics.Count;
            var spot = pl.transform.position;
            Pile.I.Take(new Vector3(4, 2, -8), 3, 1000000);
            yield return null;
            long left = Pile.I.Remaining;
            g.Save();
            Check("the game saves", Game.HasSave);
            g.S.money = 1;
            g.bag.count = 0;
            g.S.relics.Clear();
            Pile.I.Fill(500);
            pl.Teleport(new Vector3(0, 1, -38));
            yield return W(.3f);
            bool ok = g.LoadGame();
            yield return W(.3f);
            Check("and loads", ok && g.S.money >= 12345 && g.S.upgradesBought == ups && g.S.relics.Count == relics);
            Check("money left in the vault is the same", Math.Abs(Pile.I.Remaining - left) < 5e7,
                  left + " then " + Pile.I.Remaining);
            Check("you are where you were", Vector3.Distance(spot, pl.transform.position) < 2,
                  spot + " then " + pl.transform.position);
            Directory.Delete(Game.TestDir, true);
            Game.NoSave = true;
            Game.TestDir = null;

            // pulling the plug
            InputSystem.RemoveDevice(pad);
            yield return W(.4f);
            Check("unplugging pauses the game", ui.screen == "pause" && In.Device == Device.Keys, ui.screen + " " + In.Device);
            // a slow machine settles on a lower quality, and a 30 fps screen keeps the full one
            AutoQuality.Forget();
            for (int i = 0; i < 20; i++) AutoQuality.Judge(.034f * AutoQuality.Pixels);
            Check("a slow machine steps down", AutoQuality.Step > 0 && .034f * AutoQuality.Pixels < 1 / 47f,
                  "step " + AutoQuality.Step);
            AutoQuality.Forget();
            for (int i = 0; i < 20; i++) AutoQuality.Judge(1 / 30f);
            Check("a 30 fps screen does not", AutoQuality.Step == 0, "step " + AutoQuality.Step);
            AutoQuality.Forget();
            Say(bad == 0 ? "ALL GOOD" : bad + " PROBLEMS");
            Application.Quit();
        }
    }
}
