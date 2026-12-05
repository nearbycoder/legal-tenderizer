using System.Collections;
using UnityEngine;

namespace LT
{
    /// The finale: key, door, light, mugshot, cell, timelapse.
    public class Ending : MonoBehaviour
    {
        public static Ending I;
        public Transform door, mugStage, cellStage;
        public Material glowMat;
        Transform leaf, wheel, key;
        public static string Override;
        bool opened;
        Usable use;
        GameObject beam;
        void Awake()
        {
            I = this;
            foreach (var t in door.GetComponentsInChildren<Transform>())
            {
                if (t.name == "Door") leaf = t;
                if (t.name == "Wheel") wheel = t;
            }
            wheel.SetParent(leaf, true);
            mugStage.gameObject.SetActive(false);
            cellStage.gameObject.SetActive(false);
        }
        static readonly string[] Orders = { "One point eight billion counts of littering.", "Turn to the side.",
                                            "Do not smile. Why are you smiling?" };
        static WaitForSeconds W(float t) => new WaitForSeconds(t);
        public void Play() => StartCoroutine(Run());
        IEnumerator Run()
        {
            var g = Game.I;
            var d = Director.I;
            var pl = Player.I;
            var ui = Ui.I;
            Timelapse.I.Snap();
            Sfx.Music = "";
            Sfx.Play("area");
            Game.Big("VAULT EMPTY", "One billion eight hundred million bundles. Gone.");
            for (int i = 0; i < 6; i++)
            {
                Vfx.Confetti(pl.transform.position + Random.insideUnitSphere * 4 + Vector3.up * 3, 70, Vector3.up * 4, 4, .1f, 5);
                yield return W(.3f);
            }
            var nk = World.I.nickel;
            Vfx.Dust(nk.position + Vector3.up, 12, new Color(1, 1, 1, .4f));
            d.MoveNickel(new Vector3(2.6f, -20, 4.6f));
            Override = "Meet Nickel at the round door";
            Game.Say("That's it. That's ALL of it. Come down to the round door, I've got something for you.", 8);
            beam = new GameObject("DoorBeam");
            beam.transform.position = new Vector3(0, -20, 5.5f);
            Vfx.Beam(beam.transform, new Color(2, 1.5f, .6f, 1), 1.4f, 26);
            while (Vector3.Distance(pl.transform.position, nk.position) > 5.5f) yield return null;
            Destroy(beam);
            d.Busy = true;
            pl.yaw = Quaternion.LookRotation(nk.position - pl.transform.position).eulerAngles.y;
            pl.pitch = 6;
            yield return ui.Dialogue(("smile", "Not one bundle left. Look at that floor! I forgot there WAS a floor."),
                                     ("gus_happy", "Gus is full. Gus did not know that could happen."),
                                     ("sly", "So. Funny thing. I found this in my other pants."),
                                     ("wow", "It fits that door. I've no idea what's behind it. Probably more money. Catch!"));
            d.Busy = false;
            key = Instantiate(World.I.keyPrefab).transform;
            key.localScale *= .62f;
            var a = nk.position + Vector3.up * 1.2f;
            Sfx.Play("whoosh");
            for (float u = 0; u < 1; u += Time.deltaTime * 1.1f)
            {
                var b = pl.cam.transform.TransformPoint(new Vector3(.1f, -.16f, .7f));
                key.position = Vector3.Lerp(a, b, u) + Vector3.up * Mathf.Sin(u * Mathf.PI) * 1.5f;
                key.Rotate(0, 720 * Time.deltaTime, 300 * Time.deltaTime);
                yield return null;
            }
            Sfx.Play("relic");
            Vfx.Spark(key.position, 30, Vfx.Gold, 2);
            key.SetParent(pl.cam.transform, true);
            key.localPosition = new Vector3(.16f, -.2f, .62f);
            key.localRotation = Quaternion.Euler(20, 200, 70);
            Tools.I.slot = 0;
            Override = "Open the round door";
            use = new Usable { t = door, off = new Vector3(0, 2, .4f), range = 7,
                               prompt = () => opened ? null : "Turn the golden key", use = () => opened = true };
            World.I.usables.Add(use);
            while (!opened) yield return null;
            d.Busy = true;
            In.Scene = true;
            Override = null;
            Ui.HudHidden = true;
            Destroy(key.gameObject);
            Sfx.Play("clunk");
            g.S.Inc("ending");
            g.CheckAchievements();
            var wr = wheel.localRotation;
            for (float u = 0; u < 1; u += Time.deltaTime * .6f)
            {
                wheel.localRotation = wr * Quaternion.AngleAxis(u * u * 420, wheel.InverseTransformDirection(door.forward));
                yield return null;
            }
            Sfx.Play("creak");
            Sfx.Music = "finale";
            var light = new GameObject("DoorLight").AddComponent<Light>();
            light.transform.position = new Vector3(0, -18, 8.6f);
            light.range = 22;
            light.color = new Color(1, .97f, .88f);
            var lr = leaf.localRotation;
            var ax = leaf.parent.InverseTransformDirection(Vector3.up);
            var p0 = pl.cam.transform.position;
            pl.enabled = false;
            ViewModel.I.gameObject.SetActive(false);
            var r0 = pl.cam.transform.rotation;
            for (float u = 0; u < 1; u += Time.deltaTime * .19f)
            {
                float e = u * u * (3 - 2 * u);
                leaf.localRotation = Quaternion.AngleAxis(-112 * e, ax) * lr;
                light.intensity = e * 420;
                pl.cam.transform.position = Vector3.Lerp(p0, new Vector3(0, -18.2f, 6.2f), e * e);
                pl.cam.transform.rotation =
                    Quaternion.Slerp(r0, Quaternion.LookRotation(new Vector3(0, .02f, 1)), Mathf.Clamp01(e * 2.5f));
                ui.Fade(Mathf.Clamp01((u - .62f) / .36f), Color.white);
                yield return null;
            }
            // ---- caught ----
            yield return W(1.2f);
            Destroy(light.gameObject);
            Cut(mugStage, new Vector3(0, .98f, 3.7f), new Vector3(0, .80f, 0), 33);
            Dress(mugStage);
            yield return W(.2f);
            for (int k = 0; k < 3; k++)
            {
                Sfx.Play("camera");
                ui.Fade(1, Color.white);
                for (float u = 1; u > 0; u -= Time.deltaTime * 1.6f)
                {
                    ui.Fade(u, Color.white);
                    yield return null;
                }
                ui.Fade(0, Color.white);
                ui.Caption("GILDED COUNTY SHERIFF", Orders[k]);
                yield return W(Mathf.Max(k == 2 ? 2.2f : 1.2f, Voice.Say(Orders[k], "sheriff") + .5f));
                if (k < 2)
                {
                    foreach (Transform c in mugStage)
                        if (c.name.StartsWith("Mug_")) c.localRotation = Quaternion.Euler(0, k == 0 ? 78 : 0, 0);
                }
            }
            ui.Caption(null, null);
            yield return Fade(0, 1, .4f, Color.black);
            Sfx.Play("gate");
            mugStage.gameObject.SetActive(false);
            Cut(cellStage, new Vector3(0, 1.25f, 4.3f), new Vector3(0, .86f, 0), 44);
            yield return W(1f);
            yield return Fade(1, 0, 1.2f, Color.black);
            yield return W(.8f);
            In.Scene = false;
            yield return ui.Dialogue(("sly", "In my defense, it DID say 'no entry'."),
                                     ("smile", "Still. Best two hours of my life."),
                                     ("talk", "...You know what they keep in an evidence room?"));
            In.Scene = true;
            ui.Title("THE END?");
            yield return W(3.2f);
            ui.Title(null);
            yield return Fade(0, 1, .8f, Color.black);
            // ---- timelapse ----
            cellStage.gameObject.SetActive(false);
            World.I.enabled = false;
            foreach (Transform c in World.I.transform) c.gameObject.SetActive(false);
            var cam = pl.cam;
            for (float u = 0; u < 1;)
            {
                u += Time.deltaTime / 24f;
                long n = Timelapse.I.Show(Mathf.Clamp01((u - .03f) / .9f));
                float an = Mathf.Lerp(-.35f, .35f, u);
                cam.transform.position = new Vector3(Mathf.Sin(an) * 30, 12.5f, -30);
                cam.transform.rotation = Quaternion.LookRotation(new Vector3(0, -9, 2) - cam.transform.position);
                ui.Fade(Mathf.Clamp01(1 - u * 14), Color.black);
                ui.Caption(Num.Full(n), Num.Time(g.S.played * Timelapse.I.when), true);
                yield return null;
            }
            ui.Caption(null, null);
            ui.Fade(0, Color.black);
            Record.Crown = true;
            if (Record.Best <= 0 || g.S.played < Record.Best) Record.Best = (float)g.S.played;
            PlayerPrefs.Save();
            ui.Open("credits");
            g.Save();
        }
        IEnumerator Fade(float a, float b, float t, Color c)
        {
            for (float u = 0; u < 1; u += Time.deltaTime / t)
            {
                Ui.I.Fade(Mathf.Lerp(a, b, u), c);
                yield return null;
            }
            Ui.I.Fade(b, c);
        }
        void Cut(Transform s, Vector3 p, Vector3 at, float fov)
        {
            s.gameObject.SetActive(true);
            var c = Player.I.cam;
            c.transform.position = s.TransformPoint(p);
            c.transform.rotation = Quaternion.LookRotation(s.TransformPoint(at) - c.transform.position);
            c.fieldOfView = fov;
            Player.Cut(c);
        }
        void Dress(Transform s)
        {
            var h = System.Array.Find(Content.Hats, x => x.id == Game.I.S.hat);
            if (h?.mesh == null) return;
            foreach (Transform c in s)
                if (c.name == "Mug_Player")
                    foreach (Transform t in World.I.hatsPrefab.GetComponentsInChildren<Transform>(true))
                        if (t.name == h.mesh)
                        {
                            var o = Instantiate(t.gameObject, c);
                            o.transform.localPosition = new Vector3(0, 1.205f, 0);
                            o.transform.localRotation = t.rotation;
                            return;
                        }
        }
    }
}
