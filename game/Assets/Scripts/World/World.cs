using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using Random = UnityEngine.Random;

namespace LT
{
    public class Usable
    {
        public Transform t;
        public float range = 2.8f;
        public Vector3 off;
        public Func<string> prompt;
        public Action use;
        public Vector3 Pos => t.TransformPoint(off);
    }

    /// Everything that lives in the vault besides the money: boost bills, golden notes, finds, chests, events and deliveries.
    [DefaultExecutionOrder(-10)]
    public class World : MonoBehaviour
    {
        public static World I;
        public readonly List<Usable> usables = new List<Usable>();
        public Usable focus;
        public string prompt;
        public GameObject relicsPrefab, chestPrefab, cratePrefab, keyPrefab, hatsPrefab;
        public Mesh bundleMesh;
        public Material bundleMat;
        public Transform teller, finds, pump, nickel, hatch, buttons;
        public Renderer tellerScreen;
        public static readonly string[] LevelName = { "PETTY CASH", "SAVINGS", "BONDS", "OFFSHORE", "THE FOUNDATION" };
        class Bill
        {
            public Transform t;
            public string id;
            public float life;
            public Vector3 p;
            public GameObject go;
            public Color c;
        }
        class Buried
        {
            public Transform t;
            public Vector3 p;
            public bool got, seen;
            public int idx;
            public GameObject go;
            public Usable u;
        }
        readonly List<Bill> bills = new List<Bill>();
        readonly List<Buried> notes = new List<Buried>(), relics = new List<Buried>(), chests = new List<Buried>();
        public int notesHeld;
        float billT = 45, eventT = 330, pumpT;
        public int deliveries, seenLevel;
        public string evt;
        public float evtLeft, evtDur;
        public bool crateHeld;
        GameObject crate;
        float crateLife;
        Transform carried;
        GameObject finder;
        AudioHandle wind;
        public bool delivering;
        public int NotesLeft
        {
            get {
                int n = 0;
                foreach (var x in notes)
                    if (!x.got) n++;
                return n;
            }
        }
        public long TotalLeft => Pile.I.Remaining + Game.I.hand.count + Game.I.bag.count + (Flock.I ? Flock.I.Carried : 0) +
                                 (Tools.I ? Tools.I.inFlight.count : 0);

        void Awake() => I = this;
        void Start()
        {
            Bury();
            Fixtures();
        }
        GameObject Bundle(Transform p, Vector3 scale, int denom, bool gold)
        {
            var g = new GameObject("bundle");
            g.transform.SetParent(p, false);
            g.transform.localScale = scale;
            g.AddComponent<MeshFilter>().sharedMesh = bundleMesh;
            var r = g.AddComponent<MeshRenderer>();
            r.sharedMaterial = Solo.Mat(bundleMat);
            Solo.Style(r, denom, gold);
            return g;
        }

        // ---------------- buried things ----------------
        void Bury()
        {
            var r = new System.Random(4207);
            float F(float a, float b) => a + (float)r.NextDouble() * (b - a);
            Vector3 Spot(int l, float lo, float hi)
            {
                float h = VaultLayout.LevelHalf[l] - 1.6f;
                for (int k = 0; k < 200; k++)
                {
                    var p = new Vector3(F(-h, h), VaultLayout.LevelY(l) + F(lo, hi), F(-h, h));
                    if (VaultLayout.FloorAt(p.x, p.z) < p.y) return p;
                }
                return new Vector3(0, VaultLayout.LevelY(l) + 1, 0);
            }
            int[] per = { 5, 6, 7, 7, 5 };
            int n = 0;
            for (int l = 0; l < 5; l++)
                for (int i = 0; i < per[l]; i++)
                {
                    var b = new Buried { idx = n++, p = Spot(l, .3f, 3.5f) };
                    b.go = new GameObject("GoldenNote");
                    b.go.transform.SetParent(transform);
                    b.t = b.go.transform;
                    Bundle(b.t, new Vector3(1.5f, .22f, 1.5f), 4, true);
                    Vfx.Beam(b.t, new Color(1.6f, 1.05f, .3f, .55f), .35f, 2.2f);
                    Buryable(b, () => "Pocket golden note",
                             () =>
                             {
                                 notesHeld++;
                                 Game.Notify("money-wavy", "GOLDEN NOTE",
                                             $"Feed it to the Gold Teller in the lobby. {notesHeld} held");
                                 Sfx.Play("note");
                                 Vfx.Spark(b.t.position, 24, Vfx.Gold, 3);
                             });
                    notes.Add(b);
                }
            int[] rl = { 0, 1, 1, 2, 2, 3, 3, 4, 4 };
            for (int i = 0; i < 9; i++)
            {
                int k = i;
                var b = new Buried { idx = i, p = Spot(rl[i], .2f, 2.6f) };
                b.go = new GameObject("Find " + Content.Relics[i].id);
                b.go.transform.SetParent(transform);
                b.t = b.go.transform;
                var m = Relic(i, b.t);
                m.localScale *= 1.5f;
                Vfx.Beam(b.t, new Color(.9f, .6f, 2f, .6f), .5f, 3f);
                Buryable(b, () => "Take " + Content.Relics[k].name, () => TakeRelic(k));
                relics.Add(b);
            }
            Vector3[] cp = { new Vector3(-5, 0, -28.2f), new Vector3(22.6f, 0, 9), new Vector3(-8, 0, 16.8f),
                             new Vector3(-11, 0, -10.5f), new Vector3(4.5f, 0, -4.5f) };
            for (int i = 0; i < 5; i++)
            {
                int k = i;
                var b = new Buried { idx = i, p = new Vector3(cp[i].x, VaultLayout.LevelY(i), cp[i].z) };
                b.go = Instantiate(chestPrefab, transform);
                b.t = b.go.transform;
                b.t.position = b.p;
                b.t.rotation = Quaternion.Euler(0, 180 + i * 37, 0) * b.t.rotation;
                b.t.localScale *= 1.25f;
                var u = new Usable { t = b.t, off = Vector3.up * .4f, range = 3.2f,
                                     prompt = () => b.got || !Exposed(b) ? null : "Open chest",
                                     use = () => StartCoroutine(OpenChest(b)) };
                usables.Add(u);
                chests.Add(b);
            }
        }
        Transform Relic(int i, Transform parent)
        {
            var src = Content.Relics[i].mesh;
            foreach (Transform t in relicsPrefab.GetComponentsInChildren<Transform>(true))
                if (t.name == src)
                {
                    var g = Instantiate(t.gameObject, parent);
                    g.transform.localPosition = Vector3.zero;
                    g.transform.localRotation = t.rotation;
                    return g.transform;
                }
            return new GameObject("missing " + src).transform;
        }
        void Buryable(Buried b, Func<string> prompt, Action got)
        {
            b.u = new Usable { t = b.t, range = 3.6f, prompt = () => b.got || !b.go.activeSelf ? null : prompt(),
                               use = () =>
                               {
                                   if (b.got) return;
                                   b.got = true;
                                   got();
                                   b.go.SetActive(false);
                                   Game.Dirty();
                               } };
            usables.Add(b.u);
            b.go.SetActive(false);
        }
        void TakeRelic(int k)
        {
            var r = Content.Relics[k];
            var g = Game.I;
            if (!g.S.relics.Contains(r.id)) g.S.relics.Add(r.id);
            if (g.S.relics.Count == Content.Relics.Length && !g.S.hats.Contains("top"))
            {
                g.S.hats.Add("top");
                Game.Notify("baseball-cap", "NEW HAT: NEW MONEY", "The Finds wall is complete. +10% income  [PAUSE]");
            }
            g.S.Recalc();
            Game.Notify("magnifying-glass", "FIND: " + r.name.ToUpperInvariant(), r.lore + "  " + Content.FxText(r.fx));
            Sfx.Play("relic");
            Vfx.Jackpot(relics[k].t.position);
            ShowRelic(k);
        }
        void ShowRelic(int k)
        {
            if (!finds) return;
            var t = Relic(k, finds);
            t.SetParent(null, true);
            t.position = finds.TransformPoint(new Vector3(-(-1.06f + 1.06f * (k % 3)), 2.62f - .9f * (k / 3), .12f));
            t.SetParent(finds, true);
        }
        bool Exposed(Buried b) => Pile.I.HeightAt(b.p.x, b.p.z) < b.p.y + .5f;
        public bool ChestOpen(int i) => chests.Count > i && chests[i].got;
        public Vector3 ChestPos(int i) => chests[i].p;
        public float ChestDig(int i)
        {
            float top = -.2f, h = Pile.I.HeightAt(chests[i].p.x, chests[i].p.z);
            return Mathf.Clamp01((top - h) / (top - chests[i].p.y - .3f));
        }
        IEnumerator OpenChest(Buried b)
        {
            b.got = true;
            var g = Game.I;
            Transform lid = null, coins = null;
            foreach (var t in b.t.GetComponentsInChildren<Transform>())
            {
                if (t.name == "Lid") lid = t;
                if (t.name == "Coins") coins = t;
            }
            Sfx.Play("chest");
            var ax = lid.parent.InverseTransformDirection(b.t.right);
            var r0 = lid.localRotation;
            for (float u = 0; u < 1; u += Time.deltaTime * 1.7f)
            {
                float e = 1 - Mathf.Pow(1 - u, 3) * Mathf.Cos(u * 9);
                lid.localRotation = Quaternion.AngleAxis(-105 * e, ax) * r0;
                yield return null;
            }
            double cash = Big(90) * g.St[Stat.ChestCash];
            g.Earn(cash);
            Vfx.Jackpot(b.t.position + Vector3.up * .6f);
            Sfx.Play("jackpot");
            g.S.Inc("chest");
            string[] hats = { "cone", "chef", "prop", "hard", "wiz" };
            var id = hats[b.idx];
            var h = Array.Find(Content.Hats, x => x.id == id);
            if (!g.S.hats.Contains(id)) g.S.hats.Add(id);
            Game.Big("TREASURE!", "+" + Num.Money(cash));
            Game.Notify("treasure-chest", "NEW HAT: " + h.name.ToUpperInvariant(),
                        h.perk + ". Put it on in the wardrobe  [PAUSE]");
            Game.Dirty();
        }
        /// A reward worth `seconds` of typical income at this point in the run. Lumpy deposits must not inflate it.
        public double Big(float seconds)
        {
            var g = Game.I;
            double want = Balance.Income(g.S.upgradesBought);
            return seconds * Math.Max(want * .6, Math.Min(g.slowRate, want * 1.5)) + g.Price(g.HandCap) * .5;
        }

        // ---------------- lobby fixtures ----------------
        void Fixtures()
        {
            var g = Game.I;
            usables.Add(new Usable { t = teller, off = new Vector3(0, 1.4f, .4f), range = 3.4f,
                                     prompt = () => notesHeld > 0 ? $"Insert golden note ({notesHeld})"
                                                                  : "Gold Teller: accepts golden notes only",
                                     use = () =>
                                     {
                                         if (notesHeld == 0)
                                         {
                                             Sfx.Play("deny");
                                             return;
                                         }
                                         notesHeld--;
                                         StartCoroutine(Teller());
                                     } });
            usables.Add(new Usable { t = Shredder.I.transform, off = new Vector3(0, 1.8f, 1), range = 3.4f,
                                     prompt = () => g.hand.count + g.bag.count > 0 || crateHeld ? null : "Pat Gus",
                                     use = () =>
                                     {
                                         Shredder.I.Pat();
                                         g.S.Inc("pat");
                                     } });
            usables.Add(new Usable { t = nickel, off = new Vector3(0, 1, 0), range = 3, prompt = () => "Chat",
                                     use = () => Director.I.Chat() });
            if (buttons)
                foreach (Transform b in buttons)
                {
                    int lvl = b.name[^1] - '0';
                    bool lobby = b.name.StartsWith("Lobby");
                    usables.Add(new Usable { t = b, off = new Vector3(0, 0, .1f), range = 3.4f,
                                             prompt = () => lobby ? (seenLevel < 1 ? null : "Express to " + LevelName[seenLevel])
                                                                  : "Express to Gus",
                                             use = () => Express(lobby ? seenLevel : -1) });
                }
        }
        public void Express(int lvl)
        {
            Player.I.riding = null;
            Sfx.Play("express");
            var p = new Vector3(0, .1f, -39);
            float yaw = 180;
            if (lvl > 0)
            {
                float h = VaultLayout.LevelHalf[lvl] - 2;
                p = new Vector3(2.5f, 0, -h);
                p.y = Player.Ground(p.x, p.z) + .1f;
                yaw = 0;
            }
            Vfx.Spark(Player.I.transform.position + Vector3.up, 30, new Color(.5f, .9f, 1), 3);
            Player.I.Teleport(p);
            Player.I.yaw = yaw;
            Player.I.pitch = 4;
            Director.Flash(new Color(.75f, .95f, 1, .9f), .45f);
        }
        IEnumerator Teller()
        {
            var g = Game.I;
            g.S.Inc("note");
            Sfx.Play("teller");
            int i = g.S.prizes.Count;
            g.S.prizes.Add(i.ToString());
            var pr = Content.Prizes[i % Content.Prizes.Length];
            yield return new WaitForSeconds(1.1f);
            string d = pr.desc;
            if (pr.cashSeconds > 0)
            {
                double c = Big((float)pr.cashSeconds * .5f);
                g.Earn(c);
                d = "+" + Num.Money(c) + ". " + pr.desc;
            }
            else
                g.S.Recalc();
            Vfx.Jackpot(teller.TransformPoint(new Vector3(0, 1.6f, .8f)));
            Sfx.Play("jackpot");
            Game.Notify(pr.icon, pr.name.ToUpperInvariant(), d);
            Game.Dirty();
        }

        // ---------------- boost bills ----------------
        static readonly(string id, string name, string icon, float mult, Color c,
                        float w)[] Kinds = { ("money", "2x MONEY", "currency-dollar", 2, new Color(1.9f, 1.2f, .25f), 3),
                                             ("value", "5x BUNDLE VALUE", "money-wavy", 5, new Color(.4f, 1.9f, .6f), 1),
                                             ("speed", "2x SPEED", "lightning", 2, new Color(.3f, 1.2f, 2f), 2),
                                             ("shred", "3x SHREDDER", "gear-six", 3, new Color(1.9f, .5f, .3f), 1.6f),
                                             ("bag", "EXPANDED BAG", "bag", 2, new Color(1.5f, .6f, 1.9f), 2),
                                             ("frenzy", "FRENZY", "fire", 2.2f, new Color(2.1f, .35f, .2f), 1.4f),
                                             ("all", "1.5x EVERYTHING", "star-four", 1.5f, new Color(1.6f, 1.6f, 1.6f), 1),
                                             ("warp", "TIME WARP", "clock-clockwise", 4, new Color(.6f, .6f, 2.2f), 1) };
        public void SpawnBill(bool tutorial = false)
        {
            var pl = Player.I;
            Vector3 p = default;
            for (int k = 0; k < 30; k++)
            {
                float a = Random.value * 6.283f, r = tutorial ? 8 : Random.Range(7f, 22f);
                p = new Vector3(Mathf.Clamp(pl.transform.position.x + Mathf.Cos(a) * r, -29, 29), 0,
                                Mathf.Clamp(pl.transform.position.z + Mathf.Sin(a) * r, -29, 29));
                if (Pile.I.CountAt(p.x, p.z) > 0) break;
            }
            p.y = Pile.I.HeightAt(p.x, p.z) + 1.25f;
            float tw = 0;
            foreach (var k in Kinds)
                if (k.id != "frenzy" || Game.I.St.Has(Stat.UFrenzy)) tw += k.w;
            float pick = Random.value * tw;
            int ki = 0;
            for (int i = 0; i < Kinds.Length; i++)
            {
                if (Kinds[i].id == "frenzy" && !Game.I.St.Has(Stat.UFrenzy)) continue;
                pick -= Kinds[i].w;
                ki = i;
                if (pick <= 0) break;
            }
            if (tutorial) ki = 0;
            var b = new Bill { id = Kinds[ki].id, p = p, life = tutorial ? 600 : 26, c = Kinds[ki].c };
            b.go = new GameObject("Boost");
            b.t = b.go.transform;
            b.t.SetParent(transform);
            b.t.position = p;
            var m = Bundle(b.t, new Vector3(3.4f, .9f, 3.4f), 4, true);
            m.transform.localRotation = Quaternion.Euler(72, 0, 0);
            var col = b.c;
            col.a = .34f;
            Vfx.Beam(b.t, col, 1.5f, 15).transform.localPosition += Vector3.down * 1.2f;
            col.a = .55f;
            Vfx.Beam(b.t, col, .28f, 15).transform.localPosition += Vector3.down * 1.2f;
            var l = b.go.AddComponent<Light>();
            l.color = new Color(b.c.r, b.c.g, b.c.b) / 2;
            l.intensity = 14;
            l.range = 7;
            bills.Add(b);
            Sfx.Play("bill_spawn", .6f);
        }
        public int Bills => bills.Count;
        public Vector3 BillPos => bills[0].t.position;
        void Catch(Bill b)
        {
            int k = Array.FindIndex(Kinds, x => x.id == b.id);
            var d = Kinds[k];
            Game.I.AddBoost(d.id, d.name, d.icon, d.mult, d.id == "value" ? .6f : d.id == "warp" ? .7f : 1);
            Game.Big(d.name, "Boost caught");
            Vfx.Jackpot(b.t.position);
            Fly.Send(b.t.position, .3f, ViewModel.I.HandAnchor, Vector3.zero, 8, 4, true, .5f, .5f);
            Remove(b);
        }
        void Remove(Bill b)
        {
            bills.Remove(b);
            Destroy(b.go);
        }
        static bool Over(Bill b, Ray r, float slack)
        {
            var d = b.t.position - r.origin;
            return Vector3.Angle(d, r.direction) < slack + Mathf.Rad2Deg * Mathf.Atan(.75f / d.magnitude);
        }
        public bool Pointed(Ray r, float slack)
        {
            foreach (var b in bills)
                if (Over(b, r, slack)) return true;
            return false;
        }
        public bool TryClick(Ray r, bool down)
        {
            if (!down) return false;
            foreach (var b in bills)
                if (Over(b, r, In.Device == Device.Keys ? 2.2f : 4.5f))
                {
                    Catch(b);
                    return true;
                }
            foreach (var l in new[] { notes, relics, chests })
                foreach (var n in l)
                {
                    if (n.got || !n.go.activeSelf) continue;
                    var d = n.t.position + Vector3.up * .2f - r.origin;
                    if (d.magnitude < 4.2f && Vector3.Angle(d, r.direction) < 9)
                    {
                        if (l == chests)
                        {
                            if (!Exposed(n)) continue;
                            StartCoroutine(OpenChest(n));
                        }
                        else
                            n.u.use();
                        return true;
                    }
                }
            if (crate && !crateHeld)
            {
                var d = crate.transform.position + Vector3.up * .3f - r.origin;
                if (d.magnitude < 5 && Vector3.Angle(d, r.direction) < 12)
                {
                    PickCrate();
                    return true;
                }
            }
            return false;
        }

        // ---------------- vault events ----------------
        public void StartEvent(string id)
        {
            if (evt != null) EndEvent();
            var g = Game.I;
            evt = id;
            float m = g.St.F(Stat.EventTime);
            if (id == "gold")
            {
                evtLeft = evtDur = 22 * m;
                Pile.I.allGold = true;
                Game.Big("GOLD RUSH", "Every bundle is worth double");
                Sfx.Play("jackpot");
                Director.Flash(new Color(1, .8f, .3f, .6f), .6f);
            }
            else if (id == "sale")
            {
                evtLeft = evtDur = 50 * m;
                g.S.discount = g.St[Stat.Discount];
                Game.Big("FIRE SALE", "All upgrades " + Num.Pct(g.S.discount) + " off");
                Sfx.Play("event");
                Game.Dirty();
            }
            else if (id == "crate")
            {
                evtLeft = evtDur = 35 * m;
                StartCoroutine(Crate());
                Game.Big("JACKPOT CRATE", "Grab it before it sinks, then feed it to Gus");
                Sfx.Play("event");
            }
            Talk.Event(id);
        }
        void EndEvent()
        {
            if (evt == "gold") Pile.I.allGold = false;
            if (evt == "sale")
            {
                Game.I.S.discount = 0;
                Game.Dirty();
            }
            evt = null;
        }
        IEnumerator Crate()
        {
            var pl = Player.I.transform.position;
            Vector3 p = pl;
            for (int k = 0; k < 40; k++)
            {
                var d = Random.insideUnitCircle.normalized * Random.Range(6f, 11f);
                p = new Vector3(Mathf.Clamp(pl.x + d.x, -28, 28), 0, Mathf.Clamp(Mathf.Max(pl.z + d.y, -28), -28, 28));
                if (Pile.I.CountAt(p.x, p.z) > 0) break;
            }
            float y = Pile.I.HeightAt(p.x, p.z);
            crate = Instantiate(cratePrefab, transform);
            crate.transform.localScale *= 1.4f;
            var beam = Vfx.Beam(crate.transform, new Color(2, .9f, .3f, .9f), 1, 9);
            Vfx.Confetti(new Vector3(p.x, y, p.z), 60, Vector3.up * 5, 2.5f, .07f, 2.5f, true);
            Vfx.Ring(new Vector3(p.x, y, p.z), Vfx.Gold, 5);
            var r0 = crate.transform.rotation;
            float life = evtLeft, t = 0;
            while (crate && !crateHeld && evt == "crate")
            {
                t += Time.deltaTime;
                float hop = Mathf.Abs(Mathf.Sin(t * 3.1f)) * .55f * Mathf.Clamp01(t * .6f + .4f),
                      sink = Mathf.Clamp01((t - life * .55f) / (life * .45f)) * 1.1f;
                crate.transform.position = new Vector3(
                    p.x, Mathf.Lerp(y - 1, Pile.I.HeightAt(p.x, p.z) + hop * (1 - sink) - sink, Mathf.Clamp01(t * 4)), p.z);
                crate.transform.rotation = Quaternion.Euler(Mathf.Sin(t * 6.2f) * 8, t * 40, Mathf.Cos(t * 6.2f) * 8) * r0;
                yield return null;
            }
            if (crate && !crateHeld)
            {
                Destroy(crate);
                Game.Say("And it's gone. Back into the pile with you.", 4);
            }
        }
        void PickCrate()
        {
            if (!crate || crateHeld) return;
            crateHeld = true;
            foreach (var b in crate.GetComponentsInChildren<Renderer>())
                if (b.name == "Beam") Destroy(b.gameObject);
            crate.transform.SetParent(Player.I.cam.transform, true);
            Sfx.Play("hug");
            Game.Say("Run! Get it to Gus!", 4);
        }
        void CrateTick()
        {
            if (!crateHeld || !crate) return;
            var t = crate.transform;
            t.localPosition = Vector3.Lerp(t.localPosition, new Vector3(0, -.95f, 1.15f), 1 - Mathf.Exp(-9 * Time.deltaTime));
            t.localRotation = Quaternion.Slerp(t.localRotation, Quaternion.Euler(0, 180, 0), 1 - Mathf.Exp(-6 * Time.deltaTime));
            if (Vector3.Distance(Player.I.transform.position, Shredder.I.transform.position) < 5.4f)
            {
                crateHeld = false;
                double c = Big(75);
                Game.I.Earn(c);
                Game.I.S.Inc("crate");
                Shredder.I.Chew(500000, true, true);
                Vfx.Jackpot(Shredder.I.mouth.position + Vector3.forward);
                Game.Big("JACKPOT!", "+" + Num.Money(c));
                Sfx.Play("jackpot");
                Destroy(crate);
                if (evt == "crate") EndEvent();
            }
        }

        // ---------------- deliveries ----------------
        IEnumerator Delivery(long amount)
        {
            delivering = true;
            deliveries++;
            Sfx.Play("siren");
            Game.Big("DELIVERY!", "He's topping up the vault. Stay out of the middle");
            Game.Say("Footsteps upstairs. The tycoon's making a deposit. Act like a bundle!", 7);
            yield return new WaitForSeconds(4);
            Sfx.Play("pour");
            long left = amount;
            const float dur = 17;
            float t = 0;
            Player.I.Shake(.8f);
            long step = amount / 120;
            float acc = 0;
            while (left > 0)
            {
                t += Time.deltaTime;
                acc += Time.deltaTime;
                float a = t * 1.3f;
                var c = new Vector3(Mathf.Cos(a) * 9 * Mathf.Min(1, t / 4), 0, Mathf.Sin(a) * 9 * Mathf.Min(1, t / 4));
                if (hatch) hatch.position = new Vector3(c.x, VaultLayout.CeilingY - .2f, c.z);
                float y = Pile.I.HeightAt(c.x, c.z);
                Fly.Send(new Vector3(c.x, VaultLayout.CeilingY, c.z), 1.6f, null,
                         new Vector3(c.x, y, c.z) + Random.insideUnitSphere * 2, 26, deliveries, false, .75f, .5f, 1.5f, 1.4f);
                if (acc > dur / 120)
                {
                    acc = 0;
                    long n = Math.Min(left, step);
                    Pile.I.Add(new Vector3(c.x, 0, c.z), 5, n);
                    left -= n;
                    Vfx.Dust(new Vector3(c.x, y, c.z), 5, new Color(.6f, .95f, .5f, .35f), 7, 2.2f, 1.5f);
                    if (Vector3.Distance(Player.I.transform.position, c) < 22) Player.I.Shake(.45f);
                }
                yield return null;
            }
            delivering = false;
            Game.I.S.Inc("delivery");
            Game.Say(deliveries == 1 ? "Three hundred million more. Rude."
                                     : "FIVE hundred million?! Fine. FINE. Gus, loosen your belt.",
                     7);
            Game.Notify("package", "VAULT RESTOCKED", "+" + Num.Full(amount) + " bundles");
            Game.I.Save();
        }

        void Update()
        {
            var g = Game.I;
            if (!g || !g.playing || Time.deltaTime <= 0) return;
            float dt = Time.deltaTime;
            var pl = Player.I;
            var eye = pl.cam.transform;
            // interaction focus
            focus = null;
            prompt = pl.riding ? "[JUMP] Let go" : null;
            float best = .80f;
            if (!pl.riding)
                foreach (var u in usables)
                {
                    if (!u.t || !u.t.gameObject.activeInHierarchy) continue;
                    var d = u.Pos - eye.position;
                    float m = d.magnitude;
                    if (m > u.range) continue;
                    float dot = Vector3.Dot(d / m, eye.forward) + (m < 1 ? .1f : 0);
                    if (dot <= best) continue;
                    var s = u.prompt();
                    if (s == null) continue;
                    best = dot;
                    focus = u;
                    prompt = s;
                }
            if (focus != null && In.Interact) focus.use();
            // bills
            billT -= dt;
            if (billT <= 0 && !g.cleared && Pile.I.Remaining > 1000)
            {
                billT = Random.Range(34f, 52f) / g.St.F(Stat.BoostRate);
                if (bills.Count < 4) SpawnBill();
            }
            for (int i = bills.Count - 1; i >= 0; i--)
            {
                var b = bills[i];
                b.life -= dt;
                b.p.y = Mathf.Lerp(b.p.y, Pile.I.HeightAt(b.p.x, b.p.z) + 1.25f, dt * 2);
                b.t.position = b.p + Vector3.up * Mathf.Sin(Time.time * 2 + i) * .14f;
                b.t.GetChild(0).Rotate(0, 90 * dt, 0, Space.World);
                if (Random.value < dt * 9) Vfx.Spark(b.t.position, 1, new Color(b.c.r, b.c.g, b.c.b) * .5f, .8f, .2f, 1);
                if (b.life < 3) b.t.localScale = Vector3.one * Mathf.Clamp01(b.life / 3);
                if (b.life <= 0) Remove(b);
            }
            // events
            if (evt != null)
            {
                evtLeft -= dt;
                if (evtLeft <= 0 && !(evt == "crate" && crateHeld)) EndEvent();
            }
            else
            {
                eventT -= dt;
                if (eventT <= 0 && !delivering && !g.cleared && Pile.I.Remaining > 2e6)
                {
                    eventT = Random.Range(210f, 300f) / g.St.F(Stat.EventRate);
                    float r = Random.value;
                    StartEvent(r < .36f ? "gold" : r < .66f ? "sale" : "crate");
                }
            }
            CrateTick();
            double frac = Pile.I.Remaining / (double)VaultLayout.TotalBundles;
            if (!delivering && g.playing && !g.cleared)
            {
                if (deliveries == 0 && frac < .55)
                    StartCoroutine(Delivery(300_000_000));
                else if (deliveries == 1 && frac < .25)
                    StartCoroutine(Delivery(500_000_000));
            }
            // buried treasure surfaces as you dig
            if (Time.frameCount % 6 == 0)
            {
                Surface(notes);
                Surface(relics);
                foreach (var c in chests)
                {
                    bool ex = Pile.I.HeightAt(c.p.x, c.p.z) < c.p.y + 1.1f;
                    if (c.go.activeSelf != ex) c.go.SetActive(ex);
                }
                int lv = Math.Max(g.hand.count > 0 ? g.hand.denom : 0, g.bag.count > 0 ? g.bag.denom : 0);
                if (lv > seenLevel)
                {
                    seenLevel = lv;
                    Game.Big("NEW AREA: " + LevelName[lv], $"Bundles down here are worth {Pile.DenomValue[lv]:0}x");
                    Sfx.Play("area");
                    Talk.Floor(lv);
                    Vfx.Ring(pl.transform.position, Vfx.Mint, 12, 1.2f);
                    Game.Dirty();
                }
            }
            if (g.St.Has(Stat.UPump))
            {
                if (pump && !pump.gameObject.activeSelf) pump.gameObject.SetActive(true);
                pumpT += dt * g.Mult("warp");
                if (pumpT > g.St.F(Stat.PumpCd) && g.bag.count > g.BagCap * .25)
                {
                    pumpT = 0;
                    Sfx.Play("pump");
                    Fly.Send(eye.position + Vector3.down * .4f, .3f, null, eye.position + Vector3.up * 9, 50, g.bag.denom,
                             g.bag.gold, .7f, .2f);
                    Tools.I.DumpBag(1, false);
                    Game.Notify("pipe", "SIPHONED", "Your bag went straight to Gus");
                }
            }
            // last-bundle finder
            bool fin = Pile.I.Remaining > 0 && Pile.I.Remaining < 60000 && !g.cleared;
            if (fin)
            {
                if (!finder)
                {
                    finder = new GameObject("Finder");
                    Vfx.Beam(finder.transform, new Color(.5f, 2f, .8f, 1), .7f, 14);
                }
                if (Time.frameCount % 15 == 0 && Pile.I.FindMoney(pl.transform.position, out var at, 1))
                    finder.transform.position = at;
            }
            else if (finder)
                Destroy(finder);
            if (g.playing && !g.cleared && Pile.I.Remaining == 0 && TotalLeft == 0)
            {
                g.cleared = true;
                g.S.Inc("cleared");
                if (g.S.played < 10800) g.S.Max("clearedfast", 1);
                Director.I.Ending();
            }
        }
        void Surface(List<Buried> l)
        {
            foreach (var b in l)
            {
                if (b.got) continue;
                float h = Pile.I.HeightAt(b.p.x, b.p.z);
                if (!b.seen && h <= b.p.y) b.seen = true;
                if (b.seen != b.go.activeSelf) b.go.SetActive(b.seen);
                if (b.seen)
                {
                    b.p.y = Mathf.Min(b.p.y, h);
                    b.t.position = new Vector3(b.p.x, h + .22f + Mathf.Sin(Time.time * 2 + b.idx) * .04f, b.p.z);
                    b.t.rotation = Quaternion.Euler(0, Time.time * 40 + b.idx * 50, 0);
                }
            }
        }

        // ---------------- save ----------------
        [Serializable]
        class Sv
        {
            public int held, deliveries, level, task;
            public List<int> notes = new List<int>(), chests = new List<int>();
            public float evT;
        }
        public string Export()
        {
            var s = new Sv { held = notesHeld, deliveries = deliveries, level = seenLevel,
                             task = Director.I ? Director.I.task : 0, evT = eventT };
            foreach (var n in notes)
                if (n.got) s.notes.Add(n.idx);
            foreach (var c in chests)
                if (c.got) s.chests.Add(c.idx);
            return JsonUtility.ToJson(s);
        }
        public void Import(string j)
        {
            if (string.IsNullOrEmpty(j)) return;
            var s = JsonUtility.FromJson<Sv>(j);
            notesHeld = s.held;
            deliveries = s.deliveries;
            seenLevel = s.level;
            eventT = Mathf.Max(60, s.evT);
            if (Director.I) Director.I.task = s.task;
            foreach (var i in s.notes)
            {
                notes[i].got = true;
                notes[i].go.SetActive(false);
            }
            foreach (var i in s.chests)
            {
                chests[i].got = true;
                foreach (var t in chests[i].t.GetComponentsInChildren<Transform>(true))
                    if (t.name == "Lid")
                        t.localRotation =
                            Quaternion.AngleAxis(-105, t.parent.InverseTransformDirection(chests[i].t.right)) * t.localRotation;
            }
            for (int i = 0; i < 9; i++)
                if (Game.I.S.relics.Contains(Content.Relics[i].id))
                {
                    relics[i].got = true;
                    relics[i].go.SetActive(false);
                    ShowRelic(i);
                }
        }
    }
}
