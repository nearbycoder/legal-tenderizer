using System;
using System.Collections;
using System.Collections.Generic;
using System.Diagnostics;
using System.Globalization;
using System.IO;
using System.Linq;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using Random = UnityEngine.Random;

namespace LT
{
    /// Films the trailer: `-lt-film <folder> [-only S01,S02] [-draft]`. The shots are in Film.Shots.cs.
    /// Time is slowed down so that several moments are drawn and averaged into every frame, which gives real motion blur.
    /// Each clip comes with a list of the sounds the game made, so the mix can put them back in time with the picture.
    [DefaultExecutionOrder(10002)]
    public partial class Film : MonoBehaviour
    {
        const int Fps = 30;
        static string dir;
        static string[] only;
        static bool draft;
        int wide = 2560, high = 1440, sub, open;

        class Key
        {
            public float t, fov, roll;
            public Vector3 p, at;
        }
        readonly List<Key> keys = new List<Key>();
        (float t, float yaw, float pitch)[] gaze;
        float clock, shake, hand, aperture, focusAt;
        Func<(Vector3, Vector3, float)> follow;
        bool rolling, hud;
        int tick;
        string sounds;

        RenderTexture rt, sum, fin;
        Material add;
        Texture2D back;
        Process ffmpeg;
        DepthOfField focus;
        Camera cam;
        class Stage : MonoBehaviour
        {
        }
        Stage stage;

        static string Arg(string n)
        {
            var a = Environment.GetCommandLineArgs();
            int i = Array.IndexOf(a, n);
            return i >= 0 && i + 1 < a.Length ? a[i + 1] : null;
        }
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Boot()
        {
            dir = Arg("-lt-film");
            if (dir == null) return;
            only = Arg("-only")?.Split(',');
            draft = Environment.GetCommandLineArgs().Contains("-draft");
            Directory.CreateDirectory(dir);
            Game.NoSave = true;
            Application.runInBackground = true;
            var g = new GameObject("Film");
            DontDestroyOnLoad(g);
            g.AddComponent<Film>();
        }

        IEnumerator Start()
        {
            AudioListener.volume = 0;
            yield return new WaitForSecondsRealtime(2.5f);
            if (draft) (wide, high) = (640, 360);
            cam = Player.I.cam;
            stage = gameObject.AddComponent<Stage>();
            rt = new RenderTexture(wide, high, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB);
            fin = new RenderTexture(rt.descriptor);
            sum = new RenderTexture(wide, high, 0, RenderTextureFormat.ARGBHalf, RenderTextureReadWrite.Linear);
            back = new Texture2D(wide, high, TextureFormat.RGBA32, false);
            add = new Material(Shader.Find("Hidden/LT/Film") ?? Resources.Load<Shader>("Shaders/Film"));
            var vol = new GameObject("Film focus").AddComponent<Volume>();
            vol.isGlobal = true;
            vol.priority = 100;
            focus = vol.profile.Add<DepthOfField>();
            focus.mode.Override(DepthOfFieldMode.Bokeh);
            focus.focalLength.Override(50);
            Shot.UiOn(wide, high);
            if (GraphicsSettings.currentRenderPipeline is UniversalRenderPipelineAsset urp) urp.renderScale = draft ? 1 : 1.5f;
            if (FindFirstObjectByType<AutoQuality>() is AutoQuality aq) aq.enabled = false;
            FindFirstObjectByType<PileRenderer>().quality = 1.6f / Settings.Quality;

            In.Bot = true;
            Director.I.Begin(false);
            Director.I.StopAllCoroutines();
            Ui.I.StopAllCoroutines();
            Ui.I.EndDialogue();
            Director.I.Busy = false;
            Director.I.task = 15;
            World.I.deliveries = 2;
            Sfx.Heard = (n, v, p) => Note($"{n} {v:0.###} {p:0.###}");
            yield return null;
            foreach (var (name, secs, play) in Shots())
            {
                if (only != null && !only.Any(o => name.StartsWith(o))) continue;
                yield return Roll(name, secs, play);
            }
            Application.Quit();
        }
        void Note(string s)
        {
            if (rolling && clock >= 0) sounds += clock.ToString("0.000", CultureInfo.InvariantCulture) + " " + s + "\n";
        }

        IEnumerator Roll(string name, float secs, Func<IEnumerator> play)
        {
            Reset();
            for (int i = 0; i < 3; i++) yield return null;
            Random.InitState(7);
            clock = -.5f; // a moment for everything to settle
            tick = 0;
            sounds = "";
            stage.StartCoroutine(play());
            (sub, open) = draft ? (2, 1) : aperture > 0 ? (20, 14) : (8, 5);
            Time.captureDeltaTime = 1f / (Fps * sub);
            yield return null;
            Player.Cut(cam);
            ffmpeg = Process.Start(new ProcessStartInfo(
                "ffmpeg", $"-v error -y -f rawvideo -pix_fmt rgba -s {wide}x{high} -r {Fps} -i - -vf vflip,format=yuv420p " +
                              $"-c:v libx264 -preset veryfast -crf {(draft ? 24 : 9)} \"{Path.Combine(dir, name + ".mp4")}\"") {
                UseShellExecute = false, RedirectStandardInput = true
            });
            cam.enabled = false;
            rolling = true;
            while (clock < secs) yield return null;
            rolling = false;
            stage.StopAllCoroutines();
            ffmpeg.StandardInput.Close();
            ffmpeg.WaitForExit();
            File.WriteAllText(Path.Combine(dir, name + ".txt"), sounds);
            Time.captureDeltaTime = 0;
            UnityEngine.Debug.Log($"LT filmed {name} {secs}s");
        }

        // ---------------- every moment ----------------
        void Update()
        {
            if (!rolling && clock >= 0) return;
            clock += Time.deltaTime;
            if (gaze == null || keys.Count > 0) return;
            int i = 0;
            while (i < gaze.Length - 2 && clock > gaze[i + 1].t) i++;
            var a = gaze[i];
            var b = gaze[Mathf.Min(i + 1, gaze.Length - 1)];
            float u = b.t > a.t ? Mathf.SmoothStep(0, 1, (clock - a.t) / (b.t - a.t)) : 1;
            Player.I.yaw = Mathf.LerpAngle(a.yaw, b.yaw, u);
            Player.I.pitch = Mathf.Lerp(a.pitch, b.pitch, u);
        }
        void Pose()
        {
            int i = 0;
            while (i < keys.Count - 2 && clock > keys[i + 1].t) i++;
            Key K(int k) => keys[Mathf.Clamp(k, 0, keys.Count - 1)];
            Key a = K(i), b = K(i + 1), y = K(i - 1), z = K(i + 2);
            float u = b.t > a.t ? Mathf.Clamp01((clock - a.t) / (b.t - a.t)) : 0;
            if (keys.Count == 2)
                u = Mathf.Lerp(u, Mathf.SmoothStep(0, 1, u), .6f); // a move between two points starts and ends softly
            Vector3 C(Vector3 p0, Vector3 p1, Vector3 p2, Vector3 p3) =>
                .5f *
                (2 * p1 + (p2 - p0) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (3 * p1 - p0 - 3 * p2 + p3) * u * u * u);
            Vector3 p = C(y.p, a.p, b.p, z.p), at = C(y.at, a.at, b.at, z.at);
            float t = clock * 1.1f;
            Vector3 N(float s, float f) => new Vector3(Mathf.PerlinNoise(t * f, s) - .5f, Mathf.PerlinNoise(s, t * f) - .5f,
                                                       Mathf.PerlinNoise(t * f, s + 9) - .5f);
            p += N(3, .8f) * hand * .25f;
            if (aperture > 0 && !draft && rolling && clock >= 0)
            {
                // Every exposure looks through another part of the lens, so what is out of focus goes properly soft.
                int k = tick % sub;
                float angle = k * 2.4f, wide = Mathf.Sqrt((k + .5f) / open) * .05f / aperture;
                var right = Vector3.Cross(Vector3.up, at - p).normalized;
                p += (right * Mathf.Cos(angle) + Vector3.up * Mathf.Sin(angle)) * wide;
            }
            shake = Mathf.MoveTowards(shake, 0, Time.deltaTime * 1.2f);
            var e = N(1, 1) * hand * 3 + N(5, 13) * shake * shake * 9;
            cam.transform.SetPositionAndRotation(p, Quaternion.LookRotation(at - p) *
                                                        Quaternion.Euler(e.x, e.y, Mathf.Lerp(a.roll, b.roll, u) + e.z * .6f));
            cam.fieldOfView = Mathf.Lerp(a.fov, b.fov, u);
            focus.focusDistance.Override(focusAt > 0 ? focusAt : Vector3.Distance(p, at));
        }
        void LateUpdate()
        {
            if (!focus) return;
            if (rolling || clock < 0)
            {
                if (keys.Count > 0) Pose();
                if (follow != null)
                {
                    var (p, at, f) = follow();
                    cam.transform.SetPositionAndRotation(p, Quaternion.LookRotation(at - p));
                    cam.fieldOfView = f;
                    focus.focusDistance.Override(Vector3.Distance(p, at));
                }
            }
            focus.active = aperture > 0;
            focus.aperture.Override(aperture);
            if (!rolling || clock < 0) return;
            int k = tick++ % sub;
            if (k >= open) return;
            var was = cam.targetTexture;
            cam.targetTexture = rt;
            cam.aspect = wide / (float)high;
            cam.Render();
            cam.targetTexture = was;
            add.SetFloat("_K", 1f / open);
            add.SetFloat("_Dst", k == 0 ? 0 : 1);
            Graphics.Blit(rt, sum, add);
            if (k < open - 1) return;
            add.SetFloat("_K", 1);
            add.SetFloat("_Dst", 0);
            Graphics.Blit(sum, fin, add);
            if (hud) Shot.Overlay(fin);
            RenderTexture.active = fin;
            back.ReadPixels(new Rect(0, 0, wide, high), 0, 0);
            RenderTexture.active = null;
            var d = back.GetRawTextureData();
            ffmpeg.StandardInput.BaseStream.Write(d, 0, d.Length);
            foreach (var h in AudioHandle.All)
                if (h.s && h.volume > .01f) Note($"~{h.s.clip.name} {h.volume:0.###} {h.pitch:0.###}");
        }
    }
}
