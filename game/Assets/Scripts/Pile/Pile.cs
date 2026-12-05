using System;
using Unity.Burst;
using Unity.Collections;
using Unity.Jobs;
using Unity.Mathematics;
using UnityEngine;

namespace LT
{
    /// What came out of the pile in one scoop.
    public struct Haul
    {
        public long count;
        public double value; // sum of per-bundle base value
        public Vector3 from;
        public int denom;
        public bool gold;
    }

    /// The exact-count money heightfield. Every bundle in the vault is an integer in this grid.
    [DefaultExecutionOrder(-50)]
    public class Pile : MonoBehaviour
    {
        public static Pile I { get; private set; }
        const int N = VaultLayout.N;
        public NativeArray<int> count;
        public NativeArray<float> floorH, dent, surf;
        NativeArray<byte> gen;
        public NativeArray<float4> tex;
        public long Remaining { get; private set; }
        public float BundlesPerMeter { get; private set; } // bundles per metre of column height in one cell
        public Texture2D HeightTex { get; private set; }
        public Vector4[] gold = new Vector4[32];
        public int goldCount;
        public bool allGold;
        public static readonly double[] DenomValue = { 1, 3, 10, 34, 120 };
        bool dirty = true;
        int4 region;
        float simAcc;
        public int Version { get; private set; }

        void Awake()
        {
            I = this;
            int n = N * N;
            count = new NativeArray<int>(n, Allocator.Persistent);
            floorH = new NativeArray<float>(n, Allocator.Persistent);
            dent = new NativeArray<float>(n, Allocator.Persistent);
            surf = new NativeArray<float>(n, Allocator.Persistent);
            gen = new NativeArray<byte>(n, Allocator.Persistent);
            tex = new NativeArray<float4>(n, Allocator.Persistent);
            HeightTex =
                new Texture2D(N, N, TextureFormat.RGBAFloat, false,
                              true) { filterMode = FilterMode.Point, wrapMode = TextureWrapMode.Clamp, name = "PileHeight" };
            for (int y = 0; y < N; y++)
                for (int x = 0; x < N; x++)
                {
                    var p = VaultLayout.CellPos(x, y);
                    floorH[VaultLayout.Idx(x, y)] = VaultLayout.FloorAt(p.x, p.y);
                }
            Fill(VaultLayout.TotalBundles);
            ScatterGold(1337);
            Touch(new int4(0, 0, N - 1, N - 1));
        }
        void OnDestroy()
        {
            job.Complete();
            count.Dispose();
            floorH.Dispose();
            dent.Dispose();
            surf.Dispose();
            gen.Dispose();
            tex.Dispose();
            Destroy(HeightTex);
        }

        static float Dunes(float2 p)
        {
            float h = 0.55f + 0.95f * noise.snoise(p * 0.045f + 3.1f) + 0.45f * noise.snoise(p * 0.11f - 7.7f) +
                      0.16f * noise.snoise(p * 0.27f);
            h += math.smoothstep(-32f, 26f, p.y) * 2.3f; // the pile climbs toward the far wall
            float lip = math.saturate((p.y + 32f) / 6f);
            h = math.lerp(0.12f, h, lip); // meets the lobby floor flush
            return math.max(h, 0.06f);
        }

        /// Distributes exactly `total` bundles so the surface matches the dune profile.
        public void Fill(long total)
        {
            int n = N * N;
            double vol = 0;
            var depth = new NativeArray<float>(n, Allocator.Temp);
            for (int y = 0; y < N; y++)
                for (int x = 0; x < N; x++)
                {
                    int i = VaultLayout.Idx(x, y);
                    depth[i] = Dunes(VaultLayout.CellPos(x, y)) - floorH[i];
                    vol += depth[i];
                }
            BundlesPerMeter = (float)(VaultLayout.TotalBundles / vol);
            long left = total;
            for (int i = 0; i < n; i++)
            {
                int c = (int)math.min(left, (long)math.round(depth[i] * (double)BundlesPerMeter));
                count[i] = c;
                left -= c;
            }
            for (int i = 0; left > 0; i = (i + 7919) % n)
            {
                int add = (int)math.min(left, 64);
                count[i] += add;
                left -= add;
            }
            Remaining = total;
            depth.Dispose();
            Touch(new int4(0, 0, N - 1, N - 1));
        }
        public void ScatterGold(uint seed)
        {
            var r = new Unity.Mathematics.Random(seed);
            goldCount = 32;
            for (int i = 0; i < goldCount; i++)
            {
                int lvl = i < 9 ? -1 : (i - 9) % 5;
                float h = lvl < 0 ? 28 : VaultLayout.LevelHalf[lvl] - 2;
                var p = r.NextFloat2(-h, h);
                if (i < 3) p = new float2(r.NextFloat(-12, 12), -24 + i * 6);
                float y = lvl < 0 ? Dunes(p) - .2f : VaultLayout.LevelY(lvl) + r.NextFloat(.6f, 3.2f);
                gold[i] = new Vector4(p.x, y, p.y, r.NextFloat(1.5f, 3.1f));
            }
        }
        public bool IsGold(Vector3 p)
        {
            if (allGold) return true;
            for (int i = 0; i < goldCount; i++)
            {
                var g = gold[i];
                var d = new Vector3(p.x - g.x, (p.y - g.y) * 1.6f, p.z - g.z);
                if (d.sqrMagnitude < g.w * g.w) return true;
            }
            return false;
        }

        public static bool InBounds(float x, float z) => math.abs(x) < VaultLayout.Half && math.abs(z) < VaultLayout.Half;
        static int2 ToCell(float x, float z) => math.clamp(new int2((int)math.floor((x + VaultLayout.Half) / VaultLayout.Cell),
                                                                    (int)math.floor((z + VaultLayout.Half) / VaultLayout.Cell)),
                                                           0, N - 1);
        float CellH(int x, int y, float self)
        {
            x = math.clamp(x, 0, N - 1);
            y = math.clamp(y, 0, N - 1);
            int i = VaultLayout.Idx(x, y);
            float h = surf[i];
            return (count[i] == 0 && h > self + .5f) ? self : h;
        }
        /// Smooth walkable height of money or floor.
        public float HeightAt(float x, float z)
        {
            if (!InBounds(x, z)) return 0;
            float fx = (x + VaultLayout.Half) / VaultLayout.Cell - .5f, fz = (z + VaultLayout.Half) / VaultLayout.Cell - .5f;
            int ix = (int)math.floor(fx), iz = (int)math.floor(fz);
            fx -= ix;
            fz -= iz;
            var c = ToCell(x, z);
            float self = surf[VaultLayout.Idx(c.x, c.y)];
            return math.lerp(math.lerp(CellH(ix, iz, self), CellH(ix + 1, iz, self), fx),
                             math.lerp(CellH(ix, iz + 1, self), CellH(ix + 1, iz + 1, self), fx), fz);
        }
        public Vector3 NormalAt(float x, float z)
        {
            const float e = .35f;
            return new Vector3(HeightAt(x - e, z) - HeightAt(x + e, z), 2 * e, HeightAt(x, z - e) - HeightAt(x, z + e))
                .normalized;
        }
        public int CountAt(float x, float z)
        {
            if (!InBounds(x, z)) return 0;
            var c = ToCell(x, z);
            return count[VaultLayout.Idx(c.x, c.y)];
        }
        public float DepthAt(float x, float z)
        {
            var c = ToCell(x, z);
            return count[VaultLayout.Idx(c.x, c.y)] / BundlesPerMeter;
        }

        public bool Raycast(Ray r, float maxDist, out Vector3 hit)
        {
            float t = 0, step = .06f;
            Vector3 p = r.origin;
            for (; t < maxDist; t += step)
            {
                p = r.GetPoint(t);
                step = math.clamp(t * .03f, .05f, .4f);
                if (!InBounds(p.x, p.z)) continue;
                if (p.y <= HeightAt(p.x, p.z) + .03f)
                {
                    for (int k = 0; k < 6; k++)
                    {
                        step *= .5f;
                        t += p.y <= HeightAt(p.x, p.z) + .03f ? -step : step;
                        p = r.GetPoint(t);
                    }
                    hit = p;
                    return true;
                }
            }
            hit = p;
            return false;
        }

        /// Removes up to `amount` bundles around a point. Returns what was actually taken.
        public Haul Take(Vector3 at, float radius, long amount, bool visual = true)
        {
            job.Complete();
            var h = new Haul { from = at };
            if (amount <= 0) return h;
            var c = ToCell(at.x, at.z);
            int r = math.max(0, (int)math.ceil(radius / VaultLayout.Cell));
            double sumW = 0;
            long avail = 0;
            for (int pass = 0; pass < 2 && avail == 0; pass++)
            {
                if (pass == 1) r += 2;
                avail = 0;
                sumW = 0;
                for (int y = math.max(0, c.y - r); y <= math.min(N - 1, c.y + r); y++)
                    for (int x = math.max(0, c.x - r); x <= math.min(N - 1, c.x + r); x++)
                    {
                        float d = math.lengthsq(new float2(x - c.x, y - c.y)) / ((r + .7f) * (r + .7f));
                        if (d > 1) continue;
                        int i = VaultLayout.Idx(x, y);
                        if (count[i] == 0) continue;
                        avail += count[i];
                        sumW += Weight(i, d, at.y);
                    }
            }
            if (avail == 0) return h;
            long want = math.min(amount, avail), left = want;
            // near the end of a patch, sweep up the crumbs so the player never hunts single bundles
            if (avail <= amount * 1.15 || avail < 6)
            {
                want = math.min(avail, math.max(amount, (long)(amount * 1.15)));
                left = want;
            }
            for (int pass = 0; pass < 3 && left > 0; pass++)
            {
                long start = left;
                for (int y = math.max(0, c.y - r); y <= math.min(N - 1, c.y + r) && left > 0; y++)
                    for (int x = math.max(0, c.x - r); x <= math.min(N - 1, c.x + r) && left > 0; x++)
                    {
                        float d = math.lengthsq(new float2(x - c.x, y - c.y)) / ((r + .7f) * (r + .7f));
                        if (d > 1) continue;
                        int i = VaultLayout.Idx(x, y);
                        int have = count[i];
                        if (have == 0) continue;
                        long t = pass == 2 ? have : (long)math.ceil(start * (Weight(i, d, at.y) / math.max(1e-6, sumW)));
                        t = math.min(math.min(t, have), left);
                        if (t <= 0) continue;
                        count[i] = have - (int)t;
                        left -= t;
                        var cp = VaultLayout.CellPos(x, y);
                        float sy = floorH[i] + have / BundlesPerMeter;
                        int dn = VaultLayout.Denom(sy - .05f);
                        bool g = IsGold(new Vector3(cp.x, sy, cp.y));
                        h.value += t * DenomValue[dn] * (g ? 2 : 1);
                        if (d < .2f)
                        {
                            h.denom = dn;
                            h.gold = g;
                        }
                    }
            }
            h.count = want - left;
            Remaining -= h.count;
            if (visual)
            {
                int dr = math.max(1, math.min(r, 3));
                for (int y = math.max(0, c.y - dr); y <= math.min(N - 1, c.y + dr); y++)
                    for (int x = math.max(0, c.x - dr); x <= math.min(N - 1, c.x + dr); x++)
                    {
                        int i = VaultLayout.Idx(x, y);
                        float d = math.length(new float2(x - c.x, y - c.y)) / (dr + .5f);
                        if (d < 1)
                        {
                            dent[i] = math.min(.32f, dent[i] + .022f * (1 - d * d));
                        }
                    }
                gen[VaultLayout.Idx(c.x, c.y)]++;
            }
            Touch(new int4(c.x - r - 2, c.y - r - 2, c.x + r + 2, c.y + r + 2));
            return h;
        }
        double Weight(int i, float d, float y)
        {
            float s = surf[i];
            return (1.02 - d) * math.clamp(1 + (s - y) * .9f, .25f, 3f);
        }

        /// Adds bundles in a soft mound (tycoon deliveries, spilled bags).
        public void Add(Vector3 at, float radius, long amount)
        {
            job.Complete();
            var c = ToCell(at.x, at.z);
            int r = math.max(1, (int)(radius / VaultLayout.Cell));
            double sum = 0;
            for (int y = math.max(0, c.y - r); y <= math.min(N - 1, c.y + r); y++)
                for (int x = math.max(0, c.x - r); x <= math.min(N - 1, c.x + r); x++)
                {
                    float d = math.lengthsq(new float2(x - c.x, y - c.y)) / (r * r + .1f);
                    if (d < 1) sum += (1 - d);
                }
            long left = amount;
            for (int y = math.max(0, c.y - r); y <= math.min(N - 1, c.y + r); y++)
                for (int x = math.max(0, c.x - r); x <= math.min(N - 1, c.x + r); x++)
                {
                    float d = math.lengthsq(new float2(x - c.x, y - c.y)) / (r * r + .1f);
                    if (d >= 1) continue;
                    long t = math.min(left, (long)(amount * ((1 - d) / sum)));
                    count[VaultLayout.Idx(x, y)] += (int)t;
                    left -= t;
                }
            count[VaultLayout.Idx(c.x, c.y)] += (int)left;
            Remaining += amount;
            Touch(new int4(c.x - r - 2, c.y - r - 2, c.x + r + 2, c.y + r + 2));
        }
        /// Nearest remaining money to a point (for drones and the last-bundle finder).
        public bool FindMoney(Vector3 near, out Vector3 at, int stride = 5, uint seed = 0)
        {
            float best = float.MaxValue;
            at = near;
            var r = new Unity.Mathematics.Random(seed * 7919 + 17);
            int ox = r.NextInt(stride), oy = r.NextInt(stride);
            for (int pass = 0; pass < 2; pass++)
            {
                for (int y = pass == 0 ? oy : 0; y < N; y += pass == 0 ? stride : 1)
                    for (int x = pass == 0 ? ox : 0; x < N; x += pass == 0 ? stride : 1)
                    {
                        int i = VaultLayout.Idx(x, y);
                        if (count[i] == 0) continue;
                        var p = VaultLayout.CellPos(x, y);
                        float d = math.lengthsq(p - new float2(near.x, near.z));
                        if (d < best)
                        {
                            best = d;
                            at = new Vector3(p.x, surf[i], p.y);
                        }
                    }
                if (best < float.MaxValue) return true;
            }
            return false;
        }
        public long LevelRemaining(int lvl)
        {
            long s = 0;
            for (int y = 0; y < N; y++)
                for (int x = 0; x < N; x++)
                {
                    var p = VaultLayout.CellPos(x, y);
                    if (VaultLayout.LevelAt(p.x, p.y) == lvl) s += count[VaultLayout.Idx(x, y)];
                }
            return s;
        }

        public void MarkAll() => Touch(new int4(0, 0, N - 1, N - 1));
        void Touch(int4 r)
        {
            r = math.clamp(r, 0, N - 1);
            if (!dirty)
            {
                region = r;
                dirty = true;
            }
            else
                region = new int4(math.min(region.xy, r.xy), math.max(region.zw, r.zw));
        }

        JobHandle job;
        NativeReference<int> moved;
        float idle;
        void LateUpdate()
        {
            simAcc += Time.deltaTime;
            if (!dirty || simAcc < 1f / 45f) return;
            float dt = math.min(simAcc, .1f);
            simAcc = 0;
            if (!moved.IsCreated) moved = new NativeReference<int>(Allocator.Persistent);
            var rg = region;
            rg = new int4(math.max(rg.xy - 2, 1), math.min(rg.zw + 2, N - 2));
            moved.Value = 0;
            new Relax { count = count,         floorH = floorH, dent = dent,   surf = surf, gen = gen, tex = tex,
                        bpm = BundlesPerMeter, r = rg,          moved = moved, dt = dt,     iters = 3 }
                .Run();
            HeightTex.SetPixelData(tex, 0);
            HeightTex.Apply(false);
            Version++;
            region = rg;
            if (moved.Value == 0)
            {
                dirty = false;
            }
        }

        [BurstCompile]
        struct Relax : IJob
        {
            public NativeArray<int> count;
            [ReadOnly]
            public NativeArray<float> floorH;
            public NativeArray<float> dent, surf;
            [ReadOnly]
            public NativeArray<byte> gen;
            public NativeArray<float4> tex;
            public float bpm, dt;
            public int4 r;
            public NativeReference<int> moved;
            public int iters;
            public void Execute()
            {
                const float repose = VaultLayout.Cell * 1.12f;
                int mv = 0;
                var rnd = new Unity.Mathematics.Random(0x9E37u + (uint)r.x * 31u + (uint)r.y);
                for (int it = 0; it < iters; it++)
                {
                    bool rev = (it & 1) == 1;
                    for (int yy = r.y; yy <= r.w; yy++)
                        for (int xx = r.x; xx <= r.z; xx++)
                        {
                            int x = rev ? r.z - (xx - r.x) : xx, y = rev ? r.w - (yy - r.y) : yy;
                            int i = y * VaultLayout.N + x;
                            int c = count[i];
                            if (c <= 0) continue;
                            float h = floorH[i] + c / bpm;
                            for (int k = 0; k < 4; k++)
                            {
                                int j = k == 0 ? i + 1 : k == 1 ? i - 1 : k == 2 ? i + VaultLayout.N : i - VaultLayout.N;
                                float hj = floorH[j] + count[j] / bpm, ex = h - hj - repose;
                                if (ex <= .004f) continue;
                                int t = math.min((int)(ex * .24f * bpm), count[i]);
                                if (t <= 0) continue;
                                count[i] -= t;
                                count[j] += t;
                                h -= t / bpm;
                                mv++;
                            }
                        }
                }
                for (int y = r.y - 1; y <= r.w + 1; y++)
                    for (int x = r.x - 1; x <= r.z + 1; x++)
                    {
                        int i = y * VaultLayout.N + x;
                        float d = dent[i];
                        if (d > .0005f)
                        {
                            d = math.max(0, d - dt * (.006f + d * .03f));
                            dent[i] = d;
                            mv++;
                        }
                        float depth = count[i] / bpm;
                        float s = floorH[i] + math.max(math.min(depth, .03f), depth - d);
                        surf[i] = count[i] > 0 ? s : floorH[i];
                        tex[i] = new float4(surf[i], floorH[i], count[i], gen[i]);
                    }
                moved.Value = mv;
            }
        }
        void OnDisable()
        {
            if (moved.IsCreated) moved.Dispose();
        }

        // ---- save ----
        public byte[] Serialize()
        {
            var b = new byte[N * N * 4];
            count.Reinterpret<byte>(4).CopyTo(b);
            return b;
        }
        public void Deserialize(byte[] b)
        {
            count.Reinterpret<byte>(4).CopyFrom(b);
            long s = 0;
            for (int i = 0; i < N * N; i++) s += count[i];
            Remaining = s;
            Touch(new int4(0, 0, N - 1, N - 1));
        }
        public long RecountForTest()
        {
            long s = 0;
            for (int i = 0; i < N * N; i++) s += count[i];
            return s;
        }
    }
}
