using System.IO;
using System.Text;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace LT
{
    /// Shows what each part of the picture costs, by drawing the same frame with that part switched off.
    public static class Bench
    {
        public static int W = 2560, H = 1440;
        public static void Run(string file, string title)
        {
            var cam = Camera.main;
            var data = cam.GetUniversalAdditionalCameraData();
            var rp = (UniversalRenderPipelineAsset)GraphicsSettings.currentRenderPipeline;
            var lights = Object.FindObjectsByType<Light>(FindObjectsSortMode.None);
            var props = Object.FindObjectsByType<MeshRenderer>(FindObjectsSortMode.None);
            var s = new StringBuilder($"--- {title}\n");
            float T() => Shot.Cost(W, H, 60);
            void Line(string n, float ms) => s.AppendLine($"{ms,7:0.00}  {n}");

            var aa = data.antialiasing;
            float full = rp.renderScale;
            Line($"everything, {W}x{H} at {full:0.##}, {aa}", T());
            data.renderPostProcessing = false;
            Line("no post effects", T());
            data.renderPostProcessing = true;
            data.antialiasing = AntialiasingMode.None;
            Line("no anti-aliasing", T());
            data.antialiasing = aa;
            var heap = Object.FindFirstObjectByType<PileRenderer>();
            void Money(string pass, bool on)
            {
                heap.bundleMat.SetShaderPassEnabled(pass, on);
                heap.underMat.SetShaderPassEnabled(pass, on);
            }
            Money("ShadowCaster", false);
            Line("no shadows from money", T());
            Money("UniversalForward", false);
            Money("DepthOnly", false);
            Line("no money", T());
            Money("ShadowCaster", true);
            Money("UniversalForward", true);
            Money("DepthOnly", true);
            foreach (var f in rp.rendererDataList[0].rendererFeatures)
            {
                if (!f.isActive) continue;
                f.SetActive(false);
                Line("no " + f.name, T());
                f.SetActive(true);
            }
            data.renderShadows = false;
            Line("no shadows", T());
            data.renderShadows = true;
            foreach (var l in lights)
                if (l.type != LightType.Directional) l.enabled = false;
            Line("no lamps", T());
            foreach (var l in lights) l.enabled = true;
            foreach (var r in props) r.forceRenderingOff = true;
            Line("no props or rooms", T());
            foreach (var r in props) r.forceRenderingOff = false;
            rp.renderScale = full * .5f;
            Line("half resolution", T());
            rp.renderScale = full;
            long tris = 0;
            int n = 0;
            foreach (var r in props)
                if (r.isVisible && r.TryGetComponent<MeshFilter>(out var m) && m.sharedMesh)
                {
                    n++;
                    for (int i = 0; i < m.sharedMesh.subMeshCount; i++) tris += m.sharedMesh.GetIndexCount(i) / 3;
                }
            s.AppendLine(heap.Report());
            s.AppendLine($"{n} of {props.Length} renderers visible, {tris / 1000}k triangles, {lights.Length} lights");
            File.AppendAllText(file, s.ToString());
        }
    }
}
