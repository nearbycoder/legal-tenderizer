using System;
using System.IO;
using System.Linq;
using System.Reflection;
using UnityEditor;
using UnityEditor.Build;
using UnityEditor.Build.Reporting;
using UnityEngine;

namespace LT.EditorTools
{
    /// Builds the game for every platform. From the command line:
    /// Unity -batchmode -quit -projectPath game -executeMethod LT.EditorTools.Builder.Mac   (or Windows, Linux, Web)
    public static class Builder
    {
        const string Scene = "Assets/Scenes/Game.unity";

        /// Rebuilds the scene from code first, then the Mac app.
        public static void Cli()
        {
            SceneBuilder.BuildGame();
            Mac();
        }

        [MenuItem("Legal Tenderizer/Build/Mac")]
        public static void Mac() => Player(BuildTarget.StandaloneOSX, "LegalTenderizer.app");
        [MenuItem("Legal Tenderizer/Build/Windows")]
        public static void Windows() => Player(BuildTarget.StandaloneWindows64, "Windows/Legal Tenderizer.exe");
        [MenuItem("Legal Tenderizer/Build/Linux")]
        public static void Linux() => Player(BuildTarget.StandaloneLinux64, "Linux/LegalTenderizer.x86_64");

        [MenuItem("Legal Tenderizer/Build/Web")]
        public static void Web()
        {
            PlayerSettings.WebGL.template = "PROJECT:LegalTenderizer";
            PlayerSettings.WebGL.compressionFormat = WebGLCompressionFormat.Gzip;
            PlayerSettings.WebGL.decompressionFallback = true; // plain file hosts such as GitHub Pages send no headers for it
            PlayerSettings.WebGL.threadsSupport = false;
            PlayerSettings.WebGL.dataCaching = true;
            PlayerSettings.WebGL.initialMemorySize = 256;
            PlayerSettings.WebGL.powerPreference = WebGLPowerPreference.HighPerformance;
            Player(BuildTarget.WebGL, "Web");
        }

        static void Player(BuildTarget target, string name)
        {
            ProjectSetup.Identity();
            AlwaysInclude("LT/Beam", "LT/Particle", "Hidden/LT/Over", "LT/Prop", "LT/Bundle", "LT/Glass",
                          "Hidden/Universal Render Pipeline/BokehDepthOfField",
                          "Hidden/Universal Render Pipeline/GaussianDepthOfField");
            var group = BuildPipeline.GetBuildTargetGroup(target);
            if (group == BuildTargetGroup.Standalone)
                PlayerSettings.SetScriptingBackend(NamedBuildTarget.Standalone, ScriptingImplementation.Mono2x);
            // Joining the scenery into big meshes saves little on a modern card and makes the download far larger.
            typeof(PlayerSettings)
                .GetMethod("SetBatchingForPlatform", BindingFlags.Static | BindingFlags.NonPublic)
                ?.Invoke(null, new object[] { target, 0, 0 });
            AssetDatabase.SaveAssets();

            string path = Path.Combine(Environment.GetEnvironmentVariable("LT_OUT") ??
                                           Path.GetFullPath(Path.Combine(Application.dataPath, "../../Builds")),
                                       name);
            Directory.CreateDirectory(Path.GetDirectoryName(path));
            var r = BuildPipeline.BuildPlayer(new BuildPlayerOptions { scenes = new[] { Scene }, locationPathName = path,
                                                                       target = target, targetGroup = group });
            Debug.Log(
                $"LT BUILD {target} {r.summary.result} {r.summary.totalSize / 1000000}MB errors {r.summary.totalErrors} time {r.summary.totalTime}");
            if (r.summary.result != BuildResult.Succeeded && Application.isBatchMode) EditorApplication.Exit(3);
        }

        /// These are only ever found by name while the game runs, so Unity can't tell they are needed.
        static void AlwaysInclude(params string[] names)
        {
            var so = new SerializedObject(AssetDatabase.LoadAllAssetsAtPath("ProjectSettings/GraphicsSettings.asset")[0]);
            var list = so.FindProperty("m_AlwaysIncludedShaders");
            foreach (var sh in names.Select(Shader.Find).Where(s => s))
            {
                if (Enumerable.Range(0, list.arraySize).Any(i => list.GetArrayElementAtIndex(i).objectReferenceValue == sh))
                    continue;
                list.InsertArrayElementAtIndex(list.arraySize);
                list.GetArrayElementAtIndex(list.arraySize - 1).objectReferenceValue = sh;
            }
            so.ApplyModifiedPropertiesWithoutUndo();
        }
    }
}
