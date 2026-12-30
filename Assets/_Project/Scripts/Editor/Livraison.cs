using System;
using System.IO;
using UnityEditor;
using UnityEditor.Build.Reporting;
using UnityEngine;

namespace Halewater.Edition
{
    /// <summary>Construit l'application Windows dans Build.</summary>
    public static class Livraison
    {
        static readonly string[] Scenes = { "Rue", "Forge", "Maison", "Recensement", "Herboristerie", "Taverne", "Chapelle", "Thermes" };

        public static void Livrer()
        {
            string[] chemins = Array.ConvertAll(Scenes, s => "Assets/_Project/Scenes/" + s + ".unity");
            EditorBuildSettings.scenes = Array.ConvertAll(chemins, c => new EditorBuildSettingsScene(c, true));
            (PlayerSettings.companyName, PlayerSettings.productName, PlayerSettings.runInBackground) = ("Altaxia", "Halewater", true);
            (PlayerSettings.defaultIsNativeResolution, PlayerSettings.fullScreenMode) = (true, FullScreenMode.FullScreenWindow);
            string essai = Environment.GetEnvironmentVariable("HAL_APP_ESSAI");
            string sortie = Path.GetFullPath(string.IsNullOrEmpty(essai) ? Path.Combine(Application.dataPath, "../Build/Halewater.exe") : Path.Combine(essai, "Halewater.exe"));
            Directory.CreateDirectory(Path.GetDirectoryName(sortie));
            BuildReport r = BuildPipeline.BuildPlayer(new BuildPlayerOptions { scenes = chemins, locationPathName = sortie, target = BuildTarget.StandaloneWindows64 });
            Debug.Log("[Halewater] Application : " + r.summary.result + ", " + r.summary.totalErrors + " erreurs, " + r.summary.totalSize / 1048576 + " Mo");
            if (r.summary.result != BuildResult.Succeeded) throw new InvalidOperationException("Application non construite");
        }
    }
}
