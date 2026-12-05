using System;
using System.Collections;
using UnityEngine;

namespace LT
{
    public class TaskDef
    {
        public string text, icon;
        public float goal = 1;
        public bool count;
        public Func<float> f;
        public bool done;
        public float now;
    }

    /// Story beats: menu, intro, tutorial tasks, ending.
    [DefaultExecutionOrder(-5)]
    public class Director : MonoBehaviour
    {
        public static Director I;
        public int task;
        public bool Busy, swapping;
        TaskDef[] T;
        public static event Action<Color, float> OnFlash;
        public static void Flash(Color c, float t) => OnFlash?.Invoke(c, t);
        public static bool SkipMenu;
        float crouchT, sprintT, base0;
        Transform nickel;
        Raccoon paws;
        Vector3 np, home;
        GameObject sign;
        public int Tasks => T?.Length ?? 0;
        public TaskDef Current => T != null && task < T.Length ? T[task] : null;
        void Awake() { I = this; }
        void Start()
        {
            var g = Game.I;
            var s = g.S;
            nickel = World.I.nickel;
            paws = nickel.GetComponent<Raccoon>();
            np = home = nickel.position;
            if (!SkipMenu)
            {
                np = new Vector3(1.75f, 0, -34.6f);
                sign = GameObject.Find("Sign_Trust");
                if (sign) sign.SetActive(false);
            }
            T = new[] {
                new TaskDef { text = "Stretch your legs  [MOVE]", icon = "footprints", goal = 8,
                              f = () => (float)g.S.Get("walk") },
                new TaskDef { text = "Duck down  [DUCK]", icon = "caret-double-down", f = () => crouchT },
                new TaskDef { text = "Leg it  [RUN]", icon = "person-simple-run", f = () => sprintT },
                new TaskDef { text = "Grab cash off the pile. Hold [FIRE]", icon = "hand", goal = 6, count = true,
                              f = () => (float)g.S.Get("grab") },
                new TaskDef { text = "Feed it to Gus, the shredder with the eyes. Hold [FIRE]", icon = "gear", goal = 6,
                              count = true, f = () => g.S.shredded },
                new TaskDef { text = "Buy an upgrade  [SHOP]", icon = "shopping-bag", f = () => g.S.upgradesBought },
                new TaskDef { text = "Learn a knack  [KNACKS]", icon = "sparkle", f = () => g.S.knacksLearned },
                new TaskDef { text = "Aim at the glowing boost bill and press [FIRE]", icon = "lightning",
                              f = () => (float)g.S.Get("boost") },
                new TaskDef { text = "Shred 1,000 bundles", icon = "confetti", goal = 1000, count = true,
                              f = () => g.S.shredded },
                new TaskDef { text = "Buy ARMFUL, your first signature move", icon = "person-arms-spread",
                              f = () => g.S.Lvl("armful") },
                new TaskDef { text = "Get a pail", icon = "pail", f = () => g.S.Lvl("bucket") },
                new TaskDef { text = "Dig out the chest under the light", icon = "treasure-chest", goal = 100,
                              f = () => World.I.ChestOpen(0) ? 100 : World.I.ChestDig(0) * 95 },
                new TaskDef { text = "Get a proper shovel", icon = "shovel", f = () => g.S.Lvl("shovel") },
                new TaskDef { text = "Hire some Magpies", icon = "drone", f = () => g.S.Lvl("drones") },
                new TaskDef { text = "Get the vacuum", icon = "vacuum", f = () => g.S.Lvl("vac") },
                new TaskDef { text = "Clear every last bundle", icon = "broom", goal = 100,
                              f = () => (float)(100 * (1 - Math.Min(1, Pile.I.Remaining / (double)VaultLayout.TotalBundles))) },
            };
            Ui.HudHidden = false;
            LT.Ending.Override = null;
            if (!SkipMenu)
            {
                Ui.I.Open("menu");
                Sfx.Music = "menu";
                Player.I.enabled = false;
                ViewModel.I.gameObject.SetActive(false);
            }
            chestBeam = null;
        }
        public void Begin(bool load)
        {
            var g = Game.I;
            Ui.I.Open(null);
            bool ok = load && g.LoadGame();
            if (!load) Game.WipeSave();
            if (Record.Crown && !g.S.hats.Contains("crown")) g.S.hats.Add("crown");
            g.playing = true;
            if (sign) sign.SetActive(true);
            np = home;
            nickel.position = home;
            var pl = Player.I;
            pl.cam.transform.localPosition = Vector3.zero;
            pl.cam.transform.localRotation = Quaternion.identity;
            pl.enabled = true;
            ViewModel.I.gameObject.SetActive(true);
            Sfx.Music = "game";
            Ui.I.Open(null);
            Flash(Color.black, 1.2f);
            if (!ok)
                StartCoroutine(Intro());
            else
                Game.Say("Back again? Gus missed you. I also missed you. A normal amount.", 5);
        }
        IEnumerator Intro()
        {
            Busy = true;
            Ui.HudHidden = true;
            var pl = Player.I;
            pl.Teleport(new Vector3(2.4f, .1f, -40.4f));
            pl.yaw = Quaternion.LookRotation(np - pl.transform.position).eulerAngles.y;
            pl.pitch = 8;
            yield return new WaitForSeconds(.9f);
            yield return Ui.I.Dialogue(("smile", "We did it. We're IN. A whole vault, just us two."),
                                       ("wow", "One billion bundles. I counted. Twice. I had a long wait in that vent."),
                                       ("sly", "Small problem. Every single bill is numbered. Spend one and it's handcuffs."),
                                       ("talk", "So we don't spend it. We shred it. No evidence, no crime. That's just math."),
                                       ("smile", "This is Gus. Gus eats money and, for reasons I respect, pays us for it."),
                                       ("gus_hungry", "Hello. Is it dinner?"),
                                       ("smile", "It's always dinner, big guy. Go on, partner. Feed him!"));
            Busy = false;
            Ui.HudHidden = false;
            Game.Say("Walk around a bit first. Get a feel for crime.", 5);
        }
        int chat;
        static readonly string[] Lines = {
            "I'd help, but I'm management.",
            "Gus likes the gold ones. They taste of regret.",
            "If anyone asks, we're the cleaners. Technically true.",
            "Deeper bundles are worth more. Rich people hide the good stuff at the bottom.",
            "The flying bills? Grab 'em. Don't overthink it.",
            "My mom wanted me to be a dentist. Look at me now, Mom.",
            "Keep moving without a break and you get into the flow. Very spiritual. Very lucrative.",
            "Found a golden note? Teller machine, over there. Don't ask it questions.",
            "I've named every bundle. That one's Kevin.",
            "Half the vault's floor is under the other half. Architects."
        };
        public void Chat()
        {
            Game.Say(Lines[chat++ % Lines.Length], 4);
            paws.Cheer();
        }

        GameObject chestBeam;
        void Update()
        {
            var g = Game.I;
            float dt = Time.deltaTime;
            var pl = Player.I;
            if (nickel) nickel.position = np;
            Shader.SetGlobalVector("_LT_Player", pl.transform.position);
            if (!g.playing)
            {
                float a = Time.unscaledTime * .12f;
                pl.cam.transform.position = new Vector3(-.35f + Mathf.Sin(a) * .55f, 1.62f + Mathf.Sin(a * .7f) * .12f,
                                                        -38.4f + Mathf.Sin(a * .5f) * .25f);
                pl.cam.transform.rotation = Quaternion.LookRotation(new Vector3(-.5f, 1.45f, -30) - pl.cam.transform.position);
                pl.cam.fieldOfView = 58;
                return;
            }
            if (Busy) return;
            if (pl.crouching) crouchT += dt * 2;
            if (pl.sprinting) sprintT += dt * 1.2f;
            var t = Current;
            if (t != null && !t.done)
            {
                t.now = Mathf.Max(0, t.f());
                if (t.now >= t.goal && task < T.Length - 1) StartCoroutine(Done(t));
            }
            if (task == 7 && World.I.Bills == 0 && !swapping) World.I.SpawnBill(true);
            bool cb = task == 11 && !World.I.ChestOpen(0);
            if (cb && !chestBeam)
            {
                chestBeam = new GameObject("ChestBeam");
                Vfx.Beam(chestBeam.transform, new Color(1.6f, 1.1f, .4f, .8f), .9f, 10);
            }
            if (!cb && chestBeam) Destroy(chestBeam);
            if (chestBeam)
            {
                var p = World.I.ChestPos(0);
                p.y = Pile.I.HeightAt(p.x, p.z) - .2f;
                chestBeam.transform.position = p;
            }
        }
        IEnumerator Done(TaskDef t)
        {
            t.done = true;
            paws.Cheer();
            Sfx.Play("task");
            yield return new WaitForSeconds(1.1f);
            swapping = true;
            yield return new WaitForSeconds(.4f);
            task++;
            while (task < T.Length - 1 && T[task].f() >= T[task].goal) task++;
            swapping = false;
            switch (task)
            {
            case 3:
                Game.Say("Right. Money. Pick some up. It's everywhere, you can't miss it.", 5);
                break;
            case 4:
                Game.Say("Paws full? Aim at Gus and hold the button. Mind your fingers.", 5);
                break;
            case 5:
                Game.Say("He paid us! Quick, spend it on something sensible. Or don't.", 5);
                break;
            case 6:
                Game.Say("You leveled up. Learn a knack. They're like skills, but you can blame someone.", 5);
                break;
            case 7:
                Game.Say("See that glowing bill? Point at it and grab. Distance isn't a problem, physics is asleep.", 6);
                break;
            case 11:
                Game.Say("There's a chest under that light. Dig straight down. Very pirate.", 6);
                break;
            case 15:
                Game.Say("That's the full kit. All that's left is... all of it.", 6);
                break;
            }
        }
        public void Ending() => LT.Ending.I.Play();
        public void MoveNickel(Vector3 p) => np = p;
    }
}
