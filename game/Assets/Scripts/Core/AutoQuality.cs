using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace LT
{
    /// Keeps the game smooth on slower machines. When frames keep taking too long, the picture is drawn a little smaller
    /// and with fewer bundles, one step at a time. A step that does not help is undone: the screen itself may only run at 30.
    public class AutoQuality : MonoBehaviour
    {
        static readonly float[] Scale = { 1, .88f, .77f, .67f, .58f }, Detail = { 1, .85f, .72f, .6f, .5f };
        const float Slow = 1 / 47f;

        public static int Step { get; private set; }
        static float fullScale = -1;
        static UniversalRenderPipelineAsset Rp => GraphicsSettings.currentRenderPipeline as UniversalRenderPipelineAsset;

        PileRenderer pile;
        float time, wait = 5;
        int frames;

        void Start()
        {
            pile = FindFirstObjectByType<PileRenderer>();
            if (fullScale < 0 && Rp) fullScale = Rp.renderScale;
            Apply();
        }
        void Update()
        {
            float dt = Time.unscaledDeltaTime;
            if (In.Bot || Album.On || !Application.isFocused || dt > .25f)
            {
                time = frames = 0;
                return;
            }
            if ((wait -= dt) > 0) return;
            time += dt;
            frames++;
            if (time < 2) return;
            if (Judge(time / frames))
            {
                wait = 1;
                Apply();
            }
            time = frames = 0;
        }
        static float before;
        static bool settled;
        /// Takes the average frame time and says whether the quality changed.
        public static bool Judge(float frame)
        {
            if (settled) return false;
            if (before > 0 && frame > before * .95f)
            {
                Step--;
                before = 0;
                return settled = true;
            }
            before = 0;
            if (frame < Slow || Step >= Scale.Length - 1) return false;
            before = frame;
            Step++;
            return true;
        }
        public static void Forget()
        {
            Step = 0;
            before = 0;
            settled = false;
        }
        /// For tests: the share of the pixels still drawn.
        public static float Pixels => Scale[Step] * Scale[Step];
        void Apply()
        {
            if (Rp) Rp.renderScale = fullScale * Scale[Step];
            if (pile) pile.quality = Detail[Step];
        }
        void OnDestroy()
        {
            if (Rp && fullScale > 0) Rp.renderScale = fullScale;
        }
    }
}
