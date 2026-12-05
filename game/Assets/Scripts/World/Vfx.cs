using System.Collections.Generic;
using UnityEngine;

namespace LT
{
    /// Particle kit. Every system is built in code so there are no prefabs to keep in sync.
    public class Vfx : MonoBehaviour
    {
        public static Vfx I;
        Material add, soft, conf;
        ParticleSystem spark, dust, confetti, coin, ring, glow, scrap;
        static Texture2D dot, star, ringT;
        public static readonly Color Gold = new Color(1, .74f, .2f), Mint = new Color(.35f, 1, .6f),
                                     Coral = new Color(1, .4f, .32f);
        static readonly Color[] Party = { new Color(1, .30f, .25f),    new Color(1, .77f, .2f),     new Color(.25f, .85f, .75f),
                                          new Color(.55f, .38f, .95f), new Color(.98f, .95f, .85f), new Color(.35f, .85f, .35f) };
        public static Texture2D Tex(int n, System.Func<float, float, float> f)
        {
            var t = new Texture2D(n, n, TextureFormat.RGBA32, true, true) { wrapMode = TextureWrapMode.Clamp };
            var c = new Color32[n * n];
            for (int y = 0; y < n; y++)
                for (int x = 0; x < n; x++)
                {
                    float u = (x + .5f) / n * 2 - 1, v = (y + .5f) / n * 2 - 1;
                    c[y * n + x] = new Color32(255, 255, 255, (byte)(Mathf.Clamp01(f(u, v)) * 255));
                }
            t.SetPixels32(c);
            t.Apply(true);
            return t;
        }
        Material M(Texture2D t, float a, float boost, float sf)
        {
            var m = new Material(Shader.Find("LT/Particle"));
            m.SetTexture("_Tex", t);
            m.SetFloat("_Add", a);
            m.SetFloat("_Boost", boost);
            m.SetFloat("_Soft", Lite.On ? 0 : sf); // phones skip the depth picture this needs
            return m;
        }

        void Awake()
        {
            I = this;
            dot = Tex(64, (u, v) => Mathf.Pow(Mathf.Max(0, 1 - Mathf.Sqrt(u * u + v * v)), 1.7f));
            star = Tex(64, (u, v) =>
                           {
                               float d = Mathf.Sqrt(u * u + v * v);
                               return Mathf.Max(0, 1 - d) * .5f * Mathf.Max(0, 1 - d) +
                                      Mathf.Max(0, 1 - Mathf.Abs(u * v) * 130) * Mathf.Max(0, 1 - d);
                           });
            ringT = Tex(256, (u, v) =>
                             {
                                 float d = Mathf.Sqrt(u * u + v * v);
                                 return Mathf.Exp(-Mathf.Pow((d - .86f) * 22, 2)) +
                                        Mathf.Exp(-Mathf.Pow((d - .80f) * 7, 2)) * .25f * (d < 1 ? 1 : 0);
                             });
            add = M(star, 1, 3.2f, 0);
            soft = M(dot, .1f, 1, 1.5f);
            conf = M(Texture2D.whiteTexture, 0, 1.15f, 0);
            conf.SetFloat("_Near", 1.5f); // Paper in your face would hide the whole screen.
            spark = Make("Spark", add,
                         s =>
                         { s.gravityModifier = .35f; },
                         1, true);
            dust = Make("Dust", soft,
                        s =>
                        { s.gravityModifier = -.03f; },
                        2.2f, true);
            glow = Make("Glow", M(dot, 1, 2.2f, 0),
                        s =>
                        {},
                        0, true);
            coin = Make("Coin", M(dot, 0, 1.6f, 0),
                        s =>
                        { s.gravityModifier = 1.4f; },
                        1, false);
            ring = Make("Ring", M(ringT, 1, 1.6f, 0),
                        s =>
                        { s.startRotation3D = true; },
                        8, true);
            var rr = ring.GetComponent<ParticleSystemRenderer>();
            rr.renderMode = ParticleSystemRenderMode.HorizontalBillboard;
            var sz = ring.sizeOverLifetime;
            sz.enabled = true;
            sz.size = new ParticleSystem.MinMaxCurve(1, AnimationCurve.EaseInOut(0, .15f, 1, 1));
            confetti = Paper("Confetti", .55f, 2.2f);
            scrap = Paper("Scrap", .35f, 1.4f);
        }
        ParticleSystem Make(string n, Material m, System.Action<ParticleSystem.MainModule> cfg, float drag, bool fade)
        {
            var g = new GameObject(n);
            g.transform.SetParent(transform, false);
            var p = g.AddComponent<ParticleSystem>();
            p.Stop();
            var main = p.main;
            main.loop = false;
            main.playOnAwake = false;
            main.simulationSpace = ParticleSystemSimulationSpace.World;
            main.maxParticles = 3000;
            main.startSpeed = 0;
            cfg(main);
            var e = p.emission;
            e.enabled = false;
            var sh = p.shape;
            sh.enabled = false;
            var r = g.GetComponent<ParticleSystemRenderer>();
            r.sharedMaterial = m;
            r.maxParticleSize = 5;
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            if (drag > 0)
            {
                var l = p.limitVelocityOverLifetime;
                l.enabled = true;
                l.drag = drag;
                l.limit = 999;
                l.dampen = 0;
            }
            if (fade)
            {
                var c = p.colorOverLifetime;
                c.enabled = true;
                var gr = new Gradient();
                gr.SetKeys(new[] { new GradientColorKey(Color.white, 0), new GradientColorKey(Color.white, 1) },
                           new[] { new GradientAlphaKey(0, 0), new GradientAlphaKey(1, .08f), new GradientAlphaKey(.8f, .4f),
                                   new GradientAlphaKey(0, 1) });
                c.color = gr;
            }
            p.Play();
            return p;
        }
        ParticleSystem Paper(string n, float g, float drag)
        {
            var p = Make(n, conf,
                         s =>
                         {
                             s.gravityModifier = g;
                             s.startRotation3D = true;
                             s.maxParticles = 4000;
                         },
                         drag, false);
            var r = p.GetComponent<ParticleSystemRenderer>();
            r.renderMode = ParticleSystemRenderMode.Mesh;
            r.alignment = ParticleSystemRenderSpace.World;
            var m = new Mesh { vertices = new[] { new Vector3(-.5f, -.5f), new Vector3(.5f, -.5f), new Vector3(.5f, .5f),
                                                  new Vector3(-.5f, .5f) },
                               uv = new[] { Vector2.zero, Vector2.right, Vector2.one, Vector2.up },
                               triangles = new[] { 0, 1, 2, 0, 2, 3 } };
            m.RecalculateNormals();
            r.mesh = m;
            var rot = p.rotationOverLifetime;
            rot.enabled = true;
            rot.separateAxes = true;
            rot.x = new ParticleSystem.MinMaxCurve(-9, 9);
            rot.y = new ParticleSystem.MinMaxCurve(-6, 6);
            rot.z = new ParticleSystem.MinMaxCurve(-4, 4);
            var no = p.noise;
            no.enabled = true;
            no.strength = .5f;
            no.frequency = .7f;
            var sz = p.sizeOverLifetime;
            sz.enabled = true;
            sz.size = new ParticleSystem.MinMaxCurve(
                1, new AnimationCurve(new Keyframe(0, 1), new Keyframe(.85f, 1), new Keyframe(1, 0)));
            return p;
        }
        static Vector3 Rnd(float s) => Random.insideUnitSphere * s;
        public static void Spark(Vector3 p, int n, Color c, float speed = 2.2f, float size = .16f, float life = .7f)
        {
            if (!I) return;
            for (int i = 0; i < n; i++)
                I.spark.Emit(new ParticleSystem.EmitParams { position = p + Rnd(.1f),
                                                             velocity = Random.onUnitSphere * speed * Random.Range(.4f, 1.2f) +
                                                                        Vector3.up * speed * .4f,
                                                             startColor = c, startSize = size * Random.Range(.5f, 1.4f),
                                                             startLifetime = life * Random.Range(.6f, 1.3f),
                                                             rotation = Random.value * 360 },
                             1);
        }
        public static void Dust(Vector3 p, int n, Color c, float speed = 1.5f, float size = .7f, float life = 1.1f)
        {
            if (!I) return;
            for (int i = 0; i < n; i++)
            {
                var d = Rnd(1);
                d.y = Mathf.Abs(d.y) * .4f;
                I.dust.Emit(new ParticleSystem.EmitParams { position = p + d * .25f, velocity = d * speed, startColor = c,
                                                            startSize = size * Random.Range(.6f, 1.5f),
                                                            startLifetime = life * Random.Range(.7f, 1.3f),
                                                            rotation = Random.value * 360 },
                            1);
            }
        }
        public static void Glow(Vector3 p, Color c, float size, float life)
        {
            if (I)
                I.glow.Emit(
                    new ParticleSystem.EmitParams { position = p, startColor = c, startSize = size, startLifetime = life }, 1);
        }
        public static void Ring(Vector3 p, Color c, float size, float life = .7f)
        {
            if (I)
                I.ring.Emit(new ParticleSystem.EmitParams { position = p + Vector3.up * .12f, startColor = c, startSize = size,
                                                            startLifetime = life },
                            1);
        }
        public static void Confetti(Vector3 p, int n, Vector3 dir, float spread, float size = .07f, float life = 3.2f,
                                    bool money = false)
        {
            if (!I) return;
            var sys = money ? I.scrap : I.confetti;
            for (int i = 0; i < n; i++)
            {
                var c = money ? Color.Lerp(new Color(.35f, .75f, .25f), new Color(.72f, .95f, .5f), Random.value)
                              : Party[Random.Range(0, Party.Length)];
                sys.Emit(
                    new ParticleSystem.EmitParams {
                        position = p + Rnd(.12f), velocity = dir * Random.Range(.5f, 1.15f) + Rnd(spread), startColor = c,
                        startSize3D = new Vector3(size * Random.Range(.6f, 1.2f), size * Random.Range(1f, 2f), 1),
                        startLifetime = life *Random.Range(.6f, 1.2f),
                        rotation3D = new Vector3(Random.value, Random.value, Random.value) * 360
                    },
                    1);
            }
        }
        public static void Coins(Vector3 p, int n)
        {
            if (!I) return;
            for (int i = 0; i < n; i++)
                I.coin.Emit(new ParticleSystem.EmitParams { position = p, velocity = Vector3.up * Random.Range(2.5f, 5f) + Rnd(2),
                                                            startColor = Gold, startSize = Random.Range(.05f, .1f),
                                                            startLifetime = Random.Range(.6f, 1.1f) },
                            1);
        }
        public static GameObject Beam(Transform parent, Color c, float w, float h)
        {
            var g = GameObject.CreatePrimitive(PrimitiveType.Cylinder);
            Destroy(g.GetComponent<Collider>());
            g.name = "Beam";
            g.transform.SetParent(parent, false);
            g.transform.localScale = new Vector3(w, h * .5f, w);
            g.transform.localPosition = Vector3.up * h * .5f;
            var m = new Material(Shader.Find("LT/Beam"));
            m.SetColor("_Color", c);
            var r = g.GetComponent<Renderer>();
            r.sharedMaterial = m;
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            return g;
        }
        /// Expands any point burst into the standard "big win" celebration.
        public static void Jackpot(Vector3 p)
        {
            Confetti(p, 90, Vector3.up * 5, 3f, .09f, 4);
            Spark(p, 50, Gold, 4.5f, .28f, 1.1f);
            Ring(p, Gold, 7, .9f);
            Glow(p, Gold, 4, .5f);
            Coins(p, 24);
        }
    }
}
