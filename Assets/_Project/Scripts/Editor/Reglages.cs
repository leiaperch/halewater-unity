using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace Halewater.Edition
{
    /// <summary>Pipeline URP, qualité unique et identité de l'application. Rejouable : les assets existants sont mis à jour.</summary>
    public static class Reglages
    {
        const string Dossier = "Assets/_Project/Reglages";
        const string CheminPipeline = Dossier + "/Halewater_URP.asset";
        const string CheminRendu = Dossier + "/Halewater_Rendu.asset";
        public const float EchelleDepart = 1f;
        const float NetteteFsr = 0.15f;

        public static void Appliquer()
        {
            UniversalRenderPipelineAsset pipeline = Pipeline();
            GraphicsSettings.defaultRenderPipeline = pipeline;
            for (int i = QualitySettings.names.Length - 1; i >= 0; i--)
            {
                QualitySettings.SetQualityLevel(i, false);
                QualitySettings.renderPipeline = pipeline;
                QualitySettings.vSyncCount = 1;
                QualitySettings.skinWeights = SkinWeights.TwoBones;
                QualitySettings.lodBias = 1.5f;
            }
            PlayerSettings.companyName = "Altaxia";
            PlayerSettings.productName = "Halewater";
            PlayerSettings.colorSpace = ColorSpace.Linear;
            PlayerSettings.defaultScreenWidth = 1920;
            PlayerSettings.defaultScreenHeight = 1080;
            PlayerSettings.fullScreenMode = FullScreenMode.FullScreenWindow;
            PlayerSettings.resizableWindow = true;
            PlayerSettings.runInBackground = true;
            PlayerSettings.enableFrameTimingStats = true;
            PlayerSettings.SplashScreen.show = false;
            EntreesNouvelles();
            AssetDatabase.SaveAssets();
            Debug.Log("[Halewater] Réglages appliqués, pipeline " + GraphicsSettings.currentRenderPipeline);
        }

        static UniversalRenderPipelineAsset Pipeline()
        {
            var rendu = AssetDatabase.LoadAssetAtPath<UniversalRendererData>(CheminRendu);
            if (rendu == null)
            {
                rendu = ScriptableObject.CreateInstance<UniversalRendererData>();
                AssetDatabase.CreateAsset(rendu, CheminRendu);
                ResourceReloader.ReloadAllNullIn(rendu, UniversalRenderPipelineAsset.packagePath);
                rendu.postProcessData = AssetDatabase.LoadAssetAtPath<PostProcessData>("Packages/com.unity.render-pipelines.universal/Runtime/Data/PostProcessData.asset");
            }
            rendu.renderingMode = RenderingMode.Forward;
            rendu.copyDepthMode = CopyDepthMode.AfterOpaques;
            Peindre(rendu);
            EditorUtility.SetDirty(rendu);

            var pipeline = AssetDatabase.LoadAssetAtPath<UniversalRenderPipelineAsset>(CheminPipeline);
            if (pipeline == null)
            {
                pipeline = UniversalRenderPipelineAsset.Create(rendu);
                AssetDatabase.CreateAsset(pipeline, CheminPipeline);
            }
            pipeline.supportsHDR = true;
            pipeline.msaaSampleCount = 4;
            pipeline.renderScale = EchelleDepart;
            pipeline.upscalingFilter = UpscalingFilterSelection.FSR;
            pipeline.supportsCameraDepthTexture = true;
            pipeline.supportsCameraOpaqueTexture = true;
            pipeline.shadowDistance = 60f;
            pipeline.shadowCascadeCount = 3;
            pipeline.cascade3Split = new Vector2(0.12f, 0.38f);
            pipeline.maxAdditionalLightsCount = 4;
            var so = new SerializedObject(pipeline);
            // FSR accentue les contours meme a l'echelle 1 ; sa valeur par defaut (0.92) cerne chaque pierre.
            Ecrire(so, "m_FsrOverrideSharpness", 1);
            so.FindProperty("m_FsrSharpness").floatValue = NetteteFsr;
            Ecrire(so, "m_MainLightShadowmapResolution", 2048);
            Ecrire(so, "m_AdditionalLightsRenderingMode", (int)LightRenderingMode.PerPixel);
            Ecrire(so, "m_AdditionalLightShadowsSupported", 1);
            Ecrire(so, "m_AdditionalLightsShadowmapResolution", 1024);
            Ecrire(so, "m_SoftShadowsSupported", 1);
            Ecrire(so, "m_SoftShadowQuality", (int)SoftShadowQuality.High);
            Ecrire(so, "m_SupportsLightLayers", 1);
            so.ApplyModifiedPropertiesWithoutUndo();
            EditorUtility.SetDirty(pipeline);
            return pipeline;
        }

        /// <summary>Accroche la passe de peinture au rendu, une seule fois.</summary>
        static void Peindre(UniversalRendererData rendu)
        {
            if (!rendu.TryGetRendererFeature(out Peinture passe))
            {
                passe = ScriptableObject.CreateInstance<Peinture>();
                passe.name = "Peinture";
                AssetDatabase.AddObjectToAsset(passe, rendu);
                AssetDatabase.TryGetGUIDAndLocalFileIdentifier(passe, out _, out long numero);
                var so = new SerializedObject(rendu);
                SerializedProperty liste = so.FindProperty("m_RendererFeatures"), carte = so.FindProperty("m_RendererFeatureMap");
                int rang = liste.arraySize;
                liste.arraySize++; liste.GetArrayElementAtIndex(rang).objectReferenceValue = passe;
                carte.arraySize++; carte.GetArrayElementAtIndex(rang).longValue = numero;
                so.ApplyModifiedPropertiesWithoutUndo();
            }
            passe.Nuanceur = Shader.Find("Hidden/Halewater/Peinture");
            if (passe.Nuanceur == null) throw new System.InvalidOperationException("Shader de peinture introuvable.");
            EditorUtility.SetDirty(passe);
        }

        static void Ecrire(SerializedObject so, string champ, int valeur)
        {
            SerializedProperty p = so.FindProperty(champ);
            if (p == null) { Debug.LogError("[Halewater] Champ URP absent : " + champ); return; }
            if (p.propertyType == SerializedPropertyType.Boolean) p.boolValue = valeur != 0;
            else p.intValue = valeur;
        }

        /// <summary>1 = nouveau système d'entrées seul.</summary>
        static void EntreesNouvelles()
        {
            var so = new SerializedObject(AssetDatabase.LoadAllAssetsAtPath("ProjectSettings/ProjectSettings.asset")[0]);
            SerializedProperty p = so.FindProperty("activeInputHandler");
            if (p.intValue == 1) return;
            p.intValue = 1;
            so.ApplyModifiedPropertiesWithoutUndo();
        }
    }
}
