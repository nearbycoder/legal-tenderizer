using System;
using System.Collections;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using UnityEngine;
using Random = UnityEngine.Random;

namespace LT
{
    /// The shots of the trailer, in the order they are cut.
    public partial class Film
    {
        static Vector3 V(float x, float y, float z) => new Vector3(x, y, z);
        static Vector3 On(float x, float z, float up = 0) => V(x, Pile.I.HeightAt(x, z) + up, z);
        static WaitForSeconds W(float t) => new WaitForSeconds(t);
        readonly List<GameObject> props = new List<GameObject>();
        Vector3 nickelHome;
        readonly List<GameObject> hidden = new List<GameObject>();
        bool drained;

        void Reset()
        {
            var w = World.I;
            if (nickelHome == default) nickelHome = w.nickel.position;
            foreach (var o in props) Destroy(o);
            props.Clear();
            keys.Clear();
            gaze = null;
            follow = null;
            hand = .12f;
            shake = aperture = focusAt = 0;
            hud = false;
            Voice.Mime = null;
            Voice.Lips = null;
            In.bFire = In.bAlt = In.bJump = In.bSprint = In.bCrouch = In.bInteract = false;
            In.bMove = Vector2.zero;
            w.nickel.position = nickelHome;
            w.nickel.localScale = Vector3.one * 1.12f;
            w.enabled = true;
            var g = Game.I;
            g.boosts.Clear();
            g.hand.Take(long.MaxValue);
            g.bag.Take(long.MaxValue);
            Pile.I.allGold = false;
            Array.Clear(g.S.up, 0, g.S.up.Length);
            g.S.Recalc();
            if (drained) Pile.I.Fill(VaultLayout.TotalBundles);
            drained = false;
            foreach (var o in hidden)
                if (o) o.SetActive(true);
            hidden.Clear();
            Shredder.I.Feeding(false);
            Shredder.I.heat = 0;
            Player.I.Teleport(V(0, .1f, -38.5f));
            Free();
        }
        /// Puts away the glowing finds and boosts.
        void Tidy()
        {
            World.I.enabled = false;
            foreach (var t in World.I.transform.Cast<Transform>().Append(Flock.I.transform))
                if (t.gameObject.activeSelf)
                {
                    t.gameObject.SetActive(false);
                    hidden.Add(t.gameObject);
                }
        }
        /// The camera is on its own: no player, no paws.
        void Free()
        {
            Player.I.enabled = false;
            Tools.I.enabled = false;
            ViewModel.I.gameObject.SetActive(false);
        }
        /// Through the player's eyes. Each look is a time, a direction and an angle down.
        void Eyes(Vector3 at, params(float, float, float)[] looks)
        {
            keys.Clear();
            gaze = looks;
            Player.I.enabled = true;
            Tools.I.enabled = true;
            ViewModel.I.gameObject.SetActive(true);
            cam.transform.localPosition = Vector3.zero;
            cam.transform.localRotation = Quaternion.identity;
            (_, Player.I.yaw, Player.I.pitch) = looks[0];
            Player.I.Teleport(at);
        }
        /// Moves a character's mouth to a recorded line. `voice.py lips` writes how loud each line is, 60 times a second.
        void Speaks(string who, string line)
        {
            Voice.Mime = who;
            var f = Path.Combine(dir, "..", "lips", line + ".txt");
            if (!File.Exists(f)) return;
            var level = File.ReadAllText(f).Split(' ').Select(x => float.Parse(x, CultureInfo.InvariantCulture)).ToArray();
            Voice.Lips = () =>
            {
                int i = (int)(clock * 60);
                return i >= 0 && i < level.Length ? level[i] : 0;
            };
        }
        void K(float t, Vector3 p, Vector3 at, float fov = 40,
               float roll = 0) => keys.Add(new Key { t = t, p = p, at = at, fov = fov, roll = roll });
        /// Buys everything a player would own this many minutes in.
        void Owns(float minutes)
        {
            var g = Game.I;
            foreach (var u in Content.Upgrades)
                for (int i = 0; i < u.max && u.TimeAt(i) < minutes; i++) g.S.up[u.index]++;
            g.S.Recalc();
            Game.Dirty();
        }
        /// Takes the money down to this height, as if it had been dug out.
        void Drain(float y)
        {
            drained = true;
            var pile = Pile.I;
            for (int j = 0; j < VaultLayout.N; j++)
                for (int i = 0; i < VaultLayout.N; i++)
                {
                    int k = VaultLayout.Idx(i, j);
                    float top =
                        y +
                        (Mathf.PerlinNoise(i * .03f, j * .03f) + .4f * Mathf.PerlinNoise(i * .11f, 9 + j * .11f) - .7f) * 2.6f;
                    pile.count[k] = Mathf.Min(pile.count[k], (int)(Mathf.Max(0, top - pile.floorH[k]) * pile.BundlesPerMeter));
                }
            pile.MarkAll();
        }
        GameObject Prop(Transform from, Vector3 at, float yaw, float scale = 1)
        {
            var o = Instantiate(from.gameObject);
            o.SetActive(true);
            o.transform.position = at;
            o.transform.rotation = Quaternion.Euler(0, yaw, 0);
            o.transform.localScale *= scale;
            props.Add(o);
            return o;
        }
        Light Lamp(Vector3 p, Color c, float power, float range = 14)
        {
            var l = new GameObject("Film lamp").AddComponent<Light>();
            l.transform.position = p;
            l.color = c;
            l.intensity = power;
            l.range = range;
            props.Add(l.gameObject);
            return l;
        }
        /// Two spots side by side at the same height, for two pairs of feet.
        static (Vector3, Vector3) Flat(float z)
        {
            float best = 9, bx = 0, bz = z;
            for (float x = -5; x < 5; x += .25f)
                for (float d = -1.5f; d < 1.5f; d += .25f)
                {
                    float a = Pile.I.HeightAt(x - .8f, z + d), b = Pile.I.HeightAt(x + .8f, z + d),
                          m = Mathf.Abs(a - b) + Mathf.Abs(x) * .004f;
                    if (m < best) (best, bx, bz) = (m, x, z + d);
                }
            return (On(bx - .8f, bz, -.05f), On(bx + .8f, bz, -.05f));
        }
        /// Waits for a Magpie on its way home with a full load.
        IEnumerator Loaded(Action<Transform> got)
        {
            for (;;)
            {
                var d =
                    Flock.I.GetComponentsInChildren<Transform>()
                        .Where(x => x.parent == Flock.I.transform && x.position.z > -19 && x.Find("Carry").gameObject.activeSelf)
                        .OrderBy(x => -x.position.y)
                        .FirstOrDefault();
                if (d && d.position.y > Pile.I.HeightAt(d.position.x, d.position.z) + 1.4f)
                {
                    got(d);
                    clock = -.3f;
                    yield break;
                }
                clock = -1;
                yield return null;
            }
        }
        IEnumerator Every(float seconds, Action what, int times = 999)
        {
            for (int i = 0; i < times; i++)
            {
                what();
                yield return W(seconds);
            }
        }

        static readonly Vector3 Gus = new Vector3(0, 0, -46);
        IEnumerable<(string, float, Func<IEnumerator>)> Shots()
        {
            Transform Star(string n) => Ending.I.cellStage.Find(n);
            Transform mouth = Shredder.I.mouth;

            // ---- behind these walls lie ONE BILLION bundles of cash
            IEnumerator Reveal()
            {
                hand = .06f;
                aperture = 3;
                var a = On(1, -15);
                K(0, a + V(.1f, .24f, -.75f), a + V(.3f, .05f, .2f), 30);
                K(1.7f, a + V(.5f, .34f, -.85f), a + V(.5f, .08f, .5f), 30);
                K(2.9f, a + V(.5f, 2.6f, -6), a + V(.2f, .3f, 6), 48);
                K(4.4f, V(0, 6.6f, -28), V(0, 1, 4), 62);
                K(8, V(0, 7.8f, -31), V(0, 1.6f, 4), 64);
                yield return W(2.3f);
                aperture = 0;
            }
            yield return ("S01", 7.2f, Reveal);

            // ---- two criminal masterminds
            IEnumerator Duo()
            {
                var (l, r) = Flat(-18);
                Tidy();
                Prop(Star("Player"), l, 6);
                Prop(Star("Nickel"), r, -10);
                Lamp(l + V(-3, 4, 4.5f), new Color(1, .78f, .5f), 60);
                Lamp(l + V(4, 2.5f, -3), new Color(.5f, .7f, 1), 50);
                K(0, l + V(.3f, .5f, 3.5f), l + V(.8f, .84f, 0), 38, 3);
                K(4, l + V(1.1f, .6f, 2.6f), l + V(.8f, .82f, 0), 38, -1);
                yield break;
            }
            yield return ("S02", 3.4f, Duo);
            IEnumerator Grabs()
            {
                Owns(6);
                Eyes(On(0, -24), (0, 8, 30), (1.6f, -14, 40), (3.4f, 16, 34));
                In.bFire = true;
                yield break;
            }
            yield return ("S03", 3.4f, Grabs);

            // ---- one tiny problem: every bill is numbered
            IEnumerator Problem()
            {
                hand = .04f;
                aperture = 4;
                var o = new GameObject("bundle");
                props.Add(o);
                o.AddComponent<MeshFilter>().sharedMesh = World.I.bundleMesh;
                var rr = o.AddComponent<MeshRenderer>();
                rr.sharedMaterial = Solo.Mat(World.I.bundleMat);
                Solo.Style(rr, 0, false);
                var at = On(0, -20, .5f);
                o.transform.position = at;
                o.transform.rotation = Quaternion.Euler(-58, 12, 0);
                var b = World.I.bundleMesh.bounds;
                var font = Resources.Load<Font>("Fonts/LilitaOne");
                var no = new GameObject("number").AddComponent<TextMesh>();
                no.font = font;
                no.GetComponent<MeshRenderer>().sharedMaterial = font.material;
                no.text = "No. 0 000 000 001";
                no.anchor = TextAnchor.MiddleCenter;
                no.fontSize = 120;
                no.characterSize = b.size.z * .0083f;
                no.color = new Color(.75f, .08f, .05f);
                no.transform.SetParent(o.transform, false);
                no.transform.localPosition = new Vector3(b.center.x, b.max.y + .002f, b.center.z);
                no.transform.localRotation = Quaternion.Euler(90, 90, 0);
                K(0, at + V(0, .3f, -.95f), at, 34);
                K(3.6f, at + V(.02f, .17f, -.40f), at, 26);
                for (;;)
                {
                    o.transform.rotation = Quaternion.Euler(-58, 14 - Mathf.Min(clock, 3.6f) * 4, 0);
                    yield return null;
                }
            }
            yield return ("S04", 5, Problem);
            IEnumerator Confess()
            {
                Speaks("nickel", "04");
                var n = World.I.nickel.position;
                aperture = 2;
                K(0, n + V(-.6f, 1.3f, 3), n + V(0, 1.12f, 0), 36);
                K(6, n + V(-.25f, 1.28f, 2.3f), n + V(0, 1.18f, 0), 35);
                yield break;
            }
            yield return ("S05", 6, Confess);

            // ---- so they're going to SHRED it
            IEnumerator Teeth()
            {
                hand = .06f;
                var m = mouth.position;
                K(0, m + V(-1.1f, .5f, 2.4f), m + V(0, .1f, 0), 40, -5);
                K(3.6f, m + V(-.2f, .2f, 1.05f), m + V(0, -.02f, 0), 34, 0);
                yield break;
            }
            yield return ("S06", 3.6f, Teeth);
            IEnumerator Shred()
            {
                Shredder.I.Feeding(true);
                stage.StartCoroutine(Every(.16f,
                                           () =>
                                           {
                                               Shredder.I.Chew(4000, Random.value < .3f, Random.value < .25f);
                                               Fly.Send(mouth.position + V(Random.Range(-1.4f, 1.4f), 1.5f, 5), .5f, mouth,
                                                        Vector3.zero, 22, 0, Random.value < .3f, .5f, .9f, 1, 1);
                                           },
                                           18));
                var m = mouth.position;
                K(0, m + V(.5f, -.2f, 2), m + V(0, .2f, 0), 48);
                K(3, m + V(1.4f, .1f, 4.4f), m + V(0, .3f, 0), 52, 4);
                yield return null;
                shake = .8f;
            }
            yield return ("S07", 2.6f, Shred);
            IEnumerator Hungry()
            {
                Speaks("gus", "07");
                Game.I.hand.count = 900000;
                Player.I.transform.position = V(0, 0, -41);
                // a closer look with every word
                void Look(float t, Vector3 from, Vector3 at, float fov, float roll)
                {
                    keys.Clear();
                    K(t, from, at, fov, roll);
                    K(t + 1.4f, Vector3.Lerp(from, at, .06f), at, fov, roll * .6f);
                    shake = .7f;
                }
                Look(0, V(1, 1, -39.6f), V(0, 2.1f, -46), 50, 0);
                while (clock < 1.25f) yield return null;
                Look(1.25f, V(-1.3f, 1.3f, -41.4f), V(0, 2.2f, -46), 48, -5);
                while (clock < 2.45f) yield return null;
                Look(2.45f, V(.4f, 2.1f, -42.4f), V(0, 2.35f, -46), 52, 4);
                for (int i = 0; i < 5; i++)
                {
                    shake = .7f;
                    yield return W(.2f);
                }
            }
            yield return ("S08", 4.2f, Hungry);

            // ---- grab it, scoop it, suck it up, throw it
            IEnumerator Tool(int slot, float minutes, bool alt, params(float, float, float)[] look)
            {
                Owns(minutes);
                Eyes(On(0, -22), look);
                clock = -1.4f;
                yield return null;
                In.bSlot = slot;
                yield return W(.6f);
                In.bFire = !alt;
                In.bAlt = alt;
            }
            yield return ("S09", 2, () => Tool(0, 112, false, (-2, 10, 24), (2, -10, 30)));
            yield return ("S10", 2, () => Tool(2, 60, false, (-2, -16, 26), (2, 12, 30)));
            yield return ("S11", 2.4f, () => Tool(3, 112, false, (-2, 20, 18), (2, -18, 24)));
            IEnumerator Throw()
            {
                Owns(50);
                Eyes(V(1.2f, .1f, -35), (-2, 187, -6), (2, 186, -2));
                clock = -2;
                yield return null;
                In.bSlot = 1;
                Game.I.bag.count = (long)Game.I.BagCap;
                yield return W(1.2f);
                In.bAlt = true;
                while (Tools.I.arc < .72f) yield return null;
                In.bAlt = false;
                clock = -.25f;
            }
            yield return ("S12", 2.4f, Throw);
            IEnumerator Teller(Action extra, Vector3 p0, Vector3 p1, Vector3 at, float fov)
            {
                K(0, p0, at, fov);
                K(3, p1, at, fov);
                yield return W(.3f);
                extra();
            }
            yield return ("S13", 2.6f,
                          () => Teller(
                              () =>
                              {
                                  Fly.Send(V(1, 3, -36), .5f, mouth, Vector3.zero, 160, 1, false, .55f, 1.4f, 1.3f, 1.1f);
                                  stage.StartCoroutine(Bite(.55f));
                              },
                              V(-2.6f, 1.1f, -41.5f), V(-2.2f, 1.2f, -41.2f), V(0, 1.6f, -46), 48));
            IEnumerator Bite(float after)
            {
                yield return W(after);
                shake = 1;
                Shredder.I.Chew(800000, true, true);
                Vfx.Jackpot(mouth.position + V(0, 0, 1));
            }

            // ---- a flock of robot birds
            IEnumerator Birds(Vector3 from, float fov)
            {
                Owns(112);
                clock = -9;
                Transform d = null;
                yield return Loaded(x => d = x);
                Vector3 at = d.position;
                var turn = d.rotation;
                follow = () =>
                {
                    at = Vector3.Lerp(at, d.position, 1 - Mathf.Exp(-16 * Time.deltaTime));
                    turn = Quaternion.Slerp(turn, Quaternion.Euler(0, d.eulerAngles.y, 0), 1 - Mathf.Exp(-3 * Time.deltaTime));
                    return (at + turn * from, Vector3.Lerp(at, d.position, .6f) + Vector3.down * .15f, fov);
                };
            }
            yield return ("S14", 3, () => Birds(V(1, .1f, 2), 46));
            // a squadron of them, over the money and then over Gus
            IEnumerator Squadron(bool home, bool pit = false)
            {
                Owns(112);
                clock = -3;
                while (Flock.I.Count < 2) yield return null;
                yield return W(.2f);
                var model = Flock.I.GetComponentsInChildren<Transform>().First(x => x.parent == Flock.I.transform);
                Tidy();
                clock = -1;
                var birds = new List<Transform>();
                for (int i = 0; i < (home ? 6 : 9); i++)
                {
                    var b = Prop(model, Vector3.zero, 180).transform;
                    b.Find("Carry").gameObject.SetActive(true);
                    birds.Add(b);
                }
                var rotors = birds.SelectMany(b => b.GetComponentsInChildren<Transform>())
                                 .Where(x => x.name.StartsWith("Rotor"))
                                 .ToArray();
                if (home)
                {
                    K(0, V(-2.2f, 1.3f, -40.3f), V(0, 2.55f, -45.5f), 58, -5);
                    K(3, V(-.6f, 1.5f, -39.9f), V(0, 2.55f, -45.5f), 58, 2);
                }
                else if (pit)
                    follow = () =>
                    {
                        float z = 5.6f - clock * 3.4f, x = Mathf.Sin(clock * .5f - 1.6f) * 1.4f;
                        return (V(x, -.9f, z), V(0, -4.1f, z + 7), 58);
                    };
                else
                {
                    K(0, V(-.6f, 4.1f, -13), V(0, 4, 0), 50, -5);
                    K(3, V(.6f, 4.3f, -27), V(0, 4.2f, -14), 54, 4);
                }
                float drop = 0;
                for (;;)
                {
                    for (int i = 0; i < birds.Count; i++)
                    {
                        float row = (i + 1) / 2, side = i % 2 == 0 ? 1 : -1, t = clock;
                        var bob = V(Mathf.Sin(t * 2.1f + i), Mathf.Sin(t * 3.3f + i * 2), 0) * .12f;
                        if (home)
                        {
                            float away = 1 - Mathf.Clamp01((t + .6f - i * .12f) / .8f);
                            birds[i].position = V(side * (1.9f + (i / 2) * .95f), 3.9f - (i / 2) * .55f + away * 1.2f,
                                                  -44.4f + (i / 2) * .5f + away * 7) +
                                                bob;
                            birds[i].rotation = Quaternion.Euler(10 + away * 14, 180 + side * 38, 0);
                        }
                        else if (pit)
                        {
                            birds[i].position = V(side * row * 1.35f, -2.7f + row * .25f, 8.4f + row * 1.2f - t * 3.4f) + bob;
                            birds[i].rotation = Quaternion.Euler(16, 180 + bob.x * 60, -bob.x * 80);
                        }
                        else
                        {
                            birds[i].position = V(side * row * 1.25f, 4 + row * .22f, -9.9f + row * 1.15f - t * 5.3f) + bob;
                            birds[i].rotation = Quaternion.Euler(16, 180 + bob.x * 60, -bob.x * 80);
                        }
                    }
                    foreach (var x in rotors) x.Rotate(x.parent.up, 2100 * Time.deltaTime, Space.World);
                    drop += Time.deltaTime;
                    if (home && drop > .07f)
                    {
                        drop = 0;
                        var b = birds[Random.Range(0, birds.Count)];
                        Fly.Send(b.position + Vector3.down * .5f, .2f, mouth, Vector3.zero, 7, Random.Range(0, 5),
                                 Random.value < .25f, .5f, .3f, 1.1f, 1);
                        Shredder.I.Feeding(true);
                        Shredder.I.Chew(5000, false);
                    }
                    yield return null;
                }
            }
            yield return ("S15", 3, () => Squadron(false));
            yield return ("S16", 3, () => Squadron(true));

            // ---- this stopped being a robbery a long time ago
            IEnumerator Pound()
            {
                Owns(112);
                Eyes(On(0, -20), (0, 10, 14), (.7f, 12, 42), (1.6f, 8, 12));
                clock = -1.2f;
                yield return null;
                In.bSlot = 2;
                yield return W(1.1f);
                In.bAlt = true;
                yield return W(.1f);
                In.bAlt = false;
            }
            yield return ("S17", 2.4f, Pound);
            IEnumerator Pour()
            {
                clock = -1;
                Player.I.transform.position = V(0, 0, -26);
                Tidy();
                K(0, V(-5, 3, -11), V(0, 6.6f, 0), 60, -3);
                K(4, V(-3.4f, 3.6f, -9.6f), V(0, 5.4f, 0), 60, 2);
                float acc = 0;
                for (;;)
                {
                    var c = V(Mathf.Cos(clock) * 2, 0, Mathf.Sin(clock) * 2);
                    Fly.Send(V(c.x, VaultLayout.CeilingY, c.z), 1.6f, null, On(c.x, c.z) + Random.insideUnitSphere * 2, 9,
                             Random.Range(0, 3), false, .75f, .5f, 1.5f, 1.4f);
                    acc += Time.deltaTime;
                    if (acc > .1f)
                    {
                        acc = 0;
                        Pile.I.Add(c, 5, 60000);
                        Vfx.Dust(On(c.x, c.z), 3, new Color(.6f, .95f, .5f, .35f), 7, 2.2f, 1.5f);
                        shake = Mathf.Max(shake, .35f);
                    }
                    drained = true;
                    yield return null;
                }
            }
            yield return ("S19", 3, Pour);
            IEnumerator Overload()
            {
                Owns(112);
                Eyes(On(6, -18), (-2, -30, 18), (2.4f, 24, 22));
                clock = -1.6f;
                yield return null;
                In.bSlot = 3;
                yield return W(.8f);
                In.bAlt = true;
                In.bFire = true;
                yield return W(.1f);
                In.bAlt = false;
            }
            yield return ("S20", 2.6f, Overload);
            IEnumerator GoldRush()
            {
                Pile.I.allGold = true;
                clock = -1;
                K(0, On(-3, -12, .7f), On(1, -4, .4f), 46, 4);
                K(3, On(1, -11, 2.4f), On(1, 4, .2f), 56, -2);
                yield return Every(.2f, () =>
                                        {
                                            var p = On(Random.Range(-3f, 4f), Random.Range(-9f, -3f));
                                            Vfx.Spark(p, 12, Vfx.Gold, 3);
                                            Vfx.Coins(p + Vector3.up * .5f, 8);
                                        });
            }
            yield return ("S21", 2.6f, GoldRush);

            // ---- deeper
            IEnumerator Descent()
            {
                Drain(-13.5f);
                Tidy();
                Lamp(V(0, -5, 0), new Color(1, .7f, .4f), 160, 40);
                hand = .08f;
                clock = -1;
                K(0, V(-9, 9, -26), V(0, -10, 4), 62);
                K(3.4f, V(-3, -4, -13), V(2, -15, 4), 58, 6);
                yield break;
            }
            yield return ("S22", 3.4f, Descent);
            IEnumerator Floor(int l)
            {
                Drain(VaultLayout.LevelY(l) + 2.2f);
                Tidy();
                clock = -1;
                float y = VaultLayout.LevelY(l) + 2.2f, z = -VaultLayout.LevelHalf[l] * .35f;
                yield return W(.5f);
                var a = On(0, z);
                Lamp(a + V(-2.5f, 3, -1), new Color(1, .85f, .6f), 30, 12);
                Lamp(a + V(3, 2, 4), l == 4 ? new Color(1, .3f, .25f) : new Color(.4f, .7f, 1), 30, 12);
                K(0, a + V(-.9f, .5f, -1.6f), a + V(.2f, .1f, .8f), 46, -4);
                K(2.2f, a + V(.5f, .75f, -1.9f), a + V(.2f, .1f, 1), 46, 3);
            }
            yield return ("S23", 2, () => Floor(2));
            yield return ("S24", 2, () => Floor(3));
            yield return ("S25", 2, () => Floor(4));

            // ---- the round door
            IEnumerator Whisper()
            {
                Drain(-40);
                Tidy();
                Speaks("nickel", "13");
                var n = V(1.1f, -20, 4.8f);
                Prop(World.I.nickel, n, 190);
                Lamp(n + V(-2, 2.4f, 2.4f), new Color(1, .78f, .5f), 22, 8);
                Lamp(V(0, -17, 6), new Color(1, .7f, .35f), 30, 10);
                clock = -1;
                aperture = 1.5f;
                K(0, n + V(-1.3f, 1.1f, -2.9f), n + V(-.35f, 1.1f, 0), 42);
                K(6, n + V(-.8f, 1.15f, -2.3f), n + V(-.25f, 1.12f, 0), 40);
                yield break;
            }
            yield return ("S26", 5.6f, Whisper);
            IEnumerator Open()
            {
                Drain(-40);
                Tidy();
                var d = Ending.I.door;
                Transform leaf = null, wheel = null;
                foreach (var t in d.GetComponentsInChildren<Transform>())
                {
                    if (t.name == "Door") leaf = t;
                    if (t.name == "Wheel") wheel = t;
                }
                var l0 = leaf.localRotation;
                var w0 = wheel.localRotation;
                var light = Lamp(V(0, -18, 8.6f), new Color(1, .97f, .88f), 0, 22);
                var ax = leaf.parent.InverseTransformDirection(Vector3.up);
                var wx = wheel.InverseTransformDirection(d.forward);
                Lamp(V(-2.5f, -17, 3), new Color(1, .75f, .45f), 34, 10);
                // the two of them, small, in front of it
                Prop(Star("Player"), V(-.55f, -20, 3.4f), 8);
                Prop(Star("Nickel"), V(.6f, -20, 3.5f), -6);
                clock = -1;
                K(0, V(0, -18.9f, -3), V(0, -18.2f, 8), 46);
                K(5.2f, V(0, -18.7f, .2f), V(0, -18.2f, 8), 50);
                for (;;)
                {
                    float u = Mathf.Clamp01((clock - 1.2f) / 3), e = u * u * (3 - 2 * u);
                    wheel.localRotation = w0 * Quaternion.AngleAxis(Mathf.Clamp01((clock + .4f) / 1.5f) * 300, wx);
                    leaf.localRotation = Quaternion.AngleAxis(-112 * e, ax) * l0;
                    light.intensity = e * 460;
                    if (clock > 5.1f)
                    {
                        leaf.localRotation = l0;
                        wheel.localRotation = w0;
                        yield break;
                    }
                    yield return null;
                }
            }
            yield return ("S27", 5.2f, Open);

            // ---- crime doesn't pay. It SHREDS
            IEnumerator Party()
            {
                var (l, r) = Flat(-18);
                Tidy();
                var p = Prop(Star("Player"), l, 4).GetComponent<Raccoon>();
                var n = Prop(Star("Nickel"), r, -6).GetComponent<Raccoon>();
                Lamp(l + V(-2, 3, 4.5f), new Color(1, .82f, .6f), 110);
                Lamp(l + V(4, 2.5f, -3), new Color(.5f, .7f, 1), 50);
                K(0, l + V(.8f, .6f, 3.4f), l + V(.8f, 1, 0), 42);
                K(3, l + V(.8f, 1.1f, 4.6f), l + V(.8f, 1.1f, 0), 46);
                yield return Every(1.3f, () =>
                                         {
                                             p.Cheer();
                                             n.Cheer();
                                             Vfx.Confetti(l + V(.8f, 5, 1.5f), 90, Vector3.down, 3.5f, .08f, 4, true);
                                             Fly.Send(l + V(0, 9, 0), 5, null, l + V(.8f, 0, -1), 26, 0, Random.value < .3f, 1.5f,
                                                      .5f, 1.2f, 1);
                                         });
            }
            yield return ("S28", 3.2f, Party);
            IEnumerator Feast()
            {
                Shredder.I.Feeding(true);
                clock = -1;
                stage.StartCoroutine(Every(.12f, () =>
                                                 {
                                                     Shredder.I.Chew(90000, Random.value < .5f, Random.value < .3f);
                                                     Fly.Send(mouth.position + V(Random.Range(-3f, 3f), 2, 8), 1, mouth,
                                                              Vector3.zero, 30, Random.Range(0, 5), Random.value < .3f, .6f, 1.4f,
                                                              1.1f, 1);
                                                 }));
                K(0, V(-1.8f, .7f, -41.4f), V(0, 2.2f, -46), 58, 5);
                K(3, V(1.2f, 1.2f, -40.4f), V(0, 2.2f, -46), 60, -4);
                for (;;)
                {
                    shake = Mathf.Max(shake, .35f);
                    yield return null;
                }
            }
            yield return ("S29", 3, Feast);

            IEnumerator Feed()
            {
                Owns(112);
                Eyes(V(.6f, .1f, -41.9f), (-2, 186, 0), (3, 176, 4));
                clock = -1.3f;
                yield return null;
                In.bSlot = 3;
                for (;;)
                {
                    Game.I.hand.count = (long)Game.I.HandCap;
                    Game.I.bag.count = (long)Game.I.BagCap;
                    Game.I.hand.denom = Game.I.bag.denom = (int)(Time.time * 3) % 5;
                    In.bFire = clock > -.5f;
                    yield return null;
                }
            }
            yield return ("S31", 2.6f, Feed);
            IEnumerator Chest()
            {
                var at = On(1, -18, -.12f);
                Tidy();
                var c = Prop(World.I.chestPrefab.transform, at, 200, 1.25f);
                c.transform.rotation = Quaternion.Euler(0, 200, 0) * World.I.chestPrefab.transform.rotation;
                clock = -1;
                Lamp(at + V(1, 2.6f, -2.4f), new Color(1, .85f, .6f), 14, 8);
                K(0, at + V(-.5f, .7f, -2.6f), at + V(0, .45f, 0), 46, -3);
                K(2.4f, at + V(.3f, 1.1f, -2.1f), at + V(0, .5f, 0), 46, 2);
                var lid = c.GetComponentsInChildren<Transform>().First(t => t.name == "Lid");
                var ax = lid.parent.InverseTransformDirection(c.transform.right);
                var r0 = lid.localRotation;
                while (clock < .3f) yield return null;
                Sfx.Play("chest");
                for (float u = 0; u < 1; u += Time.deltaTime * 2)
                {
                    lid.localRotation = Quaternion.AngleAxis(-105 * (1 - Mathf.Pow(1 - u, 3) * Mathf.Cos(u * 9)), ax) * r0;
                    if (u < .12f && u + Time.deltaTime * 2 >= .12f)
                    {
                        Vfx.Jackpot(at + Vector3.up * .6f);
                        Sfx.Play("jackpot");
                    }
                    yield return null;
                }
            }
            yield return ("S32", 2.4f, Chest);
            IEnumerator Hats()
            {
                var at = On(0, -18, -.06f);
                Tidy();
                var p = Prop(Star("Player"), at, 0);
                p.GetComponent<Raccoon>().enabled = false;
                Lamp(at + V(-2, 3, 3.5f), new Color(1, .82f, .6f), 34);
                Lamp(at + V(2.4f, 2, -2), new Color(.5f, .7f, 1), 40);
                K(0, at + V(.5f, 1.05f, 2.3f), at + V(0, .95f, 0), 38);
                K(2.4f, at + V(-.5f, 1.05f, 2.1f), at + V(0, .95f, 0), 38);
                GameObject hat = null;
                int i = 0;
                yield return Every(.25f, () =>
                                         {
                                             if (hat) Destroy(hat);
                                             var hats = Content.Hats.Where(x => x.mesh != null).ToArray();
                                             var id = hats[i++ % hats.Length].mesh;
                                             var src = World.I.hatsPrefab.GetComponentsInChildren<Transform>(true).First(
                                                 t => t.name == id);
                                             hat = Instantiate(src.gameObject, p.transform);
                                             hat.transform.localPosition = new Vector3(0, 1.205f, 0);
                                             hat.transform.localRotation = src.rotation;
                                             Vfx.Spark(at + V(0, 1.4f, 0), 14, Vfx.Gold, 1.6f);
                                         });
            }
            yield return ("S33", 2.4f, Hats);
            IEnumerator Lapse()
            {
                Tidy();
                clock = -.6f;
                K(0, V(-12, 11.5f, -29), V(0, -8, 2), 62);
                K(3, V(10, 11.5f, -29), V(0, -10, 2), 62);
                float y = 9;
                for (;;)
                {
                    float want = Mathf.Lerp(3.5f, -21.5f, clock / 2.6f);
                    if (clock > 0 && want < y - .1f) Drain(y = want);
                    yield return null;
                }
            }
            yield return ("S34", 3, Lapse);

            IEnumerator Title()
            {
                Tidy();
                clock = -2;
                hand = .05f;
                aperture = 5;
                focusAt = 5;
                K(0, V(-3, 3.4f, -26), V(-1, 4.6f, 0), 50);
                K(10, V(3, 3.9f, -24), V(1, 4.6f, 0), 50);
                yield return Every(.11f, () =>
                                         {
                                             var p = cam.transform.position + cam.transform.forward * Random.Range(4f, 9f);
                                             Vfx.Confetti(p + V(Random.Range(-6f, 6f), 5, 0), 12, Vector3.down, 2.5f, .09f, 5,
                                                          true);
                                         });
            }
            yield return ("S35", 9, Title);

            // ---- why are you smiling?
            IEnumerator Mugshot()
            {
                var s = Ending.I.mugStage;
                s.gameObject.SetActive(true);
                hand = .03f;
                K(0, s.TransformPoint(V(0, .98f, 3.7f)), s.TransformPoint(V(0, .8f, 0)), 33);
                K(6, s.TransformPoint(V(0, .98f, 3.3f)), s.TransformPoint(V(0, .84f, 0)), 33);
                while (clock < 5.9f) yield return null;
                s.gameObject.SetActive(false);
            }
            yield return ("S30", 6, Mugshot);

            // ---- the website: clips that loop
            IEnumerator Hero()
            {
                Owns(112);
                stage.StartCoroutine(Squadron(true));
                yield return null;
                while (keys.Count == 0) yield return null;
                clock = -2.5f;
                keys.Clear();
                hand = .03f;
                K(0, V(0, 1.15f, -36.4f), V(0, 3.15f, -46), 44);
                K(99, V(0, 1.15f, -36.4f), V(0, 3.15f, -46), 44);
            }
            yield return ("W0", 11, Hero);
            /// One of the vault's floors, with a tool at work on it.
            IEnumerator Dig(int floor, int slot, float minutes, float z, float down)
            {
                if (floor > 0) Drain(VaultLayout.LevelY(floor) + 2.6f);
                Owns(minutes);
                Eyes(On(0, z), (-2, 6, down), (1.5f, -13, down + 4), (4, 14, down + 2), (6.5f, -2, down));
                Tidy();
                if (floor > 0) Lamp(On(0, z + 5, 7), new Color(1, .86f, .66f), floor == 1 ? 5 : 26, 24);
                clock = -1.6f;
                yield return null;
                In.bSlot = slot;
                yield return W(.6f);
                In.bFire = true;
            }
            yield return ("W1", 3.4f, () => Dig(0, 0, 70, -24, 28));
            yield return ("W2", 6.5f, () => Dig(1, 2, 60, -17, 24));
            yield return ("W3", 6.5f, () => Dig(2, 3, 112, -13, 18));
            IEnumerator Raid()
            {
                Drain(VaultLayout.LevelY(3) + 2.6f);
                yield return Squadron(false, true);
            }
            yield return ("W4", 6.5f, Raid);
            IEnumerator Door()
            {
                Drain(-40);
                Tidy();
                Lamp(V(-2.5f, -17, 3), new Color(1, .75f, .45f), 34, 10);
                Prop(Star("Player"), V(-.55f, -20, 3.4f), 8);
                Prop(Star("Nickel"), V(.6f, -20, 3.5f), -6);
                clock = -1;
                hand = .03f;
                K(0, V(0, -18.8f, -1.6f), V(0, -18.3f, 8), 48);
                K(99, V(0, -18.8f, -1.6f), V(0, -18.3f, 8), 48);
                yield break;
            }
            yield return ("W5", 6.5f, Door);
            /// The wall of each floor, straight on.
            IEnumerator Wall(int floor)
            {
                Drain(-40);
                Tidy();
                hand = 0;
                float half = VaultLayout.LevelHalf[floor], y = VaultLayout.LevelY(floor) + 2, x = half * .45f, z = -half * .8f;
                float fov = 2 * Mathf.Atan(2.05f / (half - z)) * Mathf.Rad2Deg;
                clock = -.5f;
                Lamp(V(x - 9, y + 9, half - 7), new Color(1, .93f, .84f), 110, 30);
                Lamp(V(x + 9, y + 9, half - 7), new Color(1, .93f, .84f), 110, 30);
                K(0, V(x, y, z), V(x, y, half), fov);
                K(9, V(x, y, z), V(x, y, half), fov);
                yield break;
            }
            for (int i = 0; i < 5; i++)
            {
                int f = i;
                yield return ("R" + f, .1f, () => Wall(f));
            }
        }
    }
}
