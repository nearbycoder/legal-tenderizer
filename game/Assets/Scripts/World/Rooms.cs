using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace LT
{
    /// The bank is built from over a thousand small repeated pieces. Drawing them one at a time is slow on any machine,
    /// so when the game loads, pieces that share a material and sit near each other are merged into one mesh.
    [DefaultExecutionOrder(-300)]
    public class Rooms : MonoBehaviour
    {
        const float Cell = 32;

        struct Key
        {
            public Material material;
            public Vector3Int cell;
            public ShadowCastingMode shadows;
        }

        void Awake()
        {
            var groups = new Dictionary<Key, List<CombineInstance>>();
            foreach (var r in GetComponentsInChildren<MeshRenderer>())
            {
                var mesh = r.TryGetComponent<MeshFilter>(out var f) ? f.sharedMesh : null;
                if (!r.enabled || !mesh || !mesh.isReadable || r.sharedMaterials.Length != mesh.subMeshCount) continue;
                if (System.Array.Exists(r.sharedMaterials, m => !m || m.renderQueue >= (int)RenderQueue.Transparent)) continue;

                var c = r.bounds.center;
                // split by height too, so looking across the hall does not draw the pit
                var cell = new Vector3Int(Mathf.FloorToInt(c.x / Cell),
                                          c.y < -.2f ? 0
                                          : c.y < 9  ? 1
                                                     : 2,
                                          Mathf.FloorToInt(c.z / Cell));
                for (int i = 0; i < mesh.subMeshCount; i++)
                {
                    var key = new Key { material = r.sharedMaterials[i], cell = cell, shadows = r.shadowCastingMode };
                    if (!groups.TryGetValue(key, out var list)) groups[key] = list = new List<CombineInstance>();
                    list.Add(new CombineInstance { mesh = mesh, subMeshIndex = i, transform = r.localToWorldMatrix });
                }
                r.enabled = false;
            }
            foreach (var g in groups)
            {
                var mesh = new Mesh { name = g.Key.material.name, indexFormat = IndexFormat.UInt32 };
                mesh.CombineMeshes(g.Value.ToArray(), true, true, false);
                mesh.uv = null;
                mesh.UploadMeshData(true);
                var o = new GameObject(mesh.name);
                o.transform.SetParent(transform, false);
                o.AddComponent<MeshFilter>().sharedMesh = mesh;
                var r = o.AddComponent<MeshRenderer>();
                r.sharedMaterial = g.Key.material;
                r.shadowCastingMode = g.Key.shadows;
                r.motionVectorGenerationMode = MotionVectorGenerationMode.Camera;
            }
        }
    }
}
