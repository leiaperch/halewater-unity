using System;
using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace Halewater.Edition
{
    /// <summary>Monte la rue de la forge : décor cuit, soleil couchant, ciel, brume, flammes, vapeurs, joueur et cliché des reflets.</summary>
    public static class Rue
    {
        public const string Scene = "Assets/_Project/Scenes/Rue.unity";
        internal const string Decor = "Assets/_Project/Art/Decor/";
        static string _formes;
        const int Cote = 256;
        static readonly HashSet<string> Solides = new HashSet<string> { "joint", "terre", "enduit", "moellon", "porte", "pierre claire", "dalle", "brique", "chene", "bois gris" };

        [Serializable] internal sealed class Reglage { public float tour, leve, force; public float[] brume, soleil, couleur; }
        [Serializable] internal sealed class Point { public float x, y, z, force; public int flamme; public Vector3 V => new Vector3(x, y, z); }
        [Serializable] internal sealed class Reperes { public Point[] feux, fumees, bougies; }

        public static void Monter()
        {
            Reglages.Appliquer();
            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            Dictionary<string, Material> matieres = Matieres.Toutes();
            var reperes = JsonUtility.FromJson<Reperes>(File.ReadAllText(Decor + "reperes.json"));
            foreach (string f in new[] { "sol", "rue", "objets", "loin" }) Poser(f, matieres);
            Ambiance a = Lumiere(reperes);
            Formes("effets");
            Effets(reperes);
            Camera yeux = Marcheur(new Vector3(-1.5f, 0.1f, -5.2f), 0f);
            Image("Image", 0.55f);
            Directory.CreateDirectory("Assets/_Project/Scenes");
            for (int k = 0; k < 2; k++) a.Rue = Photographier("rue_reflets", a.Centre, "_HRue");
            Ranger(scene, a, Scene);
            Debug.Log("[Halewater] Rue montée, " + yeux.name);
        }

        internal static void Ranger(UnityEngine.SceneManagement.Scene scene, Ambiance a, string chemin)
        {
            a.Poser();
            EditorUtility.SetDirty(a);
            EditorSceneManager.SaveScene(scene, chemin);
            var scenes = new List<EditorBuildSettingsScene>(EditorBuildSettings.scenes);
            if (!scenes.Exists(s => s.path == chemin)) scenes.Add(new EditorBuildSettingsScene(chemin, true));
            EditorBuildSettings.scenes = scenes.ToArray();
            AssetDatabase.SaveAssets();
        }

        /// <summary>Soleil couchant, ciel photographié et réglages communs à la rue et aux intérieurs.</summary>
        internal static Ambiance Lumiere(Reperes reperes)
        {
            var ciel = JsonUtility.FromJson<Reglage>(File.ReadAllText(Decor + "ciel.json"));
            var soleil = new GameObject("Soleil", typeof(Light)).GetComponent<Light>();
            soleil.type = LightType.Directional;
            soleil.transform.rotation = Quaternion.LookRotation(-new Vector3(ciel.soleil[0], ciel.soleil[2], ciel.soleil[1]));
            soleil.color = new Color(ciel.couleur[0], ciel.couleur[1], ciel.couleur[2]).gamma;
            soleil.intensity = ciel.force;
            soleil.shadows = LightShadows.Soft;
            soleil.shadowBias = 0.4f;
            soleil.shadowNormalBias = 0.35f;
            soleil.gameObject.AddComponent<UniversalAdditionalLightData>().usePipelineSettings = false;
            RenderSettings.sun = soleil;

            Material voute = Matieres.Prendre("ciel", "Halewater/Ciel");
            voute.SetTexture("_Photo", AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/_Project/Art/Ciel/couchant.hdr"));
            voute.SetFloat("_Tour", ciel.tour);
            voute.SetFloat("_Leve", ciel.leve);
            RenderSettings.skybox = voute;
            RenderSettings.ambientMode = AmbientMode.Flat;
            RenderSettings.ambientLight = Color.black;
            RenderSettings.defaultReflectionMode = DefaultReflectionMode.Custom;

            var a = new GameObject("Ambiance", typeof(Ambiance)).GetComponent<Ambiance>();
            a.Soleil = soleil;
            a.Brume = new Color(ciel.brume[0], ciel.brume[1], ciel.brume[2]) * 0.62f;
            a.BrumeSoleil = new Color(3.1f, 1.75f, 0.85f);
            a.Feux = Array.ConvertAll(reperes.feux, q => new Vector4(q.x, q.y, q.z, q.force));
            (a.Centre, a.Mini, a.Maxi) = (new Vector3(1f, 1.7f, -4.2f), new Vector3(-14f, 0f, -6.4f), new Vector3(10.7f, 6.5f, -2.1f));
            a.Jour = new Color(3.7f, 3.72f, 3.85f);
            a.ForceLampes = 2.4f;
            a.Bruit = AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/_Project/Art/Textures/bruit_mask.png");
            a.Poser();
            return a;
        }

        internal static void Poser(string fichier, Dictionary<string, Material> matieres, Predicate<string> cache = null, bool piece = false)
        {
            var modele = AssetDatabase.LoadAssetAtPath<GameObject>(Decor + fichier + ".vmsh");
            var o = (GameObject)PrefabUtility.InstantiatePrefab(modele);
            foreach (MeshRenderer r in o.GetComponentsInChildren<MeshRenderer>())
            {
                string m = r.name.Substring(r.name.IndexOf('|') + 1);
                if (!matieres.TryGetValue(m, out Material matiere)) throw new InvalidOperationException("Matière sans recette : " + m);
                r.sharedMaterial = matiere;
                bool leger = m == "flaque" || m == "eau seau" || m == "eau thermale" || m == "filet" || m == "verre" || m == "lueur" || m == "braise" || r.name.StartsWith("Collines") || r.name.StartsWith("Terrain");
                r.shadowCastingMode = leger ? ShadowCastingMode.Off : ShadowCastingMode.On;
                if (cache != null && cache(r.name)) { if (leger) { UnityEngine.Object.DestroyImmediate(r.gameObject); continue; } r.shadowCastingMode = ShadowCastingMode.ShadowsOnly; }
                r.receiveShadows = true;
                r.lightProbeUsage = LightProbeUsage.Off;
                r.reflectionProbeUsage = ReflectionProbeUsage.Off;
                r.motionVectorGenerationMode = MotionVectorGenerationMode.Camera;
                if (piece ? !leger && m != "suie" : fichier != "loin" && fichier != "objets" && Solides.Contains(m)) r.gameObject.AddComponent<MeshCollider>().sharedMesh = r.GetComponent<MeshFilter>().sharedMesh;
                if (fichier == "sol" || piece && r.name.StartsWith("Sol")) r.gameObject.layer = Couches.Sol;
            }
        }

        /// <summary>Fichier qui garde les maillages des effets d'une scène ; l'ancien est remplacé.</summary>
        internal static void Formes(string nom)
        {
            _formes = Decor + nom + ".asset";
            AssetDatabase.DeleteAsset(_formes);
        }

        /// <summary>Flammes des lanternes et colonnes de vapeur : des carrés tournés vers l'œil par leur shader.</summary>
        internal static void Effets(Reperes reperes)
        {
            var g = new System.Random(7);
            float U() => (float)g.NextDouble();
            var flammes = new List<(Vector3, Color)>();
            foreach (Point q in reperes.feux) if (q.flamme == 1) flammes.Add((q.V - Vector3.up * 0.03f, new Color(U(), 0f, 0f)));
            foreach (Point q in reperes.bougies ?? Array.Empty<Point>()) flammes.Add((q.V - Vector3.up * 0.03f, new Color(U(), 0f, 0f)));
            Material feu = Matieres.Prendre("flamme", "Halewater/Flamme");
            Nuage("Flammes", flammes, feu, 1f);
            var fumees = new List<(Vector3, Color)>();
            foreach (Point q in reperes.fumees) for (int i = 0; i < 16; i++) fumees.Add((q.V, new Color((i + U()) / 16f, U(), U())));
            Material fumee = Matieres.Prendre("fumée", "Halewater/Vapeur");
            fumee.SetFloat("_Monte", 7f); fumee.SetFloat("_Vie", 13f);
            fumee.SetVector("_Taille", new Vector4(0.14f, 1.5f, 0f, 0f)); fumee.SetVector("_Derive", new Vector4(0.75f, 0f, 0.3f, 0f)); fumee.SetVector("_Couleur", new Vector4(0.62f, 0.6f, 0.6f, 0.30f));
            Nuage("Fumées", fumees, fumee, 9f);
            var vapeurs = new List<(Vector3, Color)>();
            for (int i = 0; i < 110; i++) vapeurs.Add((new Vector3(Mathf.Lerp(3f, 16f, U()), U() * 0.5f + (i % 3 == 0 ? 7f : 0f), Mathf.Lerp(20f, 27f, U())), new Color(U(), U(), U())));
            Material vapeur = Matieres.Prendre("vapeur", "Halewater/Vapeur");
            vapeur.SetFloat("_Monte", 11f); vapeur.SetFloat("_Vie", 17f);
            vapeur.SetVector("_Taille", new Vector4(0.8f, 4.2f, 0f, 0f)); vapeur.SetVector("_Derive", new Vector4(0.5f, 0f, 0.1f, 0f)); vapeur.SetVector("_Couleur", new Vector4(0.95f, 0.95f, 0.97f, 0.20f));
            Nuage("Vapeur des thermes", vapeurs, vapeur, 14f);
            foreach (Material m in new[] { feu, fumee, vapeur }) EditorUtility.SetDirty(m);
        }

        internal static void Nuage(string nom, List<(Vector3 p, Color c)> grains, Material matiere, float marge)
        {
            var p = new List<Vector3>(); var uv = new List<Vector2>(); var c = new List<Color>(); var t = new List<int>();
            foreach ((Vector3 q, Color k) in grains)
            {
                int n = p.Count;
                for (int i = 0; i < 4; i++) { p.Add(q); uv.Add(new Vector2(i & 1, i >> 1)); c.Add(k); }
                t.AddRange(new[] { n, n + 2, n + 1, n + 1, n + 2, n + 3 });
            }
            var m = new Mesh { name = nom };
            m.SetVertices(p); m.SetUVs(0, uv); m.SetColors(c); m.SetTriangles(t, 0);
            m.RecalculateBounds();
            Bounds b = m.bounds; b.Expand(marge * 2f); m.bounds = b;
            if (AssetDatabase.LoadAssetAtPath<Mesh>(_formes) == null) AssetDatabase.CreateAsset(m, _formes); else AssetDatabase.AddObjectToAsset(m, _formes);
            var o = new GameObject(nom, typeof(MeshFilter), typeof(MeshRenderer));
            o.GetComponent<MeshFilter>().sharedMesh = m;
            var r = o.GetComponent<MeshRenderer>();
            r.sharedMaterial = matiere;
            r.shadowCastingMode = ShadowCastingMode.Off;
        }

        internal static Camera Marcheur(Vector3 depart, float lacet)
        {
            var o = new GameObject("Joueur", typeof(CharacterController), typeof(Joueur)) { layer = Couches.Joueur };
            o.transform.SetPositionAndRotation(depart, Quaternion.Euler(0f, lacet, 0f));
            var c = o.GetComponent<CharacterController>();
            (c.height, c.radius, c.center, c.stepOffset) = (1.72f, 0.26f, new Vector3(0f, 0.88f, 0f), 0.28f);
            var y = new GameObject("Yeux", typeof(Camera), typeof(AudioListener)) { tag = "MainCamera" };
            y.transform.SetParent(o.transform, false);
            y.transform.localPosition = Vector3.up * 1.6f;
            var camera = y.GetComponent<Camera>();
            (camera.fieldOfView, camera.nearClipPlane, camera.farClipPlane, camera.clearFlags, camera.allowHDR) = (58f, 0.06f, 900f, CameraClearFlags.Skybox, true);
            var d = y.AddComponent<UniversalAdditionalCameraData>();
            d.renderPostProcessing = true;
            d.antialiasing = AntialiasingMode.SubpixelMorphologicalAntiAliasing;
            d.antialiasingQuality = AntialiasingQuality.High;
            d.dithering = true;
            var so = new SerializedObject(o.GetComponent<Joueur>());
            so.FindProperty("_yeux").objectReferenceValue = camera;
            so.ApplyModifiedPropertiesWithoutUndo();
            return camera;
        }

        internal static void Image(string nom, float exposition)
        {
            string chemin = "Assets/_Project/Reglages/" + nom + ".asset";
            var profil = AssetDatabase.LoadAssetAtPath<VolumeProfile>(chemin);
            if (profil == null) AssetDatabase.CreateAsset(profil = ScriptableObject.CreateInstance<VolumeProfile>(), chemin);
            Effet<Tonemapping>(profil).mode.Override(TonemappingMode.ACES);
            var c = Effet<ColorAdjustments>(profil);
            c.postExposure.Override(exposition); c.contrast.Override(4f); c.saturation.Override(2f);
            var b = Effet<Bloom>(profil);
            b.threshold.Override(1.6f); b.intensity.Override(0.32f); b.scatter.Override(0.68f); b.clamp.Override(20f); b.highQualityFiltering.Override(true);
            var v = Effet<Vignette>(profil);
            v.intensity.Override(0.2f); v.smoothness.Override(0.5f);
            var g = Effet<FilmGrain>(profil);
            g.type.Override(FilmGrainLookup.Thin1); g.intensity.Override(0.16f); g.response.Override(0.75f);
            EditorUtility.SetDirty(profil);
            var o = new GameObject("Image", typeof(Volume));
            var volume = o.GetComponent<Volume>();
            volume.isGlobal = true;
            volume.sharedProfile = profil;
        }

        static T Effet<T>(VolumeProfile p) where T : VolumeComponent
        {
            if (p.TryGet(out T e)) return e;
            e = p.Add<T>(true);
            e.hideFlags = HideFlags.HideInInspector | HideFlags.HideInHierarchy;
            AssetDatabase.AddObjectToAsset(e, p);
            return e;
        }

        /// <summary>Six vues d'un lieu rangées en bande, que l'import convertit en reflets de plus en plus flous.</summary>
        internal static Cubemap Photographier(string nom, Vector3 centre, string global)
        {
            string cliche = Decor + nom + ".exr";
            var o = new GameObject("Cliché", typeof(Camera));
            o.transform.position = centre;
            var camera = o.GetComponent<Camera>();
            (camera.nearClipPlane, camera.farClipPlane, camera.allowHDR, camera.clearFlags) = (0.05f, 900f, true, CameraClearFlags.Skybox);
            var cube = new Cubemap(Cote, TextureFormat.RGBAHalf, false);
            camera.RenderToCubemap(cube);
            if (!camera.RenderToCubemap(cube)) Debug.LogError("[Halewater] Cliché refusé : " + nom);
            var bande = new Texture2D(Cote * 6, Cote, TextureFormat.RGBAHalf, false, true);
            for (int f = 0; f < 6; f++)
            {
                Color[] q = cube.GetPixels((CubemapFace)f), r = new Color[q.Length];
                for (int y = 0; y < Cote; y++) Array.Copy(q, y * Cote, r, (Cote - 1 - y) * Cote, Cote);
                bande.SetPixels(f * Cote, 0, Cote, Cote, r);
            }
            File.WriteAllBytes(cliche, bande.EncodeToEXR(Texture2D.EXRFlags.CompressZIP));
            UnityEngine.Object.DestroyImmediate(o);
            AssetDatabase.ImportAsset(cliche, ImportAssetOptions.ForceUpdate);
            var rendu = AssetDatabase.LoadAssetAtPath<Cubemap>(cliche);
            Shader.SetGlobalTexture(global, rendu);
            return rendu;
        }
    }
}
