using System.Collections.Generic;
using UnityEngine;

namespace LT
{
    /// Gus: the shredder with feelings.
    public class Shredder : MonoBehaviour
    {
        public static Shredder I;
        public static readonly int Em = Shader.PropertyToID("_Emission");
        public Transform model, mouth, chute;
        public float heat; // 0 idle, 1 red hot

        Puppet rig;
        readonly Blink blink = new Blink();
        readonly List<Renderer> meters = new List<Renderer>();
        Renderer bulbs, strips, beacons;
        MaterialPropertyBlock mpb;
        Light glow;
        Vector3 baseScale, basePos;
        Vector2 look;
        float bounce, bounceV, confetti, happy, love, jaw, jawV, hungry, sulk, idle;
        bool feeding;

        void Awake()
        {
            I = this;
            mpb = new MaterialPropertyBlock();
            rig = new Puppet(transform);
            bulbs = R("Bulbs");
            strips = R("Strips");
            beacons = R("Beacons");
            foreach (var t in model.GetComponentsInChildren<Transform>())
                if (t.name.StartsWith("Meter") && t.TryGetComponent(out Renderer r)) meters.Add(r);
            meters.Sort((a, b) => string.CompareOrdinal(a.name, b.name));
            baseScale = model.localScale;
            basePos = model.localPosition;
            glow = mouth.GetComponentInChildren<Light>();
        }
        Renderer R(string n) => rig[n] ? rig[n].GetComponent<Renderer>() : null;

        public bool Aimed(Ray r)
        {
            var local = new Ray(transform.InverseTransformPoint(r.origin), transform.InverseTransformDirection(r.direction));
            return new Bounds(new Vector3(0, 1.45f, .2f), new Vector3(4.6f, 3.3f, 2.2f)).IntersectRay(local, out float d) &&
                   d < 5.2f;
        }
        public bool Eating => feeding;
        public bool EatingGold { get; private set; }
        public bool Sulking => sulk > .8f;
        public void Feeding(bool f)
        {
            if (f && !feeding) Sfx.Play("gulp", .7f);
            feeding = f;
            if (f) idle = 0;
        }

        public void Chew(long n, bool gold, bool big = false)
        {
            heat = Mathf.Min(1, heat + (big ? .6f : .06f));
            bounceV += big ? 4.5f : .9f;
            jawV -= big ? 5 : 1.1f;
            happy = 1.4f;
            idle = 0;
            confetti += big ? 70 : 5 + Mathf.Log10(n + 1);
            EatingGold = gold;
            if (gold) Vfx.Spark(mouth.position, 6, Vfx.Gold, 3);
            Sfx.Play(big ? "chomp" : "shred", big ? 1 : .55f, .1f);
            if (big)
            {
                Vfx.Spark(mouth.position + transform.forward, 30, Vfx.Mint, 4, .25f);
                Player.I.Shake(.35f);
            }
        }
        public void Pat()
        {
            love = 2.4f;
            bounceV += 2.4f;
            idle = 0;
            Sfx.Play("purr");
            Talk.Pat();
            Vfx.Spark(transform.TransformPoint(new Vector3(0, 3.7f, .9f)), 16, new Color(1, .45f, .55f), 1.6f, .3f, 1.2f);
        }

        void Glow(Renderer r, Color c)
        {
            if (!r) return;
            r.GetPropertyBlock(mpb);
            mpb.SetColor(Em, c);
            r.SetPropertyBlock(mpb);
        }

        void Update()
        {
            float dt = Mathf.Min(Time.deltaTime, .05f), t = Time.time;
            if (dt <= 0) return;
            heat = Mathf.MoveTowards(heat, 0, dt * (feeding ? .05f : .28f));
            happy -= dt;
            love -= dt;
            idle += dt;

            // ---- rollers, rattle and squash
            float spin = (40 + 900 * heat + (feeding ? 260 : 0)) * dt;
            if (rig["RollerA"])
            {
                rig["RollerA"].Rotate(transform.right, spin, Space.World);
                rig["RollerB"].Rotate(transform.right, -spin, Space.World);
            }
            bounceV += (-bounce * 210 - bounceV * 13) * dt;
            bounce += bounceV * dt;
            float rattle = feeding ? Mathf.Sin(t * 52) * .006f * (1 + heat) : 0;
            float s = Mathf.Clamp(bounce * .10f + Mathf.Sin(t * 1.7f) * .006f + rattle, -.12f, .12f);
            model.localScale = new Vector3(baseScale.x * (1 + s), baseScale.y * (1 - s), baseScale.z * (1 + s * .5f));
            model.localPosition = basePos + new Vector3(rattle, 0, 0);

            // ---- mood: hungry when you carry a lot near him, sulky when ignored
            var g = Game.I;
            var pl = Player.I;
            float near = pl ? Vector3.Distance(pl.transform.position, transform.position) : 99;
            float load = g ? Mathf.Clamp01((float)((g.hand.count + g.bag.count) / System.Math.Max(1.0, g.HandCap))) : 0;
            hungry = Mathf.Lerp(hungry, !feeding && near < 12 ? load : 0, 1 - Mathf.Exp(-3 * dt));
            sulk = Mathf.Lerp(sulk, idle > 45 && near < 14 && !feeding && love < 0 ? 1 : 0, 1 - Mathf.Exp(-1.5f * dt));

            // ---- jaw: chewing, speaking, drooling after your money
            bool speaks = Voice.Talking && Voice.Who == "gus";
            float open = feeding  ? .075f + Mathf.Sin(t * 19) * .065f
                         : speaks ? Voice.Mouth() * .14f
                                  : hungry * (.085f + Mathf.Sin(t * 2.4f) * .03f) - sulk * .03f;
            jawV += ((open - jaw) * 420 - jawV * 26) * dt;
            jaw += jawV * dt;
            rig.Shift("Jaw", 0, -Mathf.Clamp(jaw, -.035f, .12f));

            // ---- eyes follow you, or the food
            if (pl)
            {
                var d = transform.InverseTransformPoint(pl.cam.transform.position) - new Vector3(0, 3.1f, .8f);
                d.Normalize();
                look = Vector2.Lerp(look, new Vector2(d.x, feeding ? -.75f : d.y), 1 - Mathf.Exp(-7 * dt));
            }
            float pupil = 1 + .20f * hungry + .12f * Mathf.Clamp01(happy) - .14f * sulk;
            foreach (var e in new[] { "EyeL", "EyeR" })
            {
                rig.Shift(e, look.x * .07f, look.y * .06f);
                rig.Scale(e, pupil);
            }
            float lid = Mathf.Max(blink.Tick(dt) * .36f, love > 0 ? .30f : happy > 0 ? .05f : sulk * .17f);
            rig.Shift("LidL", 0, -lid);
            rig.Shift("LidR", 0, -lid);
            float lift = love > 0    ? .09f
                         : happy > 0 ? .06f
                                     : hungry * .05f - sulk * .12f,
                  roll = hungry * -15 + sulk * 20 - (love > 0 ? 5 : 0);
            lift += Mathf.Sin(t * 1.3f) * .008f + (feeding ? Mathf.Sin(t * 19 + 1) * .012f : 0);
            rig.Shift("BrowL", 0, lift);
            rig.Shift("BrowR", 0, lift);
            rig.Turn("BrowL", 0, 0, -roll);
            rig.Turn("BrowR", 0, 0, roll);

            // ---- lights
            Glow(bulbs, new Color(1, .72f, .32f) * (1.4f + heat * 2.6f + Mathf.Sin(t * 9) * .4f * heat));
            Glow(strips, Color.Lerp(new Color(.1f, .9f, .45f), new Color(1, .55f, .12f), heat) * (1 + heat * 2));
            Glow(beacons, new Color(1, .12f, .06f) * (heat > .85f ? 3.5f * (Mathf.Sin(t * 14) * .5f + .5f) : .25f));
            for (int i = 0; i < meters.Count; i++)
            {
                float on = Mathf.Clamp01(heat * meters.Count - i + (feeding ? Mathf.Sin(t * 12 + i) * .4f : 0));
                Glow(meters[i],
                     Color.Lerp(new Color(.2f, 1, .45f), new Color(1, .2f, .08f), i / (float)meters.Count) * (.12f + on * 3));
            }
            if (glow) glow.intensity = 1.6f + heat * 14 + (feeding ? 3 + Mathf.Sin(t * 40) * 1.2f : 0);

            // ---- confetti
            confetti = Mathf.Min(confetti, 240);
            int n = Mathf.Min((int)(confetti * dt * 4 + .5f), 10);
            if (confetti > .5f && n > 0)
            {
                confetti -= n;
                Vfx.Confetti(chute.position, n, chute.forward * 3.4f, .9f, .06f, 3.5f, Random.value < .75f);
            }
        }
    }
}
