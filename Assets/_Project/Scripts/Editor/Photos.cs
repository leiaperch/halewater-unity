using System;
using System.Globalization;
using System.IO;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering.Universal;

namespace Halewater.Edition
{
    /// <summary>Vues rendues hors écran. HAL_SORTIE : dossier ; HAL_SCENE : chemin de la scène, la rue par défaut ; HAL_VUES : « nom:x:y:z:lacet:tangage[:champ] » séparées par des points-virgules, y au-dessus du sol zéro.</summary>
    public static class Photos
    {
        static readonly int Hauteur = int.TryParse(System.Environment.GetEnvironmentVariable("HAL_HAUT"), out int h) ? h : 900, Largeur = Hauteur * 16 / 9;

        public static void Monter()
        {
            Rue.Monter();
            Prendre();
        }

        public static void Interieur()
        {
            string nom = Environment.GetEnvironmentVariable("HAL_PIECE");
            Interieurs.Monter(nom);
            Environment.SetEnvironmentVariable("HAL_SCENE", Interieurs.Scene(nom));
            Prendre();
        }

        /// <summary>HAL_PIECE : lieux à remonter, séparés par des virgules. HAL_SUITE : « Scene=vues » séparées par des barres verticales ; peuple d'abord les scènes, puis construit l'application.</summary>
        public static void Nuit()
        {
            string piece = Environment.GetEnvironmentVariable("HAL_PIECE");
            foreach (string lieu in (piece ?? "").Split(new[] { ',' }, StringSplitOptions.RemoveEmptyEntries))
                if (lieu == "rue") Rue.Monter(); else Interieurs.Monter(lieu);
            Peuple.Tout();
            Portraits();
            Trajets();
            Releves.Tout();
            foreach (string s in (Environment.GetEnvironmentVariable("HAL_SUITE") ?? "").Split(new[] { '|' }, StringSplitOptions.RemoveEmptyEntries))
            {
                string[] q = s.Split('=');
                Environment.SetEnvironmentVariable("HAL_SCENE", "Assets/_Project/Scenes/" + q[0] + ".unity");
                Environment.SetEnvironmentVariable("HAL_VUES", q[1]);
                Prendre();
            }
            if (Environment.GetEnvironmentVariable("HAL_APP") == "1") Livraison.Livrer();
        }

        /// <summary>Vérifie dans chaque pièce que tout ce qui se touche reste joignable à pied.</summary>
        public static void Trajets()
        {
            foreach (string f in System.IO.Directory.GetFiles("Assets/_Project/Scenes", "*.unity"))
            {
                UnityEditor.SceneManagement.EditorSceneManager.OpenScene(f);
                Physics.SyncTransforms();
                var lieu = UnityEngine.Object.FindFirstObjectByType<Lieu>(); var j = UnityEngine.Object.FindFirstObjectByType<Joueur>();
                if (lieu == null || j == null) continue;
                Peuple.SansRue();
                Grille g = lieu.Sol; int avant = g.cases.Split('1').Length;
                g.Assainir(j.GetComponent<CharacterController>());
                var c = new System.Collections.Generic.List<Vector3>(); string rates = "";
                Interactif[] tout = UnityEngine.Object.FindObjectsByType<Interactif>(FindObjectsSortMode.None);
                Vector3 depart = Array.Find(tout, i => i.Sorte == Interactif.Genre.Porte)?.transform.position ?? j.transform.position;
                foreach (Interactif i in tout)
                {
                    Vector3 p = i.transform.position;
                    if (!g.Chemin(depart, i.Abord(g, depart), c)) rates += " " + i.Id + "(sans chemin)";
                    else if (g.Ecart(p) > 1.1f) rates += " " + i.Id + "(" + g.Ecart(p).ToString("0.0") + " m)";
                }
                Debug.Log("[Halewater] Trajets " + lieu.gameObject.scene.name + " : " + avant + " -> " + g.cases.Split('1').Length + " cases," + (rates == "" ? " tout est joignable" : " ratés" + rates));
            }
        }

        const int LargeurPortrait = 384, HauteurPortrait = 480;
        const string DossierPortraits = "Assets/_Project/Resources/Portraits";

        /// <summary>Un portrait par habitant, pris dans son décor, pour le carnet. HAL_HUMEUR force une humeur.</summary>
        public static void Portraits()
        {
            string dossier = Environment.GetEnvironmentVariable("HAL_PORTRAITS") ?? DossierPortraits;
            Directory.CreateDirectory(dossier);
            bool corps = Environment.GetEnvironmentVariable("HAL_CORPS") == "1";
            var faits = new System.Collections.Generic.HashSet<string>();
            foreach (string s in new[] { "Forge", "Recensement", "Herboristerie", "Taverne", "Chapelle", "Thermes", "Rue" })
            {
                EditorSceneManager.OpenScene("Assets/_Project/Scenes/" + s + ".unity");
                UnityEngine.Object.FindFirstObjectByType<Ambiance>().Poser();
                var camera = GameObject.FindWithTag("MainCamera").GetComponent<Camera>();
                Personnage[] tous = UnityEngine.Object.FindObjectsByType<Personnage>(FindObjectsSortMode.None);
                foreach (Personnage p in tous)
                {
                    string id = p.GetComponent<Habitant>().Id;
                    if (!faits.Add(id)) continue;
                    foreach (Personnage q in tous) q.gameObject.SetActive(q == p);
                    p.Peau.forceMatrixRecalculationPerRender = true;
                    p.Jouer("breathing_idle", 1f, 0f); p.Ressentir(null);
                    Vector3 devant = p.transform.forward, cote = p.transform.right;
                    for (int i = 0; i < 40; i++) { p.Regarder(p.Tete + devant * 1.2f + cote * 0.22f); p.Avancer(0.03f); }
                    if (corps)
                    {
                        camera.transform.position = p.transform.position + Vector3.up * 1.1f + devant * 2.2f + cote * 0.7f;
                        camera.transform.LookAt(p.transform.position + Vector3.up * 0.95f);
                        (camera.fieldOfView, camera.nearClipPlane) = (52f, 0.05f);
                        Eclaircir(p);
                        Rendre(camera, LargeurPortrait, HauteurPortrait, Path.Combine(dossier, id + "_corps.jpg"));
                    }
                    Vector3 centre = new Vector3(p.Tete.x, Sommet(p) - 0.165f, p.Tete.z);
                    camera.transform.position = centre + devant * 1.2f + cote * 0.22f;
                    camera.transform.LookAt(centre - Vector3.up * 0.03f);
                    Eclaircir(p);
                    (camera.fieldOfView, camera.nearClipPlane) = (25f, 0.05f);
                    Rendre(camera, LargeurPortrait, HauteurPortrait, Path.Combine(dossier, id + ".jpg"));
                    if (!corps) continue;
                    foreach (string h in new[] { "joie", "peine", "colere", "inquiet", "fatigue", "surprise" })
                    {
                        p.Ressentir(h);
                        for (int i = 0; i < 40; i++) p.Avancer(0.03f);
                        Rendre(camera, LargeurPortrait, HauteurPortrait, Path.Combine(dossier, id + "_" + h + ".jpg"));
                    }
                }
            }
            UnityEditor.AssetDatabase.Refresh();
        }

        /// <summary>Haut du crâne ou de la coiffe dans la pose courante.</summary>
        static float Sommet(Personnage p)
        {
            var m = new Mesh();
            p.Peau.BakeMesh(m, true);
            float haut = float.MinValue;
            foreach (Vector3 v in m.vertices) haut = Mathf.Max(haut, p.Peau.transform.TransformPoint(v).y);
            UnityEngine.Object.DestroyImmediate(m);
            return haut;
        }

        /// <summary>Relève la lumière des portraits pris à l'ombre, sans toucher à ceux qui sont déjà bien éclairés.</summary>
        static void Eclaircir(Personnage p)
        {
            const float assez = 0.26f, renfortMax = 3f;
            var b = new MaterialPropertyBlock();
            p.Peau.GetPropertyBlock(b);
            Vector4 c = b.GetVector("_Cuit");
            float l = 0.3f * c.x + 0.59f * c.y + 0.11f * c.z + 0.5f * c.w;
            Debug.Log("[Halewater] Lumière " + p.name + " " + l.ToString("0.00"));
            if (l < assez) { float k = Mathf.Min(renfortMax, assez / Mathf.Max(l, 0.02f)); b.SetVector("_Cuit", new Vector4(c.x * k, c.y * k, c.z * k, c.w)); p.Peau.SetPropertyBlock(b); }
        }

        static void Rendre(Camera camera, int large, int haut, string fichier)
        {
            var cible = new RenderTexture(large, haut, 32, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = 4 };
            var image = new Texture2D(large, haut, TextureFormat.RGB24, false);
            camera.targetTexture = cible;
            camera.Render(); camera.Render();
            RenderTexture.active = cible;
            image.ReadPixels(new Rect(0, 0, large, haut), 0, 0);
            File.WriteAllBytes(fichier, image.EncodeToJPG(92));
            camera.targetTexture = null; RenderTexture.active = null;
            Debug.Log("[Halewater] Portrait " + Path.GetFileNameWithoutExtension(fichier));
        }

        /// <summary>HAL_LOTS = « Scène=vues » séparés par « | » ; chaque vue est prise sans puis avec le rendu peint.</summary>
        public static void Comparer()
        {
            Reglages.Appliquer();
            string sortie = Environment.GetEnvironmentVariable("HAL_SORTIE"), modes = Environment.GetEnvironmentVariable("HAL_MODES") ?? "01";
            foreach (string lot in Environment.GetEnvironmentVariable("HAL_LOTS").Split('|'))
            {
                string[] p = lot.Split('=');
                Environment.SetEnvironmentVariable("HAL_SCENE", "Assets/_Project/Scenes/" + p[0] + ".unity");
                Environment.SetEnvironmentVariable("HAL_VUES", p[1]);
                foreach (char mode in modes)
                {
                    Environment.SetEnvironmentVariable("HAL_PEINT", mode.ToString());
                    Environment.SetEnvironmentVariable("HAL_SORTIE", Path.Combine(sortie, mode == '0' ? "avant" : "apres"));
                    Prendre();
                }
            }
            Environment.SetEnvironmentVariable("HAL_SORTIE", sortie);
        }

        public static void Prendre()
        {
            string sortie = Environment.GetEnvironmentVariable("HAL_SORTIE");
            Directory.CreateDirectory(sortie);
            EditorSceneManager.OpenScene(Environment.GetEnvironmentVariable("HAL_SCENE") ?? Rue.Scene);
            Ambiance lieu = UnityEngine.Object.FindFirstObjectByType<Ambiance>();
            Peinture.Active = Environment.GetEnvironmentVariable("HAL_PEINT") != "0";
            lieu.Peint = Peinture.Active ? 1f : 0f;
            lieu.Poser();
            OmbreFixe.Retirer();
            if (Environment.GetEnvironmentVariable("HAL_FIXE") != "0") lieu.FigerOmbres();
            var camera = GameObject.FindWithTag("MainCamera").GetComponent<Camera>();
            float duree = float.Parse(Environment.GetEnvironmentVariable("HAL_TEMPS") ?? "2.4", CultureInfo.InvariantCulture);
            foreach (Personnage p in UnityEngine.Object.FindObjectsByType<Personnage>(FindObjectsSortMode.None))
            {
                p.Jouer(p.Possede("forge") ? "forge" : "breathing_idle", 1f, 0f);
                p.Avancer(duree);
            }
            var cible = new RenderTexture(Largeur, Hauteur, 32, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = UniversalRenderPipeline.asset.msaaSampleCount };
            var image = new Texture2D(Largeur, Hauteur, TextureFormat.RGB24, false);
            camera.targetTexture = cible;
            foreach (string vue in (Environment.GetEnvironmentVariable("HAL_VUES") ?? "").Split(new[] { ';' }, StringSplitOptions.RemoveEmptyEntries))
            {
                string[] q = vue.Split(':');
                float F(int i) => float.Parse(q[i], CultureInfo.InvariantCulture);
                camera.transform.SetPositionAndRotation(new Vector3(F(1), F(2), F(3)), Quaternion.Euler(F(5), F(4), 0f));
                camera.fieldOfView = q.Length > 6 ? F(6) : 58f;
                if (Environment.GetEnvironmentVariable("HAL_TRI") != "0") UnityEngine.Object.FindFirstObjectByType<Visibilite>()?.Trier(camera.transform.position);
                camera.Render();
                camera.Render();
                RenderTexture.active = cible;
                image.ReadPixels(new Rect(0, 0, Largeur, Hauteur), 0, 0);
                File.WriteAllBytes(Path.Combine(sortie, q[0] + ".png"), image.EncodeToPNG());
                Debug.Log("[Halewater] Photo " + q[0]);
            }
            camera.targetTexture = null;
            RenderTexture.active = null;
        }
    }
}
