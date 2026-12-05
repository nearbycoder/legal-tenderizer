using Unity.Burst;
using Unity.Collections;
using Unity.Jobs;
using Unity.Mathematics;
using UnityEngine;
using UnityEngine.Rendering;

namespace LT
{
    /// Draws the top of the pile as hundreds of thousands of separately posed bundles.
    ///
    /// When the pile changes, a small shader pass works out where every bundle lies and writes that into two textures.
    /// Each frame the CPU only decides which 2 m patches are on screen and how much detail they get. There are no compute
    /// shaders, so this is the same code on a desktop, a phone and in a browser.
    [DefaultExecutionOrder(200)]
    public class PileRenderer : MonoBehaviour
    {
        const int N = VaultLayout.N, P = 8, Side = N / P, Patches = Side * Side, ListW = 64, ListH = 48;
        const float Edge = P * VaultLayout.Cell;

        public Mesh lod0, lod1;
        public Material bundleMat, underMat;
        public float quality = 1, shadowDist = 20;

        struct Band
        {
            public int bundles;
            public float grow;
            public Mesh mesh;
            public int start, count;
        }
        // Close up, then four steps of fewer and bigger bundles. The last band only casts shadows.
        readonly Band[] bands = new Band[6];
        float[] reach = { 8, 17, 29, 43 };
        readonly int[][] lists = new int [6][];
        readonly MaterialPropertyBlock[] props = new MaterialPropertyBlock[6];
        readonly RenderBuffer[] targets = new RenderBuffer[2];
        readonly Plane[] planes = new Plane[6];

        RenderTexture posePos, poseRot, shade;
        Texture2D list;
        NativeArray<float> listData;
        NativeArray<float3> extent;
        Material poser;
        Mesh quad, grid;
        Pile pile;
        int version = -1;
        float nextShade;
        bool shadeDue, allGold;
        int goldCount;

        static readonly Bounds World = new Bounds(new Vector3(0, -5, 0), new Vector3(70, 40, 70));
        static readonly int Height = Shader.PropertyToID("_Height"), PileHeight = Shader.PropertyToID("_PileHeight"),
                            PileAO = Shader.PropertyToID("_PileAO"), BandId = Shader.PropertyToID("_Band"),
                            PosePos = Shader.PropertyToID("_PosePos"), PoseRot = Shader.PropertyToID("_PoseRot"),
                            PatchesId = Shader.PropertyToID("_Patches"), AllGold = Shader.PropertyToID("_LT_AllGold");

        void Start()
        {
            poser = new Material(Resources.Load<Shader>("Shaders/PilePose"));
            posePos = Target(N * 3, N * 2, RenderTextureFormat.ARGBFloat, FilterMode.Point);
            poseRot = Target(N * 3, N * 2, RenderTextureFormat.ARGBHalf, FilterMode.Point);
            shade = Target(N, N, RenderTextureFormat.ARGBHalf, FilterMode.Bilinear);

            list = new Texture2D(ListW, ListH, TextureFormat.RFloat, false, true) { filterMode = FilterMode.Point };
            listData = new NativeArray<float>(ListW * ListH, Allocator.Persistent);
            extent = new NativeArray<float3>(Patches, Allocator.Persistent);

            if (Lite.On)
            {
                // A bundle ten steps away is a few dots on a phone, so it can be bigger and have fewer neighbours.
                Set(0, 5, 1.06f, lod0);
                Set(1, 5, 1.06f, lod1);
                Set(2, 4, 1.2f, lod1);
                Set(3, 3, 1.42f, lod1);
                Set(4, 1, 2.5f, lod1);
                Set(5, 3, 1.42f, lod1);
                reach = new[] { 1.2f, 8, 15, 26 };
                shadowDist = 8;
            }
            else
            {
                Set(0, 6, 1, lod0);
                Set(1, 6, 1, lod1);
                Set(2, 5, 1.06f, lod1);
                Set(3, 4, 1.2f, lod1);
                Set(4, 3, 1.42f, lod1);
                Set(5, 5, 1.05f, lod1);
            }
            for (int i = 0; i < bands.Length; i++)
            {
                lists[i] = new int[Patches];
                props[i] = new MaterialPropertyBlock();
                props[i].SetTexture(PosePos, posePos);
                props[i].SetTexture(PoseRot, poseRot);
                props[i].SetTexture(PatchesId, list);
            }

            quad = new Mesh { vertices = new[] { new Vector3(-1, -1), new Vector3(-1, 3), new Vector3(3, -1) },
                              triangles = new[] { 0, 1, 2 } };
            grid = Grid();
        }

        void Set(int i, int bundles, float grow, Mesh m) => bands[i] = new Band { bundles = bundles, grow = grow, mesh = m };

        static RenderTexture Target(int w, int h, RenderTextureFormat f, FilterMode filter)
        {
            var t = new RenderTexture(w, h, 0, f, RenderTextureReadWrite.Linear) { filterMode = filter,
                                                                                   wrapMode = TextureWrapMode.Clamp };
            t.Create();
            return t;
        }

        /// The sheet of "more money underneath" that fills the gaps between bundles.
        static Mesh Grid()
        {
            const int n = N + 1;
            var v = new Vector3[n * n];
            var t = new int[N * N * 6];
            int q = 0;
            for (int y = 0; y < n; y++)
                for (int x = 0; x < n; x++)
                    v[y * n + x] =
                        new Vector3(x * VaultLayout.Cell - VaultLayout.Half, 0, y * VaultLayout.Cell - VaultLayout.Half);
            for (int y = 0; y < N; y++)
                for (int x = 0; x < N; x++)
                {
                    int a = y * n + x;
                    t[q++] = a;
                    t[q++] = a + n;
                    t[q++] = a + 1;
                    t[q++] = a + 1;
                    t[q++] = a + n;
                    t[q++] = a + n + 1;
                }
            return new Mesh { indexFormat = IndexFormat.UInt32, vertices = v, triangles = t, bounds = World };
        }

        void OnDestroy()
        {
            if (listData.IsCreated)
            {
                listData.Dispose();
                extent.Dispose();
            }
            foreach (var t in new[] { posePos, poseRot, shade })
                if (t) t.Release();
            if (list) Destroy(list);
            if (poser) Destroy(poser);
        }

        /// For the benchmark.
        public string Report()
        {
            string s = "bundles";
            long v = 0;
            foreach (var b in bands)
            {
                s += $" {b.count * P * P * b.bundles / 1000}k";
                v += (long)b.count * P * P * b.bundles * b.mesh.GetIndexCount(0) / 3;
            }
            return $"{s}, {v / 1000}k triangles";
        }

        void LateUpdate()
        {
            pile = Pile.I;
            var cam = Player.I ? Player.I.cam : null;
            if (!pile || !cam || !listData.IsCreated) return;
            if (version != pile.Version || allGold != pile.allGold || goldCount != pile.goldCount || !posePos.IsCreated()) Pose();
            if (shadeDue && Time.unscaledTime >= nextShade) Shade();
            Cull(cam);
            Draw();
        }

        void Pose()
        {
            version = pile.Version;
            allGold = pile.allGold;
            goldCount = pile.goldCount;
            shadeDue = true;
            poser.SetTexture(Height, pile.HeightTex);
            poser.SetVectorArray("_Gold", pile.gold);
            poser.SetInt("_GoldCount", goldCount);
            poser.SetFloat("_AllGold", allGold ? 1 : 0);
            targets[0] = posePos.colorBuffer;
            targets[1] = poseRot.colorBuffer;
            var old = RenderTexture.active;
            Graphics.SetRenderTarget(targets, posePos.depthBuffer);
            poser.SetPass(0);
            Graphics.DrawMeshNow(quad, Matrix4x4.identity);
            RenderTexture.active = old;
            Shader.SetGlobalTexture(PileHeight, pile.HeightTex);
            Shader.SetGlobalFloat(AllGold, allGold ? 1 : 0);
            new Extents { tex = pile.tex, extent = extent }.Run();
        }

        /// Dune shading is soft, so on phones and in the browser it follows a little behind the digging.
        void Shade()
        {
            shadeDue = false;
            nextShade = Time.unscaledTime +
                        (Application.isMobilePlatform || Application.platform == RuntimePlatform.WebGLPlayer ? .12f : 0);
            var sun = RenderSettings.sun;
            if (!sun)
                foreach (var l in FindObjectsByType<Light>(FindObjectsSortMode.None))
                    if (l.type == LightType.Directional) RenderSettings.sun = sun = l;
            poser.SetVector("_SunDir", sun ? -sun.transform.forward : Vector3.up);
            var old = RenderTexture.active;
            Graphics.SetRenderTarget(shade);
            poser.SetPass(1);
            Graphics.DrawMeshNow(quad, Matrix4x4.identity);
            RenderTexture.active = old;
            Shader.SetGlobalTexture(PileAO, shade);
        }

        void Cull(Camera cam)
        {
            GeometryUtility.CalculateFrustumPlanes(cam, planes);
            var eye = cam.transform.position;
            float detail = quality * Settings.Quality;
            for (int b = 0; b < bands.Length; b++) bands[b].count = 0;
            for (int i = 0; i < Patches; i++)
            {
                var e = extent[i];
                if (e.z <= 0) continue;
                var c = new Vector3((i % Side + .5f) * Edge - VaultLayout.Half, (e.x + e.y) * .5f,
                                    (i / Side + .5f) * Edge - VaultLayout.Half);
                var h = new Vector3(Edge * .5f + .2f, (e.y - e.x) * .5f + .25f, Edge * .5f + .2f);
                var box = new Bounds(c, h * 2);
                float d = Mathf.Sqrt(box.SqrDistance(eye));
                if (d < shadowDist) Put(5, i);
                if (!GeometryUtility.TestPlanesAABB(planes, box)) continue;
                float far = d / detail;
                Put(d < reach[0] ? 0 : far < reach[1] ? 1 : far < reach[2] ? 2 : far < reach[3] ? 3 : 4, i);
            }
            int at = 0;
            for (int b = 0; b < bands.Length; b++)
            {
                bands[b].start = at;
                for (int k = 0; k < bands[b].count; k++) listData[at++] = lists[b][k];
            }
            list.SetPixelData(listData, 0);
            list.Apply(false);
        }

        void Put(int band, int patch) => lists[band][bands[band].count++] = patch;

        void Draw()
        {
            var rp = new RenderParams(bundleMat) { worldBounds = World, receiveShadows = true };
            for (int b = 0; b < bands.Length; b++)
            {
                var d = bands[b];
                if (d.count == 0) continue;
                props[b].SetVector(BandId, new Vector4(d.start, d.bundles, d.grow, 0));
                rp.matProps = props[b];
                rp.shadowCastingMode = b == 5 ? ShadowCastingMode.ShadowsOnly : ShadowCastingMode.Off;
                Graphics.RenderMeshPrimitives(rp, d.mesh, 0, d.count * P * P * d.bundles);
            }
            Graphics.RenderMesh(new RenderParams(underMat) { worldBounds = World, receiveShadows = true }, grid, 0,
                                Matrix4x4.identity);
        }

        /// Lowest and highest money in each patch, and whether it has any.
        [BurstCompile]
        struct Extents : IJob
        {
            [ReadOnly]
            public NativeArray<float4> tex;
            public NativeArray<float3> extent;
            public void Execute()
            {
                for (int p = 0; p < Patches; p++)
                {
                    int px = p % Side * P, py = p / Side * P;
                    float lo = 1e6f, hi = -1e6f, any = 0;
                    for (int y = py; y < py + P; y++)
                        for (int x = px; x < px + P; x++)
                        {
                            var c = tex[y * N + x];
                            if (c.z <= 0) continue;
                            any = 1;
                            lo = math.min(lo, c.x);
                            hi = math.max(hi, c.x);
                        }
                    extent[p] = new float3(lo, hi, any);
                }
            }
        }
    }
}
