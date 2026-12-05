using System.Collections.Generic;
using Unity.Collections;
using UnityEngine;
using UnityEngine.Rendering;

namespace LT
{
    /// Money in the air. Every grab, scoop, vortex and deposit is drawn from this one list.
    public class Fly : MonoBehaviour
    {
        struct Bundle
        {
            public Vector3 from, offset, curve, axis, to;
            public Transform target;
            public float t, time, spin, size0, size1, swirl;
            public uint style;
        }

        const int Cap = 3072, W = 64, H = Cap / W;
        const float Shrink = .62f; // a flying bundle is smaller than one in the pile, so the mesh is scaled once here

        public static Fly I;
        public static int Alive => I ? I.all.Count : 0;
        public Material mat;
        public Mesh mesh;

        readonly List<Bundle> all = new List<Bundle>(Cap);
        NativeArray<Vector4> pos, rot;
        Texture2D posTex, rotTex;
        MaterialPropertyBlock props;

        void Awake() => I = this;

        void Start()
        {
            var v = mesh.vertices;
            for (int i = 0; i < v.Length; i++) v[i] *= Shrink;
            mesh = Instantiate(mesh);
            mesh.vertices = v;
            mesh.RecalculateBounds();

            pos = new NativeArray<Vector4>(Cap, Allocator.Persistent);
            rot = new NativeArray<Vector4>(Cap, Allocator.Persistent);
            posTex = Tex();
            rotTex = Tex();
            props = new MaterialPropertyBlock();
            props.SetTexture("_PosePos", posTex);
            props.SetTexture("_PoseRot", rotTex);
            props.SetTexture("_Patches", Texture2D.blackTexture);
            props.SetVector("_Band", new Vector4(0, 0, 1, 0));
        }

        static Texture2D Tex() => new Texture2D(W, H, TextureFormat.RGBAFloat, false, true) { filterMode = FilterMode.Point };

        void OnDestroy()
        {
            if (pos.IsCreated)
            {
                pos.Dispose();
                rot.Dispose();
            }
        }

        /// Sends n bundles from a spot along a lobbed arc to a moving target, or to a fixed point if there is no target.
        public static void Send(Vector3 from, float spread, Transform to, Vector3 off, int n, int denom, bool gold, float dur,
                                float arc = .5f, float s0 = 1, float s1 = .55f, float swirl = 0)
        {
            if (!I) return;
            n = Mathf.Min(n, Cap - I.all.Count);
            uint kind = (uint)Mathf.Clamp(denom, 0, 4) | (gold ? 8u : 0u);
            for (int i = 0; i < n; i++)
            {
                var r = Random.insideUnitSphere * spread;
                r.y = Mathf.Abs(r.y) * .4f;
                var a = from + r;
                var b = to ? to.TransformPoint(off) : off;
                I.all.Add(new Bundle { from = a, to = b, target = to, offset = off,
                                       curve = Vector3.up * (arc * Random.Range(.6f, 1.3f)) + Random.insideUnitSphere * arc * .5f,
                                       axis = Random.onUnitSphere, spin = Random.Range(4f, 13f),
                                       time = dur * Random.Range(.8f, 1.25f), t = -Random.value * dur * .35f,
                                       size0 = s0 * Random.Range(.85f, 1.1f), size1 = s1, swirl = swirl * Random.Range(.6f, 1.4f),
                                       style = kind | ((uint)Random.Range(0, 0xfff) << 10) });
            }
        }

        void LateUpdate()
        {
            int n = 0;
            float dt = Time.deltaTime;
            for (int i = all.Count - 1; i >= 0; i--)
            {
                var b = all[i];
                b.t += dt;
                float u = b.t / b.time;
                if (u >= 1)
                {
                    all[i] = all[^1];
                    all.RemoveAt(all.Count - 1);
                    continue;
                }
                all[i] = b;
                if (u < 0) continue;

                var end = b.target ? b.target.TransformPoint(b.offset) : b.to;
                var p = Vector3.Lerp(b.from, end, b.swirl > 0 ? u * u : u * u * (3 - 2 * u)) + b.curve * (2 * u * (1 - u));
                if (b.swirl > 0)
                {
                    var ahead = (end - b.from).normalized;
                    var side = Vector3.Cross(ahead, Vector3.up).normalized;
                    var up = Vector3.Cross(side, ahead);
                    float turn = u * 11 + b.spin * 3;
                    p += (side * Mathf.Cos(turn) + up * Mathf.Sin(turn)) * (b.swirl * (1 - u) * Mathf.Min(1, u * 3));
                }
                var q = Quaternion.AngleAxis(b.t * b.spin * Mathf.Rad2Deg, b.axis);
                float size = Mathf.Lerp(b.size0, b.size1, u) / Shrink;
                uint seed = b.style | ((uint)(Mathf.Clamp01(size - .5f) * 63) << 4);
                pos[n] = new Vector4(p.x, p.y, p.z, seed);
                rot[n++] = new Vector4(q.x, q.y, q.z, q.w);
            }
            if (n == 0) return;
            posTex.SetPixelData(pos, 0);
            posTex.Apply(false);
            rotTex.SetPixelData(rot, 0);
            rotTex.Apply(false);
            var rp = new RenderParams(mat) { worldBounds = new Bounds(Vector3.zero, Vector3.one * 200), matProps = props,
                                             receiveShadows = true, shadowCastingMode = ShadowCastingMode.On };
            Graphics.RenderMeshPrimitives(rp, mesh, 0, n);
        }
    }
}
