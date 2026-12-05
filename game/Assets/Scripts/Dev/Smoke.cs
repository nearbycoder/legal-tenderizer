using System.Collections;
using System.IO;
using UnityEngine;

namespace LT
{
    /// Self-test for built players: `-lt-smoke <folder>` runs through the main stages, saves screenshots and frame times, then
    /// quits.
    /// Add `-lt-phone` for the phone's graphics settings, `-size WxH`, or `-lt-hold hands` to keep drawing one view for Apple's
    /// graphics profiler.
    /// `-lt-bot <logfile>` plays a whole run at high speed and logs the pacing.
    [DefaultExecutionOrder(10000)]
    public class Smoke : MonoBehaviour
    {
        public static bool On;
        static string dir, bot, hold;
        int held;
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Boot()
        {
            var a = Cli.Args;
            int i = System.Array.IndexOf(a, "-lt-bot");
            if (i >= 0)
                bot = a[i + 1];
            else
                i = System.Array.IndexOf(a, "-lt-smoke");
            if (i < 0 || i + 1 >= a.Length) return;
            dir = a[i + 1];
            On = true;
            Application.runInBackground = true;
            Game.NoSave = true;
            var g = new GameObject("Smoke");
            DontDestroyOnLoad(g);
            g.AddComponent<Smoke>();
        }
        /// The pile submits its draw calls in LateUpdate, so windowless captures must come after it.
        string pending;
        void LateUpdate()
        {
            if (pending == null) return;
            if (hold != null)
            {
                Shot.Cost(Bench.W, Bench.H, 10);
                if (++held > 60) Application.Quit();
                return;
            }
            Shot.Take(pending);
            File.AppendAllText(
                Path.Combine(dir, "smoke.txt"),
                $"{Path.GetFileNameWithoutExtension(pending)}: {Shot.Cost(Bench.W, Bench.H):0.00} ms to draw at {Bench.W}x{Bench.H}\n");
            Bench.Run(Path.Combine(dir, "bench.txt"), Path.GetFileNameWithoutExtension(pending));
            pending = null;
        }
        IEnumerator Start()
        {
            var args = Cli.Args;
            int keep = System.Array.IndexOf(args, "-lt-hold"), size = System.Array.IndexOf(args, "-size");
            if (keep > 0) hold = args[keep + 1];
            if (size > 0)
            {
                var wh = args[size + 1].Split('x');
                Bench.W = int.Parse(wh[0]);
                Bench.H = int.Parse(wh[1]);
            }
            QualitySettings.vSyncCount = 0;
            Application.targetFrameRate = -1;
            yield return new WaitForSecondsRealtime(3);
            if (bot == null)
            {
                if (Application.isBatchMode)
                {
                    Shot.UiOn();
                    yield return new WaitForSecondsRealtime(.5f);
                }
                yield return Snap("menu");
            }
            if (bot != null)
            {
                In.Bot = true;
                Director.I.Begin(false);
                Director.I.StopAllCoroutines();
                Director.I.Busy = false;
                In.Scene = false;
                Ui.HudHidden = false;
                AudioListener.volume = 0;
                Time.captureDeltaTime = 1 / 30f;
                Camera.main.enabled = false;
                Bot.Run(bot);
                while (!Game.I.cleared && Game.I.S.played < 4 * 3600) yield return null;
                yield return new WaitForSecondsRealtime(3);
                Application.Quit();
                yield break;
            }
            In.Bot = true;
            Director.I.Begin(false);
            Director.I.StopAllCoroutines();
            Director.I.Busy = false;
            In.Scene = false;
            Ui.HudHidden = false;
            Player.I.Teleport(new Vector3(0, 1, -26));
            Player.I.yaw = 12;
            Player.I.pitch = 16;
            yield return new WaitForSecondsRealtime(1.5f);
            yield return Snap("hands");
            foreach (var u in Content.Upgrades)
                for (int i = 0; i < u.max && u.TimeAt(i) < 112; i++) Game.I.S.up[u.index]++;
            Game.I.S.Recalc();
            Game.Dirty();
            Director.I.task = 15;
            yield return new WaitForSecondsRealtime(1);
            In.bSlot = 3;
            yield return new WaitForSecondsRealtime(1);
            In.bFire = true;
            yield return new WaitForSecondsRealtime(.7f);
            yield return Snap("vacuum");
            In.bFire = false;
            Player.I.Teleport(new Vector3(0, .1f, -41));
            Player.I.yaw = 180;
            Player.I.pitch = 2;
            In.bFire = true;
            yield return new WaitForSecondsRealtime(.6f);
            yield return Snap("gus");
            In.bFire = false;
            World.I.StartEvent("gold");
            Player.I.Teleport(new Vector3(0, 1, -26));
            Player.I.yaw = 0;
            Player.I.pitch = 8;
            yield return new WaitForSecondsRealtime(.6f);
            yield return Snap("gold");
            Player.I.enabled = false;
            ViewModel.I.gameObject.SetActive(false);
            Ui.HudHidden = true;
            foreach (var (n, st, at, look, fov)
                         in new[] { ("mugshot", Ending.I.mugStage, new Vector3(0, .98f, 3.7f), new Vector3(0, .80f, 0), 33f),
                                    ("cell", Ending.I.cellStage, new Vector3(0, 1.25f, 4.3f), new Vector3(0, .86f, 0), 44f) })
            {
                st.gameObject.SetActive(true);
                var c = Player.I.cam;
                c.transform.position = st.TransformPoint(at);
                c.transform.rotation = Quaternion.LookRotation(st.TransformPoint(look) - c.transform.position);
                c.fieldOfView = fov;
                yield return new WaitForSecondsRealtime(.6f);
                yield return Snap(n);
            }
            Application.Quit();
        }
        IEnumerator Snap(string n)
        {
            if (hold != null && hold != n) yield break;
            float t = 0, worst = 0;
            int c = 0;
            while (t < 1.2f)
            {
                yield return null;
                t += Time.unscaledDeltaTime;
                worst = Mathf.Max(worst, Time.unscaledDeltaTime);
                c++;
            }
            File.AppendAllText(
                Path.Combine(dir, "smoke.txt"),
                $"{n}: {c / t:0} fps, worst frame {worst * 1000:0.0} ms, {Screen.width}x{Screen.height}, focus {Application.isFocused}\n");
            if (Application.isBatchMode)
                pending = Path.Combine(dir, "smoke_" + n + ".png");
            else
                ScreenCapture.CaptureScreenshot(Path.Combine(dir, "smoke_" + n + ".png"));
            yield return new WaitForSecondsRealtime(.5f);
        }
    }
}
