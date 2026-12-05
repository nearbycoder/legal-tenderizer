using System.Collections.Generic;
using UnityEngine;

namespace LT
{
    /// Turns the loose parts of a character model around the character's own axes, whichever way Blender left them facing.
    public class Puppet
    {
        class Part
        {
            public Transform t;
            public Vector3 place, size;
            public Quaternion rest, axes;
        }
        readonly Dictionary<string, Part> parts = new Dictionary<string, Part>();
        readonly Transform root;

        /// Parts named in `face` are attached to the head first, so they move with it.
        public Puppet(Transform root, string head = null, params string[] face)
        {
            this.root = root;
            foreach (var t in root.GetComponentsInChildren<Transform>()) parts[t.name] = new Part { t = t };
            if (head != null && parts.TryGetValue(head, out var h))
                foreach (var f in face)
                    if (parts.TryGetValue(f, out var p)) p.t.SetParent(h.t, true);
            foreach (var p in parts.Values)
            {
                p.place = p.t.localPosition;
                p.size = p.t.localScale;
                p.rest = p.t.localRotation;
                p.axes = Quaternion.Inverse(p.t.rotation) * root.rotation;
            }
        }
        public bool Has(string n) => parts.ContainsKey(n);
        public Transform this[string n] => parts.TryGetValue(n, out var p) ? p.t : null;

        /// Degrees: x nods forward, y turns to the character's right, z leans to its left.
        public void Turn(string n, float x, float y = 0, float z = 0)
        {
            if (parts.TryGetValue(n, out var p))
                p.t.localRotation = p.rest * (p.axes * Quaternion.Euler(x, y, z) * Quaternion.Inverse(p.axes));
        }
        public void Scale(string n, float k)
        {
            if (parts.TryGetValue(n, out var p)) p.t.localScale = p.size * k;
        }
        /// Metres, along the character's right, up and forward.
        public void Shift(string n, float x, float y, float z = 0)
        {
            if (parts.TryGetValue(n, out var p))
                p.t.localPosition = p.place + p.t.parent.InverseTransformVector(root.TransformVector(new Vector3(x, y, z)));
        }
    }

    /// Blinking at human intervals, with the odd double blink.
    public class Blink
    {
        float next = 1.5f, shut;
        bool twice;
        public float Tick(float dt)
        {
            next -= dt;
            if (next < 0)
            {
                shut = 1;
                twice = !twice && Random.value < .22f;
                next = twice ? .26f : Random.Range(1.8f, 5.2f);
            }
            shut = Mathf.MoveTowards(shut, 0, dt * 6.5f);
            return Mathf.Sin(shut * Mathf.PI);
        }
    }
}
