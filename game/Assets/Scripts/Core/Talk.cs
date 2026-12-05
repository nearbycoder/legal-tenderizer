using System.Collections.Generic;
using UnityEngine;

namespace LT
{
    /// Everything Gus and the bank's loudspeaker say without being asked. Lines wait their turn, so nobody talks over anybody.
    public class Talk : MonoBehaviour
    {
        static readonly string[] Eating = {
            "Mmm. Crispy.",
            "Tastes like Tuesday.",
            "More, please.",
            "Gus is not full. Gus is never full.",
            "Ooh. A vintage one.",
            "Compliments to the bank.",
            "Gus should chew more. Gus will not.",
        };
        static readonly string[] Golden = { "Mmm. Twenty-four carrot.", "Gold goes straight to Gus's hips." };
        static readonly string[] Bored = { "Gus can wait. Gus would rather not.", "Is anybody going to eat that? All of that?",
                                           "Gus is thinking about lunch. Any lunch." };
        static readonly string[] Patted = { "Hee hee. That tickles the rollers.", "Gus likes you. Gus will eat you last.",
                                            "Again. Again!" };
        static readonly string[] Idle = {
            "This is a reminder that the vault is watched day and night by Gary. Gary is on vacation.",
            "If you can hear this announcement, you are not supposed to.",
            "Money cannot buy happiness. It can, however, buy a shovel.",
            "The raccoon in the lobby is not a member of staff.",
            "Lost property. One sense of shame. Please describe it to claim it.",
            "Gilded Trust. Your money is safe with us. Please do not check.",
        };
        static readonly string[] Floors = {
            null,
            "You are now entering Savings. Please whisper.",
            "You are now entering Bonds. Please do not form any.",
            "You are now entering Offshore. For tax purposes, this floor does not exist.",
            "You are now entering the Foundation. The statues are only decorative. Probably.",
        };
        const string Gold = "Attention, valued customers. Gold rush. Please panic in an orderly fashion.",
                     Sale = "Attention. Fire sale. There is no fire.",
                     Crate = "Would the owner of a jackpot crate please collect it before it sinks.";

        struct Line
        {
            public string who, text;
            public float at, until;
        }
        static readonly List<Line> queue = new List<Line>();
        static readonly Dictionary<string[], int> last = new Dictionary<string[], int>();
        float gusT = 12, eatT, idleT = 200;

        void Awake() => queue.Clear();

        static string Pick(string[] from)
        {
            last.TryGetValue(from, out int old);
            int i = Random.Range(0, from.Length);
            if (i == old) i = (i + 1) % from.Length;
            last[from] = i;
            return from[i];
        }
        static void Say(string who, string text, float delay = 0)
        {
            if (In.Bot || text == null) return;
            queue.Add(new Line { who = who, text = text, at = Time.time + delay, until = Time.time + delay + 9 });
        }

        public static void Event(string id) => Say("tannoy", id == "gold" ? Gold : id == "sale" ? Sale : Crate, 1.6f);
        public static void Floor(int level) => Say("tannoy", Floors[Mathf.Clamp(level, 0, Floors.Length - 1)], 1.4f);
        public static void Pat() => Say("gus", Pick(Patted), .3f);

        void Update()
        {
            var g = Game.I;
            if (!g || !g.playing || Director.I.Busy || Ui.I.screen != null) return;
            float dt = Time.deltaTime;
            var gus = Shredder.I;

            gusT -= dt;
            eatT = gus.Eating ? eatT + dt : 0;
            if (gusT < 0 && eatT > 1.2f)
            {
                Say("gus", Pick(gus.EatingGold ? Golden : Eating));
                gusT = Random.Range(70, 120);
            }
            else if (gusT < 0 && gus.Sulking)
            {
                Say("gus", Pick(Bored));
                gusT = Random.Range(80, 130);
            }

            idleT -= dt;
            if (idleT < 0 && !g.cleared)
            {
                Say("tannoy", Pick(Idle));
                idleT = Random.Range(240, 380);
            }

            for (int i = 0; i < queue.Count; i++)
            {
                var l = queue[i];
                if (Time.time > l.until)
                {
                    queue.RemoveAt(i--);
                    continue;
                }
                if (Time.time < l.at || Voice.Talking || Ui.I.TipShowing) continue;
                queue.RemoveAt(i);
                Game.Say(l.text, 3, l.who);
                break;
            }
        }
    }
}
