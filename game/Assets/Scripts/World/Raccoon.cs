using UnityEngine;

namespace LT
{
    /// Brings a raccoon to life: breathing, blinking, looking at you, and talking with its paws.
    public class Raccoon : MonoBehaviour
    {
        public string speaker = "nickel";
        public bool turns = true; // may shuffle round to face you. Off in cutscenes
        public float cheer;       // 1 when something good happens, then fades

        Puppet rig;
        readonly Blink blink = new Blink();
        Transform model;
        Vector3 size, home;
        Quaternion facing;
        float talk, mouth, seed, yaw, pitch, glance, glanceT, gesture, gestureT, turning;

        void Awake()
        {
            model = transform.GetChild(0);
            size = model.localScale;
            home = model.localPosition;
            seed = Random.value * 50;
            facing = transform.rotation;
            rig = new Puppet(transform, "Head", "Jaw", "EyeL", "EyeR", "LidL", "LidR", "BrowL", "BrowR");
        }

        public void Cheer() => cheer = 1;

        void Update()
        {
            float dt = Mathf.Min(Time.deltaTime, .05f), t = Time.time + seed;
            if (dt <= 0) return;
            var cam = Player.I ? Player.I.cam.transform : null;

            // ---- what is it saying, and how hard
            bool mine = Voice.Talking && Voice.Who == speaker;
            talk = Mathf.MoveTowards(talk, mine ? 1 : 0, dt * 4);
            mouth = Mathf.Lerp(mouth, mine ? Voice.Mouth() : 0, 1 - Mathf.Exp(-24 * dt));
            cheer = Mathf.MoveTowards(cheer, 0, dt * .8f);
            gestureT -= dt;
            if (gestureT < 0)
            {
                gestureT = Random.Range(.5f, 1.3f);
                gesture = Random.value;
            }

            // ---- look at the player, or glance away now and then
            float wantYaw = 0, wantPitch = 0;
            if (cam)
            {
                var d = transform.InverseTransformPoint(cam.position) - new Vector3(0, 1.05f, 0);
                float a = Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg, far = new Vector2(d.x, d.z).magnitude;
                if (far < 18)
                {
                    wantYaw = Mathf.Clamp(a, -62, 62);
                    wantPitch = Mathf.Clamp(-Mathf.Atan2(d.y, far) * Mathf.Rad2Deg, -24, 20);
                    if (turns) turning = Mathf.Abs(a) > 46 ? 1 : Mathf.Abs(a) < 6 ? 0 : turning;
                    if (turning > 0)
                        facing = Quaternion.LookRotation(Vector3.ProjectOnPlane(cam.position - transform.position, Vector3.up));
                }
            }
            if (turns) transform.rotation = Quaternion.Slerp(transform.rotation, facing, 1 - Mathf.Exp(-4 * dt));
            glanceT -= dt;
            if (glanceT < 0)
            {
                glanceT = Random.Range(2f, 6f);
                glance = Random.value < .4f && talk < .1f ? Random.Range(-26f, 26f) : 0;
            }
            yaw = Mathf.Lerp(yaw, wantYaw + glance, 1 - Mathf.Exp(-6 * dt));
            pitch = Mathf.Lerp(pitch, wantPitch, 1 - Mathf.Exp(-6 * dt));

            // ---- act
            float beat = Mathf.Sin(t * 5.1f) * talk, party = Mathf.Sin(Mathf.Clamp01(cheer) * Mathf.PI),
                  hop = Mathf.Abs(Mathf.Sin(cheer * 9.4f)) * cheer;
            rig.Turn("Head", pitch * .8f + beat * 3.2f - party * 14, yaw * .78f,
                     Mathf.Sin(t * .83f) * 2.2f + Mathf.Sin(t * 2.3f) * 3 * talk);
            float ex = (wantYaw + glance - yaw * .78f) * .42f, ey = (wantPitch - pitch * .8f) * .4f;
            ex = Mathf.Clamp(ex, -16, 16) + Mathf.Sin(Mathf.Floor(t * 1.6f) * 12.9f) * 1.2f; // tiny darting movements
            rig.Turn("EyeL", ey, ex);
            rig.Turn("EyeR", ey, ex);
            float lid = Mathf.Max(blink.Tick(dt) * 62, party * 30);
            rig.Turn("LidL", lid);
            rig.Turn("LidR", lid);
            float brow = (gesture - .3f) * .016f * talk + party * .022f;
            rig.Shift("BrowL", 0, brow + beat * .002f);
            rig.Shift("BrowR", 0, brow * .6f);
            rig.Turn("Jaw", mouth * 25 + party * 18);
            float wave = talk * (.35f + .65f * gesture);
            rig.Turn("ArmL", -wave * (26 + 12 * Mathf.Sin(t * 3.3f)) - party * 118 + Mathf.Sin(t * 1.1f) * 1.5f, 0, -wave * 12);
            rig.Turn("ArmR", -wave * 8 - party * 26 + Mathf.Sin(t * 1.1f + 1) * 1.5f, 0, party * 8);
            rig.Turn("Tail", Mathf.Sin(t * 1.9f) * 4, Mathf.Sin(t * 1.25f) * 13 + Mathf.Sin(t * 6) * 9 * cheer, 0);

            float breath = Mathf.Sin(t * 2.2f) * .009f;
            model.localScale =
                new Vector3(size.x * (1 - breath - hop * .04f), size.y * (1 + breath + hop * .06f), size.z * (1 - breath));
            model.localPosition = home + new Vector3(0, hop * .22f, 0);
        }
    }
}
