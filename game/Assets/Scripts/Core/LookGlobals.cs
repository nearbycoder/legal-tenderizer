using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace LT
{
    /// Pushes the shared art-direction lighting globals every LT shader reads.
    [ExecuteAlways]
    public class LookGlobals : MonoBehaviour
    {
        [ColorUsage(false, true)]
        public Color sky = new Color(.66f, .58f, .52f), equator = new Color(.56f, .46f, .52f),
                     ground = new Color(.34f, .28f, .27f);
        [ColorUsage(true, false)]
        public Color fog = new Color(.52f, .33f, .42f, .36f);
        public float fogStart = 18, fogDensity = .014f;
        public Texture2D grunge;
        void OnEnable() => Push();
        void Update() => Push();

        /// Browsers and phones skip lamp shadows. Without them the lamps pour through everything, so they are turned down to
        /// match.
        void Start()
        {
            if (!Application.isPlaying || !(GraphicsSettings.currentRenderPipeline is UniversalRenderPipelineAsset rp) ||
                rp.supportsAdditionalLightShadows)
                return;
            foreach (var l in FindObjectsByType<Light>(FindObjectsInactive.Include, FindObjectsSortMode.None))
                if (l.type != LightType.Directional) l.intensity *= l.shadows == LightShadows.None ? .8f : .5f;
            var post = FindFirstObjectByType<Volume>();
            if (post && post.profile.TryGet(out Bloom bloom))
            {
                bloom.intensity.value *= .55f;
                bloom.threshold.value = 1.25f;
                if (Lite.On)
                {
                    bloom.highQualityFiltering.value = false;
                    bloom.filter.Override(BloomFilterMode.Dual);
                    bloom.downscale.Override(BloomDownscaleMode.Quarter);
                    bloom.maxIterations.Override(4);
                }
            }
            if (Lite.On && Camera.main)
                Camera.main.GetUniversalAdditionalCameraData().antialiasing =
                    AntialiasingMode.None; // the chip smooths edges itself
        }
        public void Push()
        {
            if (grunge) Shader.SetGlobalTexture("_LT_Grunge", grunge);
            Shader.SetGlobalColor("_LT_Sky", sky);
            Shader.SetGlobalColor("_LT_Equator", equator);
            Shader.SetGlobalColor("_LT_Ground", ground);
            Shader.SetGlobalColor("_LT_FogColor", fog.linear);
            Shader.SetGlobalVector("_LT_Fog", new Vector4(fogStart, fogDensity, 0, 0));
        }
    }
}
