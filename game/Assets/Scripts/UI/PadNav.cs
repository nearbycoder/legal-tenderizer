using System.Linq;
using System.Runtime.CompilerServices;
using UnityEngine;
using UnityEngine.UIElements;

namespace LT
{
    /// Moving around any menu with a controller or the arrow keys. A ring glides to whatever is selected and a line at the bottom
    /// names the buttons.
    public partial class Ui
    {
        VisualElement at, ring, hints;
        Rect ringAt;
        string hintsFor;
        readonly ConditionalWeakTable<VisualElement, VisualElement> places =
            new ConditionalWeakTable<VisualElement, VisualElement>();
        static bool Usable(VisualElement e) => e.resolvedStyle.display != DisplayStyle.None
                                               && e.resolvedStyle.visibility == Visibility.Visible && e.worldBound.width > 0;

        void Focus(VisualElement e)
        {
            at?.RemoveFromClassList("focus");
            at = e;
            if (e == null) return;
            e.AddToClassList("focus");
            for (var p = e.parent; p != null; p = p.parent)
                if (p is ScrollView v)
                {
                    v.ScrollTo(e);
                    break;
                }
            (e.userData as Nav)?.hover?.Invoke();
        }
        VisualElement First()
        {
            VisualElement first = null, on = null, keep = null;
            layer.Query(null, "nav")
                .ForEach(e =>
                         {
                             if (!Usable(e)) return;
                             if (lastName != null && e.name == lastName) keep = e;
                             if (e.ClassListContains("first")) on ??= e;
                             first ??= e;
                         });
            return keep ?? on ?? first;
        }
        /// The button a push in this direction moves to.
        VisualElement Toward(VisualElement from, Vector2Int d)
        {
            Vector2 c = from.worldBound.center, dir = new Vector2(d.x, -d.y);
            VisualElement best = null;
            float score = 1e9f;
            layer.Query(null, "nav")
                .ForEach(e =>
                         {
                             if (e == from || !Usable(e)) return;
                             var r = e.worldBound;
                             // the nearest edge counts, so wide buttons are easy to reach from any column
                             var q = new Vector2(Mathf.Clamp(c.x, r.xMin, r.xMax), Mathf.Clamp(c.y, r.yMin, r.yMax));
                             var v = (d.x != 0 ? new Vector2(r.center.x, q.y) : new Vector2(q.x, r.center.y)) - c;
                             float ahead = Vector2.Dot(v, dir), side = Mathf.Abs(Vector2.Dot(v, new Vector2(dir.y, dir.x)));
                             if (ahead < 6) return;
                             float k = ahead + side * 2.6f;
                             if (k < score)
                             {
                                 score = k;
                                 best = e;
                             }
                         });
            return best;
        }
        /// For the controller test: how many buttons this screen has, and the ones that no series of pushes can reach.
        public (int all, System.Collections.Generic.List<string> lost) Audit()
        {
            var left = new System.Collections.Generic.HashSet<VisualElement>();
            layer.Query(null, "nav")
                .ForEach(e =>
                         {
                             if (Usable(e)) left.Add(e);
                         });
            int all = left.Count;
            var go = new System.Collections.Generic.Queue<VisualElement>();
            var first = First();
            if (first != null)
            {
                go.Enqueue(first);
                left.Remove(first);
            }
            while (go.Count > 0)
            {
                var e = go.Dequeue();
                foreach (var d in new[] { Vector2Int.up, Vector2Int.down, Vector2Int.left, Vector2Int.right })
                    if ((d.x == 0 || (e.userData as Nav)?.adjust == null) && Toward(e, d) is VisualElement n && left.Remove(n))
                        go.Enqueue(n);
            }
            var lost = new System.Collections.Generic.List<string>();
            foreach (var e in left) lost.Add((e.name ?? "") + ":" + (e.Q<Label>()?.text ?? e.GetClasses().FirstOrDefault()));
            return (all, lost);
        }
        public string Selected => at == null ? "nothing" : (at.name ?? "") + ":" + (at.Q<Label>()?.text ?? "");
        /// Screens rebuild themselves when they change, so the selection is remembered by name.
        string lastName;

        void Navigate()
        {
            bool pad = In.PadOrKeys && screen != null;
            if (!pad)
            {
                if (at != null) Focus(null);
                Ring();
                return;
            }
            if (at != null && (at.panel == null || !layer.Contains(at)))
            {
                at = null;
            }
            if (at == null)
            {
                Focus(First());
                Ring();
                if (at != null && (!In.ByKeys || !In.Submit)) return;
            }
            var nav = at?.userData as Nav;
            var d = In.Nav;
            // pages that are only for reading scroll instead
            if (at == null)
            {
                if (d.y != 0 && layer.Q<ScrollView>() is ScrollView page) page.scrollOffset -= new Vector2(0, d.y * 160);
            }
            else if (d.x != 0 && nav?.adjust != null)
                nav.adjust(d.x);
            else if (d != Vector2Int.zero && Toward(at, d) is VisualElement to)
            {
                Focus(to);
                lastName = to.name;
                Sfx.Play("hover", .35f);
            }
            if (Mathf.Abs(In.Reel) > .2f && layer.Q<ScrollView>() is ScrollView sv)
                sv.scrollOffset -= new Vector2(0, In.Reel * 1500 * Time.unscaledDeltaTime);
            if (In.Submit)
                nav?.act?.Invoke();
            else if (In.Many)
                nav?.many?.Invoke();
            else if (In.All && allAction != null)
                allAction();
            else if (In.Back)
                Back();
            else if (In.Page != 0)
                Page(In.Page);
            else if (In.Category != 0)
                Category(In.Category);
            Ring();
        }
        void Ring()
        {
            if (ring == null) ring = root.E("ring");
            bool on = In.PadOrKeys && at != null && at.panel != null && Usable(at);
            float dt = Time.unscaledDeltaTime, o = Mathf.MoveTowards(ring.style.opacity.value, on ? 1 : 0, dt * 9);
            ring.style.opacity = o;
            if (!on) return;
            var r = root.WorldToLocal(at.worldBound);
            float k = ringAt.width < 1 || o < .2f ? 1 : 1 - Mathf.Exp(-dt * 26),
                  m = (at.ClassListContains("set") ? 0 : 7) + Mathf.Sin(Time.unscaledTime * 5) * 1.2f;
            ringAt = new Rect(Vector2.Lerp(ringAt.position, r.position, k), Vector2.Lerp(ringAt.size, r.size, k));
            ring.style.left = ringAt.x - m;
            ring.style.top = ringAt.y - m;
            ring.style.width = ringAt.width + m * 2;
            ring.style.height = ringAt.height + m * 2;
        }
        /// The line at the bottom that says which controller button does what on this screen.
        void Hints()
        {
            hints ??= root.E("hints");
            string k = In.Device == Device.Pad ? screen : null;
            if (k == hintsFor) return;
            hintsFor = k;
            hints.Clear();
            hints.Show(k != null);
            if (k == null) return;
            void H(string b, string t)
            {
                hints.L(In.PadSay(b), "pic");
                hints.L(t, "h");
            }
            bool shop = k == "shop", kn = k == "knacks";
            if (k == "ledger")
                H("[SCROLL]", "Scroll");
            else
                H("[OK]", shop ? "Buy" : kn ? "Learn" : "Select");
            if (shop || kn) H("[MANY]", shop ? "Buy max" : "Learn max");
            if (shop) H("[ALL]", "Buy everything");
            if (shop || kn || k == "ledger")
            {
                H("[CAT]", "Category");
                H("[PAGE]", "Page");
            }
            if (k == "settings") H("[ADJUST]", "Change");
            if (k != "menu" && k != "credits") H("[BACK]", k == "pause" ? "Resume" : "Back");
            ring?.BringToFront();
            hints.BringToFront();
            flash.BringToFront();
        }
    }
}
