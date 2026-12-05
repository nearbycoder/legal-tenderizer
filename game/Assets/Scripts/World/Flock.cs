using System.Collections.Generic;
using UnityEngine;

namespace LT
{
    /// Magpie drones: dig, haul, drop, repeat.
    public class Flock : MonoBehaviour
    {
        public static Flock I;
        public GameObject dronePrefab;
        public Transform bay;
        Vector3 rally;
        float rallyT;
        class D
        {
            public Transform t, carry;
            public readonly List<Transform> rot = new List<Transform>();
            public Vector3 a, b, vel;
            public float u, d;
            public int st;
            public Load load;
            public float bob;
            public Usable use;
        }
        readonly List<D> ds = new List<D>();
        uint seed = 7;
        public Material bundleMat;
        public Mesh bundleMesh;
        MaterialPropertyBlock mpb;
        AudioHandle hum;
        void Awake()
        {
            I = this;
            mpb = new MaterialPropertyBlock();
        }
        public bool Rallying => rallyT > 0;
        public float RallyLeft => rallyT;
        public long Carried
        {
            get {
                long n = 0;
                foreach (var d in ds) n += d.load.count;
                return n;
            }
        }
        public int Count => ds.Count;
        public void Rally(Vector3 at)
        {
            rally = at;
            rallyT = Game.I.St.F(Stat.RallyTime);
            foreach (var d in ds)
                if (d.st <= 1)
                {
                    d.st = 3;
                    d.u = 1;
                }
            Game.Big("RALLY", "All wings, on me");
        }
        void Update()
        {
            var g = Game.I;
            if (!g || !g.playing || Time.deltaTime <= 0) return;
            int want = g.St.Has(Stat.UDrones) ? Mathf.RoundToInt(g.St.F(Stat.DroneCount)) : 0;
            if (ds.Count < want) Spawn();
            rallyT -= Time.deltaTime;
            float dt = Time.deltaTime,
                  sp = g.St.F(Stat.DroneSpeed) * (rallyT > 0 ? 3 : 1) * g.Mult("warp") * Mathf.Lerp(1, g.Mult("speed"), .5f);
            float near = 99;
            foreach (var d in ds)
            {
                d.u += dt * sp / d.d;
                d.bob += dt;
                Vector3 p;
                if (d.u >= 1)
                {
                    d.u = 0;
                    Step(g, d);
                }
                if (d.st == 0 || d.st == 2)
                {
                    float e = d.u * d.u * (3 - 2 * d.u);
                    p = Vector3.Lerp(d.a, d.b, e);
                    float top = Mathf.Max(3.4f, Mathf.Max(d.a.y, d.b.y) + 1.2f);
                    p.y = Mathf.Lerp(Mathf.Lerp(d.a.y, d.b.y, e), top, Mathf.Sin(d.u * Mathf.PI) * .92f);
                    if (p.z < -28 && p.y > 5.2f) p.y = Mathf.Lerp(p.y, 5.2f, Mathf.Clamp01((-28 - p.z) / 4));
                }
                else
                    p = d.b;
                p += new Vector3(Mathf.Sin(d.bob * 1.9f), Mathf.Sin(d.bob * 3.1f) * .6f, Mathf.Cos(d.bob * 1.5f)) * .07f;
                var old = d.t.position;
                d.t.position = Vector3.Lerp(old, p, 1 - Mathf.Exp(-10 * dt));
                var v = (d.t.position - old) / Mathf.Max(dt, .001f);
                d.vel = Vector3.Lerp(d.vel, v, 1 - Mathf.Exp(-5 * dt));
                var f = new Vector3(d.vel.x, 0, d.vel.z);
                if (f.sqrMagnitude > .3f)
                    d.t.rotation = Quaternion.Slerp(
                        d.t.rotation, Quaternion.LookRotation(f) * Quaternion.Euler(Mathf.Min(24, f.magnitude * 2.4f), 0, 0),
                        1 - Mathf.Exp(-4 * dt));
                foreach (var r in d.rot) r.Rotate(d.t.up, 2100 * dt, Space.World);
                near = Mathf.Min(near, Vector3.Distance(d.t.position, Player.I.cam.transform.position));
            }
            hum ??= Sfx.Loop("drone");
            hum.Set(ds.Count == 0 ? 0 : Mathf.Clamp01(1.2f - near / 11) * .4f, 1);
        }
        void Spawn()
        {
            var d = new D { t = Instantiate(dronePrefab, transform).transform, st = 3, u = 1, d = .1f, bob = Random.value * 9 };
            d.t.position = bay.position + bay.right * Random.Range(-2f, 2f) + Vector3.up * .6f + bay.forward;
            d.a = d.b = d.t.position;
            d.t.localScale *= .9f;
            foreach (var t in d.t.GetComponentsInChildren<Transform>())
                if (t.name.StartsWith("Rotor")) d.rot.Add(t);
            var c = new GameObject("Carry").transform;
            c.SetParent(d.t, false);
            c.localPosition = new Vector3(0, -.52f, 0);
            for (int i = 0; i < 6; i++)
            {
                var b = new GameObject("b");
                b.transform.SetParent(c, false);
                b.transform.localPosition = new Vector3((i % 2 - .5f) * .14f, i / 2 * .052f, (i % 3 - 1) * .03f);
                b.transform.localRotation = Quaternion.Euler(0, 90 + i * 13, 0);
                b.AddComponent<MeshFilter>().sharedMesh = bundleMesh;
                b.AddComponent<MeshRenderer>().sharedMaterial = Solo.Mat(bundleMat);
            }
            d.carry = c;
            c.gameObject.SetActive(false);
            d.use = new Usable { t = d.t, range = 3.4f, prompt = () => "Hitch a lift",
                                 use = () =>
                                 {
                                     Player.I.riding = d.t;
                                     Game.I.S.Inc("ride");
                                     Sfx.Play("jump");
                                     Game.Say("Hold tight! And please don't let go over Gus.", 4);
                                 } };
            World.I.usables.Add(d.use);
            ds.Add(d);
            Vfx.Spark(d.t.position, 14, Vfx.Gold);
            Sfx.Play("drone_up");
        }
        void Step(Game g, D d)
        {
            switch (d.st)
            {
            case 3: // idle or just dropped: pick somewhere to dig
                d.a = d.t.position;
                Vector3 near = rallyT > 0 ? rally + new Vector3(Random.Range(-2.5f, 2.5f), 0, Random.Range(-2.5f, 2.5f))
                                          : new Vector3(Random.Range(-30f, 30f), 0, Random.Range(-30f, 30f));
                if (Pile.I.Remaining == 0 || !Pile.I.FindMoney(near, out var at, Pile.I.Remaining > 5e7 ? 3 : 1, seed++))
                {
                    d.b = bay.position + bay.forward * (.8f + ds.IndexOf(d) % 2) + bay.right * (ds.IndexOf(d) % 4 * 1.4f - 2.1f) +
                          Vector3.up * .55f;
                    d.d = 5;
                    d.st = 2;
                    return;
                }
                d.b = at + Vector3.up * .95f;
                d.d = 8.4f;
                d.st = 0;
                break;
            case 0:
                d.st = 1;
                d.d = 2.4f;
                d.a = d.b;
                Vfx.Dust(d.b + Vector3.down * .6f, 5, new Color(.5f, .9f, .4f, .25f), 2, .7f);
                break;
            case 1:
                var h = Pile.I.Take(d.b + Vector3.down * .8f, 1f,
                                    (long)(g.St[Stat.DroneLoad] * g.Mult("frenzy", false) * g.Mult("bag")));
                d.load = default;
                d.load.Add(h);
                d.carry.gameObject.SetActive(h.count > 0);
                Fly.Send(d.b + Vector3.down * .8f, .5f, d.t, Vector3.down * .4f, 5, h.denom, h.gold, .35f, .2f);
                if (h.count > 0)
                {
                    mpb.SetVector("_SoloStyle", new Vector4(h.denom, h.gold ? 1 : 0, 0, 0));
                    foreach (var r in d.carry.GetComponentsInChildren<Renderer>()) r.SetPropertyBlock(mpb);
                }
                d.a = d.b;
                d.b = Shredder.I.mouth.position + Shredder.I.transform.forward * 1.5f +
                      new Vector3(Random.Range(-1f, 1f), 1.1f, Random.Range(0, .6f));
                d.d = 8.4f;
                d.st = h.count > 0 ? 2 : 3;
                break;
            case 2:
                d.st = 4;
                d.d = 1.4f;
                d.a = d.b;
                break;
            case 4:
                if (d.load.count > 0)
                {
                    var l = d.load;
                    d.load = default;
                    Fly.Send(d.t.position + Vector3.down * .4f, .15f, Shredder.I.mouth, Vector3.zero, 6, l.denom, l.gold, .4f,
                             .1f);
                    g.Shred(l, d.t.position, true);
                    Shredder.I.Chew(l.count, l.gold);
                    g.S.Inc("drone");
                }
                d.carry.gameObject.SetActive(false);
                d.st = 3;
                d.d = .1f;
                break;
            }
        }
    }
    public static class Solo
    { // shared keyword-on copy of the bundle material for regular renderers
        static Material m;
        public static Material Mat(Material src)
        {
            if (!m)
            {
                m = new Material(src);
                m.EnableKeyword("_SOLO_ON");
            }
            return m;
        }
        static MaterialPropertyBlock b;
        public static void Style(Renderer r, int denom, bool gold)
        {
            b ??= new MaterialPropertyBlock();
            b.SetVector("_SoloStyle", new Vector4(denom, gold ? 1 : 0, 0, 0));
            r.SetPropertyBlock(b);
        }
    }
}
