using System.Collections.Generic;
using System.IO;
using UnityEngine;

namespace LT
{
    /// Remembers the shape of the pile through the run so the ending can play it back.
    public class Timelapse : MonoBehaviour
    {
        public static Timelapse I;
        const int H = VaultLayout.N / 2;
        public readonly List<ushort[]> snaps = new List<ushort[]>();
        public readonly List<long> left = new List<long>();
        double next;
        double gap = 20;
        void Awake() => I = this;
        void Update()
        {
            var g = Game.I;
            if (!g || !g.playing || g.cleared || g.S.played < next) return;
            next = g.S.played + gap;
            Snap();
            if (snaps.Count > 300)
            {
                for (int i = snaps.Count - 2; i > 0; i -= 2)
                {
                    snaps.RemoveAt(i);
                    left.RemoveAt(i);
                }
                gap *= 2;
            }
        }
        public void Snap()
        {
            var p = Pile.I;
            var s = new ushort[H * H];
            for (int y = 0; y < H; y++)
                for (int x = 0; x < H; x++)
                    s[y * H + x] = (ushort)Mathf.Min(65535, p.count[VaultLayout.Idx(x * 2, y * 2)] / p.BundlesPerMeter * 2000);
            snaps.Add(s);
            left.Add(p.Remaining);
        }
        public float when;
        float[] pace;
        /// Frame position for playback time t: mostly even progress through the money, a little real time, so the slow opening
        /// doesn't hog the reel.
        float At(float t)
        {
            int n = snaps.Count;
            if (pace == null || pace.Length != n)
            {
                pace = new float[n];
                double sum = 0;
                for (int i = 1; i < n; i++) sum += System.Math.Abs(left[i] - left[i - 1]);
                double a = 0;
                for (int i = 1; i < n; i++)
                {
                    a += System.Math.Abs(left[i] - left[i - 1]);
                    pace[i] = (float)(.78 * a / System.Math.Max(1, sum) + .22 * i / (n - 1));
                }
            }
            int k = 1;
            while (k < n - 1 && pace[k] < t) k++;
            return k - 1 + Mathf.InverseLerp(pace[k - 1], pace[k], t);
        }
        /// Writes frame t (0..1) back into the live pile.
        public long Show(float t)
        {
            if (snaps.Count < 2) return 0;
            float f = At(Mathf.Clamp01(t));
            when = f / (snaps.Count - 1);
            int i = Mathf.Min((int)f, snaps.Count - 2);
            f -= i;
            var a = snaps[i];
            var b = snaps[i + 1];
            var p = Pile.I;
            int N = VaultLayout.N;
            for (int y = 0; y < N; y++)
                for (int x = 0; x < N; x++)
                {
                    int k = Mathf.Min(y / 2, H - 1) * H + Mathf.Min(x / 2, H - 1);
                    p.count[VaultLayout.Idx(x, y)] = (int)(Mathf.Lerp(a[k], b[k], f) / 2000f * p.BundlesPerMeter);
                }
            p.MarkAll();
            return (long)Mathf.Lerp(left[i], left[i + 1], f);
        }
        string F => Path.Combine(Game.Dir, "lapse.bin");
        public void Save()
        {
            using var w = new BinaryWriter(File.Create(F));
            w.Write(gap);
            w.Write(next);
            w.Write(snaps.Count);
            for (int i = 0; i < snaps.Count; i++)
            {
                w.Write(left[i]);
                var b = new byte[H * H * 2];
                System.Buffer.BlockCopy(snaps[i], 0, b, 0, b.Length);
                w.Write(b);
            }
        }
        public void Load()
        {
            try
            {
                using var r = new BinaryReader(File.OpenRead(F));
                gap = r.ReadDouble();
                next = r.ReadDouble();
                int n = r.ReadInt32();
                snaps.Clear();
                left.Clear();
                for (int i = 0; i < n; i++)
                {
                    left.Add(r.ReadInt64());
                    var b = r.ReadBytes(H * H * 2);
                    var s = new ushort[H * H];
                    System.Buffer.BlockCopy(b, 0, s, 0, b.Length);
                    snaps.Add(s);
                }
            }
            catch
            {
                next = 0;
            }
        }
    }
}
