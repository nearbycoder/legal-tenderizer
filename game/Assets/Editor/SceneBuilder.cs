using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace LT.EditorTools
{
    public static partial class SceneBuilder
    {
        static Mesh FindMesh(string fbx, string name)
        {
            foreach (var o in AssetDatabase.LoadAllAssetsAtPath(fbx))
                if (o is Mesh m && m.name == name) return m;
            Debug.LogError($"mesh {name} missing in {fbx}");
            return null;
        }
        public static Material Mat(string path, string shader, System.Action<Material> init = null)
        {
            var m = AssetDatabase.LoadAssetAtPath<Material>(path);
            if (!m)
            {
                m = new Material(Shader.Find(shader));
                AssetDatabase.CreateAsset(m, path);
            }
            m.shader = Shader.Find(shader);
            init?.Invoke(m);
            EditorUtility.SetDirty(m);
            return m;
        }
    }
}
