using UnityEngine;

namespace LT
{
    /// First-person controller that treats the money heightfield as solid, shifting ground.
    [DefaultExecutionOrder(-20)]
    public class Player : MonoBehaviour
    {
        public static Player I { get; private set; }
        public Transform head;
        public Camera cam;
        Light lamp;
        CharacterController cc;
        public Vector3 vel;
        public bool grounded;
        public float yaw, pitch, fuel = 1;
        public bool jetting, sprinting, crouching;
        public Transform riding;
        float coyote, buffer, eye = 1.62f, dip, dipV, bobT, tilt, fov, step, flyT, shake;
        Vector3 lastPos;
        public float Bob => bobT;
        public float Speed01 { get; private set; }
        public Vector3 LookDelta { get; private set; }
        public bool jetReleased;

        void Awake()
        {
            I = this;
            cc = GetComponent<CharacterController>();
            fov = Settings.Fov;
        }
        public void Teleport(Vector3 p)
        {
            riding = null;
            cc.enabled = false;
            transform.position = p;
            cc.enabled = true;
            vel = Vector3.zero;
            lastPos = p;
            Cut(cam);
        }
        /// On a screen that is taller than it is wide, look further up and down so there is still room to see to the sides.
        float Wide(float f) => cam.aspect >= 1.15f
                                   ? f
                                   : Mathf.Min(98, 2 * Mathf.Rad2Deg *
                                                       Mathf.Atan(Mathf.Tan(f * .5f * Mathf.Deg2Rad) * 1.15f / cam.aspect));
        /// No post effects, for photographing things to cut out.
        public static void Plain(Camera c)
        {
            var d = c.GetComponent<UnityEngine.Rendering.Universal.UniversalAdditionalCameraData>();
            d.renderPostProcessing = false;
            d.antialiasing = 0;
        }
        /// Forget the last frames, so a jump to a new view does not smear.
        public static void Cut(Camera c)
        {
            var d = c.GetComponent<UnityEngine.Rendering.Universal.UniversalAdditionalCameraData>();
            if (d) d.resetHistory = true;
        }
        public static float Ground(float x, float z) => Pile.InBounds(x, z)
                                                            ? Pile.I.HeightAt(x, z) - (Pile.I.CountAt(x, z) > 0 ? .06f : 0)
                                                            : 0;
        public void Shake(float a)
        {
            shake = Mathf.Max(shake, a);
            In.Rumble(a * .6f, a * .35f, .12f + a * .25f);
        }

        void Update()
        {
            var g = Game.I;
            if (!g || Time.deltaTime <= 0) return;
            float dt = Mathf.Min(Time.deltaTime, .05f);
            var st = g.St;
            var look = In.Look;
            LookDelta = look;
            yaw += look.x;
            pitch = Mathf.Clamp(pitch - look.y, -88, 88);
            transform.rotation = Quaternion.Euler(0, yaw, 0);
            if (riding)
            {
                if (In.JumpDown)
                {
                    riding = null;
                    vel = Vector3.up * 3;
                    lastPos = transform.position;
                }
                else
                {
                    cc.enabled = false;
                    transform.position =
                        Vector3.Lerp(transform.position, riding.position + Vector3.down * 2.35f, 1 - Mathf.Exp(-18 * dt));
                    cc.enabled = true;
                    vel = Vector3.zero;
                    CameraRig(dt, 0);
                    return;
                }
            }
            var m = In.Move;
            crouching = In.Crouch;
            sprinting = In.Sprint && m.y > .1f && !crouching;
            float spd =
                st.F(Stat.Move) * (sprinting ? st.F(Stat.Sprint) : 1) * (crouching ? .55f : 1) * Mathf.Lerp(1, g.SpeedMult, .6f);
            if (jetting) spd *= 1.15f * st.F(Stat.JetPower);
            var want = transform.TransformDirection(new Vector3(m.x, 0, m.y)) * spd;
            var hv = new Vector3(vel.x, 0, vel.z);
            hv = Vector3.Lerp(hv, want, 1 - Mathf.Exp(-(grounded ? 13 : 4.5f) * dt));
            // jump with coyote time and buffering
            coyote = grounded ? .12f : coyote - dt;
            buffer = In.JumpDown ? .13f : buffer - dt;
            float grav = 17;
            if (buffer > 0 && coyote > 0)
            {
                vel.y = Mathf.Sqrt(2 * grav * st.F(Stat.Jump));
                grounded = false;
                coyote = buffer = 0;
                jetReleased = false;
                g.S.Inc("jump");
                Sfx.Play("jump");
            }
            if (!In.Jump) jetReleased = true;
            // jetpack
            jetting = st.Has(Stat.UJet) && !grounded && In.Jump && fuel > 0 && (jetReleased || vel.y < .5f);
            if (jetting)
            {
                fuel -= dt / st.F(Stat.JetFuel);
                vel.y = Mathf.MoveTowards(vel.y, 5.6f * st.F(Stat.JetPower), dt * 34);
                flyT += dt;
                if (flyT > 1)
                {
                    g.S.Inc("fly", flyT);
                    flyT = 0;
                }
            }
            else
            {
                vel.y -= grav * dt;
                if (grounded)
                    fuel = Mathf.MoveTowards(fuel, 1, dt * .65f * st.F(Stat.JetRefuel));
                else
                    fuel = Mathf.MoveTowards(fuel, 1, dt * .06f);
            }
            vel.y = Mathf.Max(vel.y, -30);
            // the pile is a wall if it rises too steeply
            var pos = transform.position;
            float feet = pos.y;
            hv = Climb(pos, hv, feet, dt);
            cc.Move(new Vector3(hv.x, vel.y, hv.z) * dt);
            pos = transform.position;
            float gy = Ground(pos.x, pos.z);
            bool was = grounded;
            if (pos.y <= gy + .02f || (was && vel.y <= 0 && pos.y < gy + .42f))
            {
                float dy = gy - pos.y;
                if (!was && vel.y < -3.5f)
                {
                    dipV -= Mathf.Min(6, -vel.y) * .30f;
                    Sfx.Play(Pile.I.CountAt(pos.x, pos.z) > 0 ? "land_paper" : "land", .7f);
                }
                cc.enabled = false;
                transform.position = new Vector3(pos.x, dy > 0 ? Mathf.Lerp(pos.y, gy, 1 - Mathf.Exp(-28 * dt)) : gy, pos.z);
                if (transform.position.y < gy - .5f) transform.position = new Vector3(pos.x, gy, pos.z);
                cc.enabled = true;
                vel.y = -1;
                grounded = true;
            }
            else if (cc.isGrounded)
            {
                grounded = true;
                vel.y = Mathf.Max(vel.y, -1);
            }
            else
                grounded = false;
            if ((cc.collisionFlags & CollisionFlags.Above) != 0 && vel.y > 0) vel.y = 0;
            vel.x = hv.x;
            vel.z = hv.z;
            var moved = transform.position - lastPos;
            moved.y = 0;
            float dist = moved.magnitude;
            lastPos = transform.position;
            if (dist < 2)
            {
                g.S.Inc("walk", dist);
                step += grounded ? dist : 0;
            }
            Speed01 = Mathf.Lerp(Speed01, grounded ? Mathf.Clamp01(dist / dt / 7f) : 0, 1 - Mathf.Exp(-10 * dt));
            g.S.Max("depth", -transform.position.y);
            if (step > (sprinting ? 2.3f : 1.7f))
            {
                step = 0;
                Sfx.Play(Pile.I.CountAt(pos.x, pos.z) > 0 && Pile.InBounds(pos.x, pos.z) ? "step_paper" : "step", .5f);
            }
            CameraRig(dt, m.x);
        }
        Vector3 Climb(Vector3 p, Vector3 hv, float feet, float dt)
        {
            const float max = .62f;
            if (hv.sqrMagnitude < .0004f) return hv;
            float r = .28f;
            var d = hv.normalized;
            bool Block(Vector3 v)
            {
                if (v.sqrMagnitude < .0001f) return false;
                var q = p + v * dt + v.normalized * r;
                return Ground(q.x, q.z) - feet > max;
            }
            if (!Block(hv)) return hv;
            var a = new Vector3(hv.x, 0, 0);
            var b = new Vector3(0, 0, hv.z);
            if (Mathf.Abs(d.x) > Mathf.Abs(d.z))
            {
                if (!Block(a)) return a;
                if (!Block(b)) return b;
            }
            else
            {
                if (!Block(b)) return b;
                if (!Block(a)) return a;
            }
            return Vector3.zero;
        }
        void CameraRig(float dt, float strafe)
        {
            eye = Mathf.Lerp(eye, crouching ? 1.02f : 1.62f, 1 - Mathf.Exp(-12 * dt));
            dipV += (-dip * 160 - dipV * 17) * dt;
            dip += dipV * dt;
            bobT += dt * (sprinting ? 12.5f : 9.5f) * Speed01;
            tilt = Mathf.Lerp(tilt, -strafe * 1.1f, 1 - Mathf.Exp(-7 * dt));
            shake = Mathf.MoveTowards(shake, 0, dt * 2.2f);
            float bob = Settings.Bob ? Speed01 : 0;
            var sh = shake * shake * Settings.Shake;
            head.localPosition =
                new Vector3(Mathf.Cos(bobT * .5f) * .022f * bob, eye + dip * .30f + Mathf.Sin(bobT) * .030f * bob, 0);
            head.localRotation = Quaternion.Euler(pitch + (Mathf.PerlinNoise(Time.time * 24, 0) - .5f) * 6 * sh,
                                                  (Mathf.PerlinNoise(0, Time.time * 24) - .5f) * 6 * sh,
                                                  tilt + (Mathf.PerlinNoise(Time.time * 24, 9) - .5f) * 5 * sh);
            fov = Mathf.Lerp(
                fov, Settings.Fov + (sprinting && Speed01 > .5f ? 6 : 0) + (jetting ? 6 : 0) + (Game.I.SpeedMult > 1.2f ? 5 : 0),
                1 - Mathf.Exp(-7 * dt));
            cam.fieldOfView = Wide(fov);
            if (!lamp)
            {
                lamp = new GameObject("HeadLamp").AddComponent<Light>();
                lamp.transform.SetParent(cam.transform, false);
                lamp.transform.localPosition = new Vector3(-.2f, .35f, -.1f);
                lamp.type = LightType.Spot;
                lamp.range = 17;
                lamp.spotAngle = 118;
                lamp.innerSpotAngle = 30;
                lamp.color = new Color(1, .90f, .72f);
                lamp.shadows = LightShadows.None;
            }
            lamp.intensity =
                Mathf.Lerp(lamp.intensity, Mathf.Clamp01((-.4f - transform.position.y) / 3.5f) * 46, 1 - Mathf.Exp(-2 * dt));
        }
        public Ray Aim => new Ray(cam.transform.position, cam.transform.forward);
    }
}
