using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace LT
{
    /// Photographs the room for shiny things to reflect, and again whenever an eighth of the money has gone.
    /// Unity can do this by itself, but not in every browser and not without a window.
    [DefaultExecutionOrder(300)] // after the pile has been handed to the graphics card
    public class Reflections : MonoBehaviour
    {
        const int Size = 128;
        public ReflectionProbe[] probes;
        static readonly(Vector3 ahead, Vector3 up)[] Faces = { (Vector3.right, Vector3.up),   (Vector3.left, Vector3.up),
                                                               (Vector3.up, Vector3.back),    (Vector3.down, Vector3.forward),
                                                               (Vector3.forward, Vector3.up), (Vector3.back, Vector3.up) };

        Camera cam;
        RenderTexture shot, flip;
        int wait = 3, face, probe;
        float eighth = -1;
        bool busy;

        void Start()
        {
            cam = new GameObject("Reflection camera").AddComponent<Camera>();
            cam.transform.SetParent(transform);
            cam.enabled = false;
            cam.fieldOfView = 90;
            cam.aspect = 1;
            cam.nearClipPlane = .1f;
            cam.farClipPlane = 90;
            cam.allowHDR = true;
            cam.clearFlags = CameraClearFlags.SolidColor;
            cam.backgroundColor = new Color(.1f, .07f, .1f);
            var d = cam.GetUniversalAdditionalCameraData();
            d.renderPostProcessing = false;
            d.antialiasing = AntialiasingMode.None;
            d.requiresDepthTexture = false;
            d.requiresColorTexture = false;
            var f = new RenderTextureDescriptor(Size, Size, RenderTextureFormat.ARGBHalf, 24) { sRGB = false };
            shot = new RenderTexture(f);
            f.depthBufferBits = 0;
            flip = new RenderTexture(f);
            foreach (var p in probes)
                p.customBakedTexture = new RenderTexture(
                    Size, Size, 0, RenderTextureFormat.ARGBHalf) { dimension = TextureDimension.Cube, useMipMap = true,
                                                                   autoGenerateMips = false, filterMode = FilterMode.Trilinear };
            cam.targetTexture = shot;
        }

        void OnDestroy()
        {
            foreach (var p in probes)
                if (p && p.customBakedTexture is RenderTexture t) t.Release();
            if (shot)
            {
                shot.Release();
                flip.Release();
            }
        }

        void LateUpdate()
        {
            if (wait-- > 0) return;
            wait = 0;
            float now = Mathf.Ceil(8f * Pile.I.Remaining / VaultLayout.TotalBundles);
            if (!busy && now == eighth) return;
            bool first = eighth < 0;
            if (!busy)
            {
                busy = true;
                eighth = now;
                face = probe = 0;
            }
            // Everything at once behind the loading screen, then one face a frame so nobody notices.
            do Face();
            while (first && busy);
        }

        void Face()
        {
            var p = probes[probe];
            var cube = (RenderTexture)p.customBakedTexture;
            cam.transform.SetPositionAndRotation(p.transform.position,
                                                 Quaternion.LookRotation(Faces[face].ahead, Faces[face].up));
            cam.Render();
            Graphics.Blit(shot, flip, new Vector2(1, -1), new Vector2(0, 1));
            Graphics.CopyTexture(flip, 0, 0, cube, face, 0);
            if (++face < 6) return;
            face = 0;
            cube.GenerateMips();
            cube.IncrementUpdateCount();
            if (++probe == probes.Length) busy = false;
        }
    }
}
