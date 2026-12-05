using System.Collections.Generic;
using UnityEngine;

namespace LT
{
    /// Procedurally posed first-person arms and tools. Poses are authored in camera space.
    [DefaultExecutionOrder(60)]
    public class ViewModel : MonoBehaviour
    {
        public static ViewModel I;
        public GameObject armPrefab, bucketPrefab, shovelPrefab, vacuumPrefab;
        public Mesh bundleMesh;
        public Material bundleMat;
        class Arm
        {
            public Transform root, hand;
            readonly Transform[] f = new Transform[15];
            readonly Quaternion[] rest = new Quaternion[15];
            readonly Vector3[] ax = new Vector3[15];
            Quaternion handRest;
            public float curl, thumb, spread, tc, tt, ts;
            Vector3 wristRest;
            public bool left;
            static readonly string[] N = { "Thumb", "Index", "Middle", "Ring", "Pinky" };
            static readonly Matrix4x4 MX = Matrix4x4.Scale(new Vector3(-1, 1, 1));
            public Arm(GameObject prefab, Transform parent, bool left)
            {
                this.left = left;
                var g = Instantiate(prefab);
                root = g.transform;
                root.position = Vector3.zero;
                root.rotation = Quaternion.identity;
                foreach (var an in g.GetComponentsInChildren<Animator>()) Destroy(an);
                var smr = g.GetComponentInChildren<SkinnedMeshRenderer>();
                smr.updateWhenOffscreen = true;
                smr.skinnedMotionVectors = true;
                smr.motionVectorGenerationMode = MotionVectorGenerationMode.Object;
                smr.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                if (left)
                { // true mirrored mesh + skeleton, so lighting and winding stay correct
                    foreach (var t in root.GetComponentsInChildren<Transform>())
                        if (t != root)
                        {
                            var p = t.localPosition;
                            p.x = -p.x;
                            t.localPosition = p;
                            var q = t.localRotation;
                            t.localRotation = new Quaternion(q.x, -q.y, -q.z, q.w);
                        }
                    var m = Instantiate(smr.sharedMesh);
                    var v = m.vertices;
                    var n = m.normals;
                    for (int i = 0; i < v.Length; i++)
                    {
                        v[i].x = -v[i].x;
                        n[i].x = -n[i].x;
                    }
                    m.vertices = v;
                    m.normals = n;
                    for (int s = 0; s < m.subMeshCount; s++)
                    {
                        var t = m.GetTriangles(s);
                        for (int i = 0; i < t.Length; i += 3) (t[i], t[i + 1]) = (t[i + 1], t[i]);
                        m.SetTriangles(t, s);
                    }
                    var bp = m.bindposes;
                    for (int i = 0; i < bp.Length; i++) bp[i] = MX * bp[i] * MX;
                    m.bindposes = bp;
                    smr.sharedMesh = m;
                }
                foreach (var t in root.GetComponentsInChildren<Transform>())
                {
                    if (t.name == "Hand") hand = t;
                    for (int k = 0; k < 5; k++)
                        if (t.name.StartsWith(N[k])) f[k * 3 + t.name[^1] - '1'] = t;
                }
                for (int i = 0; i < 15; i++)
                {
                    rest[i] = f[i].localRotation;
                    var w = i < 3 ? Quaternion.Euler(0, 0, left ? 50 : -50) * new Vector3(.75f, left ? -.65f : .65f, 0)
                                  : Vector3.right;
                    ax[i] = Quaternion.Inverse(f[i].rotation) * w.normalized;
                }
                handRest = hand.rotation;
                wristRest = hand.position;
                root.SetParent(parent, false);
                Make(root);
            }
            /// palm = centre of the hand, rot identity = fingers forward, palm down.
            public void Pose(Vector3 palm, Quaternion rot, Vector3 elbow, float scale)
            {
                var wrist = palm - rot * new Vector3(0, 0, .085f * scale);
                var d = (wrist - elbow).normalized;
                var rr = Quaternion.LookRotation(d, rot * Vector3.up + Vector3.up * .25f);
                root.localScale = Vector3.one * scale;
                root.localRotation = rr;
                root.localPosition = wrist - rr * (wristRest * scale);
                hand.rotation = root.parent.rotation * rot * handRest;
                curl = Mathf.Lerp(curl, tc, 1 - Mathf.Exp(-22 * Time.deltaTime));
                thumb = Mathf.Lerp(thumb, tt, 1 - Mathf.Exp(-22 * Time.deltaTime));
                spread = Mathf.Lerp(spread, ts, 1 - Mathf.Exp(-16 * Time.deltaTime));
                for (int i = 0; i < 15; i++)
                {
                    int k = i / 3, j = i % 3;
                    float a = k == 0 ? thumb * (j == 0 ? 30 : 38)
                                     : curl *
                                           (j == 0   ? 62
                                            : j == 1 ? 82
                                                     : 58) *
                                           (1 + (k - 2) * .05f);
                    var sp = k > 0 && j == 0 ? Quaternion.AngleAxis((k - 2.4f) * spread * 9 * (left ? -1 : 1), Vector3.forward)
                                             : Quaternion.identity;
                    f[i].localRotation = rest[i] * Quaternion.AngleAxis(a, ax[i]) * sp;
                }
            }
            public void Grip(float c, float t, float s = 0)
            {
                tc = c;
                tt = t;
                ts = s;
            }
        }
        Arm R, L;
        Transform bucket, shovel, vac, vacFan, vacLed, stack, fill;
        readonly List<Renderer> held = new List<Renderer>(), fillR = new List<Renderer>();
        MaterialPropertyBlock mpb;
        static readonly Dictionary<Material, Material> vm = new Dictionary<Material, Material>();
        public Transform HandAnchor, BagAnchor, Nozzle;
        public float draw;
        int shown = -1;
        float drawT = 1;
        Vector3 sway, swayV, recoil, recoilV;
        Vector3 rotKick;
        const float S = 1.22f;
        float grabT = 9, hugT = 9, tossT = 9, pointT = 9, whistleT = 9;
        Vector3 grabDir;
        float fanSpeed;

        /// Clones materials onto the viewmodel depth range.
        public static void Make(Transform t)
        {
            foreach (var r in t.GetComponentsInChildren<Renderer>(true))
            {
                var ms = r.sharedMaterials;
                for (int i = 0; i < ms.Length; i++)
                {
                    if (!ms[i]) continue;
                    if (!vm.TryGetValue(ms[i], out var m) || !m)
                    {
                        m = new Material(ms[i]);
                        m.SetFloat("_VM", 1);
                        m.SetFloat("_Room", 0);
                        vm[ms[i]] = m;
                    }
                    ms[i] = m;
                }
                r.sharedMaterials = ms;
                r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            }
        }
        void Awake() { I = this; }
        void Start()
        {
            vm.Clear();
            R = new Arm(armPrefab, transform, false);
            L = new Arm(armPrefab, transform, true);
            Transform T(GameObject p)
            {
                var t = Instantiate(p, transform).transform;
                Make(t);
                t.gameObject.SetActive(false);
                return t;
            }
            bucket = T(bucketPrefab);
            shovel = T(shovelPrefab);
            vac = T(vacuumPrefab);
            foreach (var t in vac.GetComponentsInChildren<Transform>(true))
            {
                if (t.name == "Vac_Fan") vacFan = t;
                if (t.name == "Vac_Led") vacLed = t;
            }
            if (vacFan)
            {
                var hub = A("FanHub", vac, vac.InverseTransformPoint(vacFan.GetComponent<Renderer>().bounds.center));
                vacFan.SetParent(hub, true);
                vacFan = hub;
            }
            Transform A(string n, Transform p, Vector3 o)
            {
                var t = new GameObject(n).transform;
                t.SetParent(p, false);
                t.localPosition = o;
                return t;
            }
            stack = A("Stack", transform, Vector3.zero);
            HandAnchor = A("HandAnchor", stack, Vector3.up * .05f);
            Nozzle = A("Nozzle", vac, new Vector3(0, -.12f, .55f));
            fill = A("Fill", bucket, new Vector3(0, -.2f, 0));
            BagAnchor = A("BagAnchor", transform, new Vector3(.30f, -.80f, .10f));
            mpb = new MaterialPropertyBlock();
            var bm = new Material(bundleMat);
            bm.EnableKeyword("_SOLO_ON");
            Renderer B(Transform p, Vector3 o, Quaternion q, float s)
            {
                var g = new GameObject("b");
                g.transform.SetParent(p, false);
                g.transform.localPosition = o;
                g.transform.localRotation = q;
                g.transform.localScale = Vector3.one * s;
                g.AddComponent<MeshFilter>().sharedMesh = bundleMesh;
                var r = g.AddComponent<MeshRenderer>();
                r.sharedMaterial = bm;
                r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                r.enabled = false;
                return r;
            }
            for (int i = 0; i < 18; i++)
            {
                int layer = i / 2;
                bool x = layer % 2 == 1;
                float o = (i % 2 - .5f) * .085f;
                held.Add(B(stack, new Vector3(x ? 0 : o, layer * .030f, x ? o : 0),
                           Quaternion.Euler(0, (x ? 90 : 0) + 90 + Random.Range(-6f, 6f), 0), .58f));
            }
            for (int i = 0; i < 9; i++)
            {
                float a = i * 2.4f, r = .045f * Mathf.Sqrt(i);
                fillR.Add(B(fill, new Vector3(Mathf.Cos(a) * r, i * .012f, Mathf.Sin(a) * r),
                            Quaternion.Euler(Random.Range(-28, 28), a * 57, Random.Range(-22, 22)), .5f));
            }
        }
        static float Smooth(float t)
        {
            t = Mathf.Clamp01(t);
            return t * t * (3 - 2 * t);
        }
        static float Bump(float t) => Mathf.Sin(Mathf.Clamp01(t) * Mathf.PI);
        static Vector3 V(float x, float y, float z) => new Vector3(x, y, z);
        static Quaternion E(float x, float y, float z) => Quaternion.Euler(x, y, z);

        public void Grab(Vector3 at)
        {
            grabT = 0;
            grabDir = transform.InverseTransformPoint(at);
        }
        public void Hug() => hugT = 0;
        public void Toss()
        {
            if (tossT > .16f) tossT = 0;
        }
        public void Point() => pointT = 0;
        public void Whistle() => whistleT = 0;
        public void Kick(Vector3 v) => recoilV += v;

        void LateUpdate()
        {
            var g = Game.I;
            var t = Tools.I;
            var pl = Player.I;
            if (!g || !t || !pl || Time.deltaTime <= 0) return;
            float dt = Mathf.Min(Time.deltaTime, .05f);
            Sway(pl, dt);
            int slot = t.slot;
            if (shown != slot)
            {
                drawT = Mathf.MoveTowards(drawT, 0, dt * 9);
                if (drawT <= 0 || shown < 0)
                {
                    shown = slot;
                    drawT = 0;
                    bucket.gameObject.SetActive(slot == 1);
                    shovel.gameObject.SetActive(slot == 2);
                    vac.gameObject.SetActive(slot == 3);
                }
            }
            else
                drawT = Mathf.MoveTowards(drawT, 1, dt * 6);
            draw = Smooth(drawT);
            grabT += dt;
            hugT += dt;
            tossT += dt;
            pointT += dt;
            whistleT += dt;
            var off = sway + recoil + Vector3.down * ((1 - draw) * .45f);
            bool hasHand = g.hand.count > 0;
            stack.gameObject.SetActive(shown == 0 && hasHand);
            switch (shown)
            {
            case 0:
                Hands(g, t, off);
                break;
            case 1:
                Bucket(g, t, off);
                break;
            case 2:
                Shovel(g, t, off);
                break;
            case 3:
                Vac(g, t, off, dt);
                break;
            case 4:
                Rally(t, off);
                break;
            }
        }
        void Sway(Player pl, float dt)
        {
            var l = pl.LookDelta;
            var want = V(Mathf.Clamp(-l.x * .006f, -.05f, .05f), Mathf.Clamp(-l.y * .006f, -.05f, .05f), 0) +
                       V(Mathf.Cos(pl.Bob * .5f) * .012f, Mathf.Abs(Mathf.Sin(pl.Bob * .5f)) * -.014f, 0) * pl.Speed01 +
                       V(0, Mathf.Clamp(-pl.vel.y * .008f, -.05f, .06f) * (pl.grounded ? 0 : 1), 0);
            swayV += ((want - sway) * 120 - swayV * 16) * dt;
            sway += swayV * dt;
            recoilV += (-recoil * 190 - recoilV * 17) * dt;
            recoil += recoilV * dt;
            sway.y += Mathf.Sin(Time.time * 1.6f) * .00025f;
        }
        static readonly Vector3 ER = new Vector3(.46f, -.62f, -.02f), EL = new Vector3(-.46f, -.62f, -.02f);

        void Hands(Game g, Tools t, Vector3 off)
        {
            float cap = (float)System.Math.Max(1, g.HandCap), fr = g.hand.count / cap;
            int n = g.hand.count == 0
                        ? 0
                        : Mathf.Clamp(Mathf.CeilToInt(Mathf.Min(g.hand.count, Mathf.Lerp(4, 18, Mathf.Clamp01(fr)))), 1, 18);
            bool any = n > 0;
            for (int i = 0; i < held.Count; i++)
            {
                bool on = i < n;
                if (held[i].enabled != on) held[i].enabled = on;
                if (on)
                {
                    mpb.SetVector("_SoloStyle", new Vector4(g.hand.denom, g.hand.gold ? 1 : 0, 1, 0));
                    held[i].SetPropertyBlock(mpb);
                }
            }
            // left palm carries the stack, right hand does the stealing
            float toss = tossT < .3f ? Bump(tossT / .3f) : 0, hug = hugT < .75f ? Bump(hugT / .75f) : 0,
                  gr = grabT < .30f ? grabT / .30f : 1;
            float reach = grabT < .30f ? (gr < .42f ? Smooth(gr / .42f) : 1 - Smooth((gr - .42f) / .58f)) : 0;
            var tgt = grabDir.sqrMagnitude > .01f ? grabDir.normalized * Mathf.Min(1.0f, grabDir.magnitude) : Vector3.forward;
            var rp = Vector3.Lerp(V(.27f, -.25f, .50f), tgt * .92f + V(.05f, .04f, 0), reach * .85f);
            var rr = Quaternion.Slerp(E(8, -18, 12), E(38, -14, 0), reach);
            var lp = any ? V(-.22f, -.27f, .50f) : V(-.34f, -.44f, .40f);
            var lr = any ? E(-8, 20, 168) : E(6, 14, -10);
            if (any && grabT < .5f && gr > .42f)
                rp = Vector3.Lerp(rp, lp + V(.05f, .12f + n * .012f, 0), Bump((gr - .42f) / .58f) * .55f);
            rp += V(-.20f, -.02f, .34f) * hug;
            lp += V(.20f, -.02f, .34f) * hug;
            rr *= E(0, -30 * hug, 0);
            lr = Quaternion.Slerp(lr, E(10, 30, 60), hug);
            rp += V(-.06f, .10f, .22f) * toss;
            lp += V(.04f, .08f, .20f) * toss;
            lr *= E(-25 * toss, 0, 0);
            if (t.lookClick > 0)
            {
                float c = Mathf.Clamp01(t.lookClick * 4);
                rp = Vector3.Lerp(rp, V(.10f, -.12f, .62f), c);
                rr = Quaternion.Slerp(rr, E(-6, -10, 20), c);
            }
            if (hugT < .75f)
                R.Grip(.15f, 0, .6f);
            else if (reach > .05f)
                R.Grip(gr > .38f ? .75f : .05f, gr > .38f ? .6f : 0, gr > .38f ? 0 : .8f);
            else
                R.Grip(.28f, .1f, .2f);
            L.Grip(any ? .22f : .3f, any ? -.1f : .1f, any ? .4f : .1f);
            R.Pose(rp + off, rr, ER + off * .4f, S);
            L.Pose(lp + off, lr, EL + off * .4f, S);
            stack.localPosition = lp + off + V(.0f, .045f, .0f);
            stack.localRotation = E(0, 24, 0) * E(-25 * toss, 0, 0) * E(swayV.y * 12, 0, -swayV.x * 14);
            stack.localScale = Vector3.one * Mathf.Lerp(.95f, 1.15f, fr);
        }
        void Fill(Game g)
        {
            int n = Mathf.CeilToInt(fillR.Count * Mathf.Clamp01((float)(g.bag.count / g.BagCap)));
            if (g.bag.count > 0) n = Mathf.Max(n, 2);
            for (int i = 0; i < fillR.Count; i++)
            {
                bool on = i < n;
                fillR[i].enabled = on;
                if (on)
                {
                    mpb.SetVector("_SoloStyle", new Vector4(g.bag.denom, g.bag.gold ? 1 : 0, 1, 0));
                    fillR[i].SetPropertyBlock(mpb);
                }
            }
        }
        void Bucket(Game g, Tools t, Vector3 off)
        {
            Fill(g);
            float w = t.work, ph = Time.time * 11.5f;
            var p = V(.24f, -.13f, .52f);
            var q = E(4, -8, 4);
            p += V(Mathf.Sin(ph * .5f) * .05f, -.07f + Mathf.Sin(ph) * .035f, .20f + Mathf.Cos(ph) * .09f) * w;
            q = Quaternion.Slerp(q, E(-46 + Mathf.Sin(ph) * 12, -8, 8), w);
            float ch = t.charge;
            p += V(.06f * ch, .05f * ch, -.20f * ch);
            q *= E(42 * ch, 0, 0);
            if (t.throwT < .45f)
            {
                float u = Bump(t.throwT / .45f);
                p += V(-.12f, .26f, .42f) * u;
                q *= E(-95 * u, 0, 0);
            }
            if (tossT < .4f)
            {
                float u = Bump(tossT / .4f);
                p += V(-.12f, .10f, .22f) * u;
                q *= E(-80 * u, 0, 0);
            }
            bucket.localPosition = p + off;
            bucket.localRotation = q;
            bucket.localScale = Vector3.one * .80f;
            R.Grip(.92f, .8f);
            R.Pose(p + off + q * V(0, .028f, -.01f), E(14, -6, 0) * Quaternion.Slerp(Quaternion.identity, q, .35f),
                   ER + off * .4f, S);
            L.Grip(.3f, .1f);
            L.Pose(V(-.40f, -.55f, .36f) + off, E(0, 14, -10), EL, S);
        }
        void Shovel(Game g, Tools t, Vector3 off)
        {
            float u = t.swing;
            var p = V(.40f, -.30f, .40f);
            var q = E(7, -42, 14); // shaft crosses the view, blade near centre
            if (u > 0 && u < 1)
            {
                float dig = u < .38f   ? Smooth(u / .38f)
                            : u < .55f ? 1
                                       : 1 - Smooth((u - .55f) / .45f),
                      lift = u < .42f   ? 0
                             : u < .66f ? Smooth((u - .42f) / .24f)
                                        : 1 - Smooth((u - .66f) / .34f),
                      back = u < .16f ? Bump(u / .16f) : 0;
                p += V(-.06f, -.08f, .30f) * dig + V(.04f, .07f, -.16f) * back + V(.05f, .18f, -.14f) * lift;
                q = E(0, 14 * dig, 0) * q * E(15 * dig - 6 * back - 36 * lift, 0, 10 * lift);
            }
            if (t.pound > 0)
            {
                float c = Mathf.Clamp01(t.pound);
                p = Vector3.Lerp(p, V(.20f, .02f, .34f), c);
                q = Quaternion.Slerp(q, E(-58, -12, 0), c);
                if (t.slamming)
                {
                    p = V(.20f, -.30f, .48f);
                    q = E(52, -14, 0);
                }
            }
            if (tossT < .4f)
            {
                float k = Bump(tossT / .4f);
                p += V(-.05f, .10f, .20f) * k;
                q *= E(-20 * k, 0, 30 * k);
            }
            shovel.localPosition = p + off;
            shovel.localRotation = q;
            shovel.localScale = Vector3.one * .92f;
            R.Grip(.95f, .9f);
            R.Pose(p + off + q * V(0, .022f, -.012f), q * E(12, 0, 0), ER + off * .3f, S);
            L.Grip(.92f, .7f);
            var lq = q * Quaternion.LookRotation(V(.35f, .94f, .1f), V(-.94f, .35f, 0));
            L.Pose(p + off + q * V(-.026f, .0f, .50f), lq, V(-.22f, -.80f, .30f), S);
        }
        void Vac(Game g, Tools t, Vector3 off, float dt)
        {
            float w = t.work, o = t.over > 0 ? 1 : 0;
            var j = Random.insideUnitSphere * (.0035f * w + .007f * o * w);
            var p = V(.27f, -.155f, .50f) + V(-.05f, .02f, .05f) * w + j;
            var q = E(4 - 3 * w, -17, 3 + Mathf.Sin(Time.time * 31) * .8f * w);
            fanSpeed = Mathf.Lerp(fanSpeed, (160 + 2200 * w) * (1 + o), 1 - Mathf.Exp(-4 * dt));
            if (vacFan) vacFan.Rotate(0, 0, fanSpeed * dt, Space.Self);
            vac.localPosition = p + off;
            vac.localRotation = q;
            vac.localScale = Vector3.one * .86f;
            if (tossT < .4f)
            {
                float k = Bump(tossT / .4f);
                vac.localPosition += V(0, .03f, -.05f) * k;
            }
            R.Grip(.9f, .7f);
            R.Pose(p + off + q * V(.005f, .032f, -.005f), q * Quaternion.LookRotation(V(-.72f, -.08f, .69f), V(.1f, 1, 0)),
                   V(.58f, -.46f, -.05f), S);
            L.Grip(.45f, .2f);
            L.Pose(p + off + q * V(-.14f, -.14f, .26f), q * Quaternion.LookRotation(V(.45f, .30f, .84f), V(-.80f, .55f, .1f)),
                   V(-.42f, -.72f, .02f), S);
        }
        void Rally(Tools t, Vector3 off)
        {
            float w = whistleT < .9f ? Smooth(whistleT * 6) * (1 - Smooth((whistleT - .6f) / .3f)) : 0, a = t.aimRally ? 1 : 0;
            var rp = Vector3.Lerp(V(.28f, -.25f, .48f), V(.12f, -.11f, .60f), Mathf.Max(a, w));
            R.Grip(.85f, .6f);
            R.Pose(rp + off, E(-4, -10, 14), ER, S);
            L.Grip(w > 0 ? .5f : .35f, .2f);
            L.Pose(Vector3.Lerp(V(-.30f, -.30f, .46f), V(-.06f, -.16f, .20f), w) + off,
                   Quaternion.Slerp(E(0, 14, -14), E(-40, 60, -40), w), EL, S);
        }
    }
}
