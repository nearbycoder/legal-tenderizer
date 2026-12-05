using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEngine;

namespace LT
{
    /// Review captures from a built player, no window needed.
    /// `-lt-models <folder>` photographs every model in a small studio. `-lt-screens <folder> [-size WxH] [-device
    /// keys|pad|touch]` captures every screen.
    [DefaultExecutionOrder(10001)]
    public class Album : MonoBehaviour
    {
        public static bool On => mode != null;
        static string dir, mode, device;
        static int W = 1600, H = 900;
        string pending;
        static string Arg(string n)
        {
            var a = System.Environment.GetCommandLineArgs();
            int i = System.Array.IndexOf(a, n);
            return i >= 0 && i + 1 < a.Length ? a[i + 1] : null;
        }
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Boot()
        {
            foreach (var m in new[] { "models", "screens", "places", "pics", "ending" })
                if (Arg("-lt-" + m) is string d)
                {
                    dir = d;
                    mode = m;
                }
            if (mode == null) return;
            device = Arg("-device");
            if (Arg("-size") is string s)
            {
                W = int.Parse(s.Split('x')[0]);
                H = int.Parse(s.Split('x')[1]);
            }
            Directory.CreateDirectory(dir);
            Application.runInBackground = true;
            Game.NoSave = true;
            var g = new GameObject("Album");
            DontDestroyOnLoad(g);
            g.AddComponent<Album>();
        }
        void LateUpdate()
        {
            if (pending != null)
            {
                Shot.Take(pending, W, H);
                pending = null;
            }
        }
        IEnumerator Snap(string n, float settle = .6f)
        {
            yield return new WaitForSecondsRealtime(settle);
            pending = Path.Combine(dir, n + ".png");
            while (pending != null) yield return null;
            yield return null;
        }
        IEnumerator Start()
        {
            AudioListener.volume = 0;
            Application.targetFrameRate = 60;
            yield return new WaitForSecondsRealtime(2.5f);
            if (mode is "models" or "pics")
                yield return Models();
            else if (mode == "places")
                yield return Places();
            else if (mode == "ending")
                yield return Finale();
            else
                yield return Screens();
            Application.Quit();
        }

        // ---------- the ending, from the last bundle to the credits ----------
        IEnumerator Finale()
        {
            Shot.UiOn(W, H);
            In.Bot = true;
            Director.I.Begin(false);
            Director.I.StopAllCoroutines();
            Ui.I.StopAllCoroutines();
            Ui.I.EndDialogue();
            Director.I.Busy = false;
            Ui.HudHidden = false;
            Director.I.task = 15;
            World.I.deliveries = 2;
            Game.I.cleared = true;
            for (int i = 20; i >= 0; i--)
            {
                Pile.I.Fill(i * 50000000L);
                Timelapse.I.Snap();
                yield return null;
            }
            Game.I.S.played = 4300;
            Player.I.Teleport(new Vector3(0, -19.6f, -5));
            Player.I.yaw = 0;
            Ending.I.Play();
            for (int i = 0; i < 130 && Ui.I.screen != "credits"; i++)
            {
                yield return Snap($"{i:00}", 1.1f);
                if (i == 6)
                {
                    Player.I.Teleport(World.I.nickel.position + new Vector3(-1.5f, .2f, -4));
                }
                var key = World.I.usables.Find(u => u.prompt != null && u.prompt() == "Turn the golden key");
                if (key != null)
                {
                    Player.I.yaw = 0;
                    yield return Snap($"{i:00}_key", 1);
                    key.use();
                }
            }
            yield return Snap("credits", 1);
        }

        // ---------- studio ----------
        IEnumerator Models()
        {
            var w = World.I;
            var vm = ViewModel.I;
            var list = new List<(string n, Transform t)>();
            void All(string pre, GameObject p)
            {
                foreach (Transform t in p.transform) list.Add((pre + t.name, t));
                if (p.transform.childCount == 0) list.Add((pre + p.name, p.transform));
            }
            foreach (var n in new[] { "LobbyProps", "Express", "Vault" })
            {
                var g = GameObject.Find(n);
                if (g)
                    foreach (Transform t in g.transform)
                        if (n != "Vault" || t.name.StartsWith("Sign_")) list.Add((n + "_" + t.name, t));
            }
            All("Relic_", w.relicsPrefab);
            All("Hat_", w.hatsPrefab);
            list.Add(("Chest", w.chestPrefab.transform));
            list.Add(("Crate", w.cratePrefab.transform));
            list.Add(("Key", w.keyPrefab.transform));
            list.Add(("Drone", Flock.I.dronePrefab.transform));
            list.Add(("Bucket", vm.bucketPrefab.transform));
            list.Add(("Shovel", vm.shovelPrefab.transform));
            list.Add(("Vacuum", vm.vacuumPrefab.transform));
            foreach (var l in FindObjectsByType<Light>(FindObjectsSortMode.None)) l.enabled = false;
            // The studio is inside the hall, on a layer of its own, so shiny things have a room to reflect.
            var at = new Vector3(0, 6, 0);
            var ui = Ui.I;
            ui.gameObject.SetActive(false);
            Director.I.enabled = false;
            Player.I.enabled = false;
            vm.gameObject.SetActive(false);
            var cam = Player.I.cam;
            cam.transform.SetParent(null);
            cam.fieldOfView = 26;
            cam.backgroundColor = new Color(.16f, .11f, .17f);
            cam.cullingMask = 1 << 31;
            Material wall = null;
            foreach (var r in GameObject.Find("Vault").GetComponentsInChildren<Renderer>())
                if (r.sharedMaterial && r.sharedMaterial.name.StartsWith("Marble_Black"))
                {
                    wall = r.sharedMaterial;
                    break;
                }
            void Slab(Vector3 p, Vector3 s)
            {
                if (mode == "pics") return;
                var g = GameObject.CreatePrimitive(PrimitiveType.Cube);
                g.transform.position = at + p;
                g.transform.localScale = s;
                g.GetComponent<Renderer>().sharedMaterial = wall;
                g.layer = 31;
            }
            Slab(new Vector3(0, -50.1f, 0), new Vector3(400, .2f, 400));
            void L(Vector3 p, Color c, float i, bool sh)
            {
                var l = new GameObject("l").AddComponent<Light>();
                l.type = LightType.Spot;
                l.spotAngle = 60;
                l.range = 200;
                l.intensity = i;
                l.color = c;
                l.transform.position = at + p;
                l.transform.rotation = Quaternion.LookRotation(-p);
                l.shadows = sh ? LightShadows.Soft : LightShadows.None;
            }
            L(new Vector3(-5, 7, 7), new Color(1, .9f, .78f), 230, true);
            L(new Vector3(7, 3, 4), new Color(.65f, .78f, 1), 70, false);
            L(new Vector3(1, 6, -8), new Color(1, .78f, .7f), 200, false);
            if (mode == "pics")
            {
                list.RemoveAll(x => !x.n.StartsWith("Hat_") && !x.n.StartsWith("Relic_"));
                Player.Plain(cam);
            }
            foreach (var (n, src) in list)
            {
                var holder = new GameObject(n).transform;
                var o = Instantiate(src.gameObject, holder);
                o.SetActive(true);
                foreach (var b in o.GetComponentsInChildren<MonoBehaviour>()) Destroy(b);
                foreach (var l in o.GetComponentsInChildren<Light>()) Destroy(l);
                o.transform.localPosition = Vector3.zero;
                o.transform.localRotation =
                    src.parent && src.parent.GetComponent<MeshFilter>() == null && !src.gameObject.scene.IsValid()
                        ? src.rotation
                        : Quaternion.identity;
                if (src.gameObject.scene.IsValid()) o.transform.localScale = src.lossyScale;
                holder.position = at;
                yield return null;
                var rs = o.GetComponentsInChildren<Renderer>();
                foreach (var r in rs) r.gameObject.layer = 31;
                if (rs.Length == 0)
                {
                    Destroy(holder.gameObject);
                    continue;
                }
                var bd = rs[0].bounds;
                foreach (var r in rs) bd.Encapsulate(r.bounds);
                float k = 2 / Mathf.Max(.01f, bd.size.magnitude);
                holder.localScale = Vector3.one * k;
                holder.position = at - (bd.center - at) * k;
                foreach (var r in rs) r.SetPropertyBlock(null);
                File.AppendAllText(Path.Combine(dir, "sizes.txt"),
                                   $"{n}: {bd.size.x:0.00} x {bd.size.y:0.00} x {bd.size.z:0.00} m\n");
                float yaw = 28;
                cam.transform.position = at + Quaternion.Euler(-14, yaw, 0) * Vector3.forward * 5.2f;
                cam.transform.rotation = Quaternion.LookRotation(at - cam.transform.position);
                if (mode == "pics")
                {
                    foreach (var c in new[] { Color.white, Color.black })
                    {
                        cam.backgroundColor = c;
                        yield return Snap(n + (c == Color.white ? "_w" : "_b"), .1f);
                    }
                }
                else
                    yield return Snap(n, .12f);
                Destroy(holder.gameObject);
            }
        }

        // ---------- a tour of the rooms ----------
        IEnumerator Places()
        {
            In.Bot = true;
            Director.I.Begin(false);
            yield return null;
            Director.I.StopAllCoroutines();
            Ui.I.StopAllCoroutines();
            Ui.I.EndDialogue();
            Director.I.Busy = false;
            Ui.HudHidden = true;
            Ui.I.gameObject.SetActive(false);
            var pl = Player.I;
            pl.enabled = false;
            ViewModel.I.gameObject.SetActive(false);
            foreach (var rp in FindObjectsByType<ReflectionProbe>(FindObjectsSortMode.None))
            {
                if (rp.customBakedTexture is not RenderTexture c)
                {
                    Debug.Log("PROBE none " + rp.name + " " + rp.texture);
                    continue;
                }
                var flat = RenderTexture.GetTemporary(c.width, c.height, 0, c.format);
                string log = "PROBE " + c.width + " " + c.format + " real " + QualitySettings.realtimeReflectionProbes + " q " +
                             QualitySettings.GetQualityLevel();
                for (int f = 0; f < 6; f++)
                {
                    Graphics.CopyTexture(c, f, 0, flat, 0, 0);
                    RenderTexture.active = flat;
                    var t = new Texture2D(c.width, c.height, TextureFormat.RGBAFloat, false);
                    t.ReadPixels(new Rect(0, 0, c.width, c.height), 0, 0);
                    t.Apply();
                    Color m = default;
                    foreach (var px in t.GetPixels()) m += px;
                    log += " " + (m / (c.width * c.height));
                    RenderTexture.active = null;
                }
                Debug.Log(log);
                RenderTexture.ReleaseTemporary(flat);
            }
            IEnumerator At(string n, Vector3 p, Vector3 look, float fov = 66)
            {
                pl.transform.position = p;
                pl.cam.transform.SetPositionAndRotation(p, Quaternion.LookRotation(look - p));
                pl.cam.fieldOfView = fov;
                yield return Snap(n, .5f);
            }
            // faces
            yield return At("face_nickel", World.I.nickel.position + new Vector3(.3f, 1.25f, 2.1f),
                            World.I.nickel.position + Vector3.up * 1.0f, 40);
            Voice.Say("A nice long line so that his mouth and paws have something to do while the camera is looking at him.");
            yield return At("face_nickel_talk", World.I.nickel.position + new Vector3(-.5f, 1.25f, 2.1f),
                            World.I.nickel.position + Vector3.up * 1.0f, 40);
            World.I.nickel.GetComponent<Raccoon>().Cheer();
            yield return At("face_nickel_cheer", World.I.nickel.position + new Vector3(0, 1.25f, 2.4f),
                            World.I.nickel.position + Vector3.up * 1.0f, 40);
            yield return At("face_gus", new Vector3(0, 1.8f, -40), new Vector3(0, 2.2f, -46), 46);
            Shredder.I.Pat();
            yield return At("face_gus_love", new Vector3(1.5f, 1.8f, -40), new Vector3(0, 2.2f, -46), 46);
            Shredder.I.Chew(50, false, true);
            Shredder.I.Feeding(true);
            yield return At("face_gus_eat", new Vector3(-1.5f, 1.8f, -40), new Vector3(0, 2.2f, -46), 46);
            Shredder.I.Feeding(false);
            yield return At("lobby_gus", new Vector3(0, 1.7f, -35), new Vector3(0, 1.8f, -46));
            yield return At("lobby_left", new Vector3(4, 1.7f, -34), new Vector3(-14, 1.6f, -44));
            yield return At("lobby_right", new Vector3(-4, 1.7f, -34), new Vector3(14, 1.6f, -44));
            yield return At("lobby_out", new Vector3(0, 1.7f, -45), new Vector3(0, 2.4f, -30));
            yield return At("hall", new Vector3(0, 3.2f, -30), new Vector3(0, 3.5f, 10));
            yield return At("hall_back", new Vector3(0, 6, 24), new Vector3(0, 2, -34));
            yield return At("hall_up", new Vector3(-10, 4, -10), new Vector3(8, 12, 12));
            foreach (var u in Content.Upgrades)
                for (int i = 0; i < u.max && u.TimeAt(i) < 112; i++) Game.I.S.up[u.index]++;
            Game.I.S.Recalc();
            Game.Dirty();
            for (int i = 0; i < 4; i++)
            {
                yield return new WaitForSecondsRealtime(3);
                var d = Flock.I.GetComponentsInChildren<Renderer>()
                            .Select(r => r.transform.position)
                            .OrderBy(x => (x - new Vector3(0, 4, -20)).sqrMagnitude)
                            .FirstOrDefault();
                yield return At("magpies_" + i, d + new Vector3(1.6f, .9f, -2.4f), d, 50);
            }
            Pile.I.Fill(0);
            yield return new WaitForSecondsRealtime(1);
            yield return At("pit", new Vector3(0, 5, -33), new Vector3(0, -12, 4));
            for (int l = 0; l < VaultLayout.Levels; l++)
            {
                float h = VaultLayout.LevelHalf[l], y = VaultLayout.LevelY(l);
                yield return At("level_" + l, new Vector3(-h + 1.5f, y + 1.8f, -h + 2), new Vector3(h * .5f, y + 1.2f, -h + 5));
            }
            yield return At("bottom", new Vector3(0, -18, -6), new Vector3(0, -18, 8));
        }

        // ---------- every screen ----------
        IEnumerator Screens()
        {
            var ui = Ui.I;
            var g = Game.I;
            var pl = Player.I;
            In.Bot = true;
            var dev = device == "pad" ? Device.Pad : device == "touch" ? Device.Touch : Device.Keys;
            Ui.Small = dev == Device.Touch;
            pl.cam.aspect = W / (float)H;
            Shot.UiOn(W, H);
            In.Pick(dev);
            void At(float x, float y, float z, float yaw, float pitch)
            {
                pl.Teleport(new Vector3(x, y, z));
                pl.yaw = yaw;
                pl.pitch = pitch;
            }
            yield return new WaitForSecondsRealtime(.6f);
            yield return Snap("01_menu");
            ui.Open("settings");
            yield return Snap("02_settings");
            ui.Open("about");
            yield return Snap("03_about");
            ui.Open("menu");
            Director.I.Begin(false);
            yield return new WaitForSecondsRealtime(2.4f);
            yield return Snap("04_intro", .1f);
            Director.I.StopAllCoroutines();
            ui.StopAllCoroutines();
            ui.EndDialogue();
            Director.I.Busy = false;
            Ui.HudHidden = false;

            At(0, .2f, -39, 180, 4);
            Game.Say("Walk around a bit first. Get a feel for crime.", 9);
            yield return Snap("05_start", 2.2f);
            At(0, 1, -26, 12, 22);
            Director.I.task = 3;
            In.bFire = true;
            yield return Snap("06_hands", 2.5f);
            In.bFire = false;
            At(3.4f, .1f, -42.4f, 155, 8);
            yield return Snap("07_prompt", 1);
            Game.Say("Gus can wait. Gus would rather not.", 9, "gus");
            yield return Snap("08_gus", 2.2f);
            Game.Say("Attention, valued customers. Gold rush. Please panic in an orderly fashion.", 9, "tannoy");
            yield return Snap("09_tannoy", 2.4f);
            ui.Open("shop");
            yield return Snap("10_shop_start");
            ui.Open("knacks");
            yield return Snap("11_knacks_start");
            ui.Open(null);

            foreach (var u in Content.Upgrades)
                for (int i = 0; i < u.max && u.TimeAt(i) < 112; i++) g.S.up[u.index]++;
            g.S.Recalc();
            g.S.money = 4.2e11;
            g.S.points = 14;
            g.S.level = 58;
            foreach (var r in Content.Relics)
                if (g.S.relics.Count < 4) g.S.relics.Add(r.id);
            foreach (var h in Content.Hats)
                if (g.S.hats.Count < 5 && !g.S.hats.Contains(h.id)) g.S.hats.Add(h.id);
            g.CheckAchievements();
            Game.Dirty();
            Director.I.task = 15;
            for (int s = 0; s < 5; s++)
            {
                At(0, 1, -26, 5, 14);
                In.bSlot = s;
                yield return new WaitForSecondsRealtime(.9f);
                if (s == 1) g.bag.count = 900;
                In.bAlt = s == 1 || s == 4;
                In.bFire = !In.bAlt;
                yield return Snap("2" + s + "_tool", .7f);
                In.bFire = In.bAlt = false;
                yield return new WaitForSecondsRealtime(.3f);
            }
            At(0, 1, -26, 5, 14);
            foreach (var b in new[] { ("money", "2x MONEY", "currency-dollar", 2f),
                                      ("value", "5x BUNDLE VALUE", "money-wavy", 5f),
                                      ("all", "1.5x EVERYTHING", "star-four", 1.5f) })
                g.AddBoost(b.Item1, b.Item2, b.Item3, b.Item4);
            World.I.StartEvent("sale");
            Game.Notify("treasure-chest", "NEW HAT: BORROWED CONE", "+10% shred speed. Put it on in the wardrobe  [PAUSE]");
            Game.Notify("money-wavy", "GOLDEN NOTE", "Feed it to the Gold Teller in the lobby. 3 held");
            World.I.notesHeld = 3;
            g.flow = .5f;
            g.bag.count = 100000;
            g.hand.count = 4000;
            Game.Say("Footsteps upstairs. The tycoon's making a deposit. Act like a bundle!", 9);
            yield return Snap("30_busy", 1.2f);

            foreach (int c in new[] { 0, 3, 8 })
            {
                ui.Pick(c);
                ui.Open("shop");
                yield return Snap("4" + c + "_shop");
            }
            foreach (int c in new[] { 0, 8 })
            {
                ui.Pick(c);
                ui.Open("knacks");
                yield return Snap("5" + c + "_knacks");
            }
            foreach (var t in new[] { "stats", "ach", "finds" })
            {
                ui.PickTab(t);
                ui.Open("ledger");
                yield return Snap("60_ledger_" + t);
            }
            foreach (var s in new[] { "pause", "settings", "hats", "credits" })
            {
                ui.Open(s);
                yield return Snap("7_" + s);
            }
            ui.Open(null);
            yield return Snap("79_after_pause", 1);
            Director.I.Busy = true;
            Ui.HudHidden = true;
            StartCoroutine(ui.Dialogue(("sly", "So. Funny thing. I found this in my other trousers.")));
            yield return Snap("80_dialogue", .9f);
            ui.EndDialogue();
            ui.Caption("GILDED COUNTY SHERIFF", "Charges: 1,800,000,000 counts of littering");
            yield return Snap("81_caption");
            ui.Caption("1,234,567,890", "1:13:48", true);
            yield return Snap("82_counter");
            ui.Caption(null, null);
            ui.Title("THE END?");
            yield return Snap("83_title");
        }
    }
}
