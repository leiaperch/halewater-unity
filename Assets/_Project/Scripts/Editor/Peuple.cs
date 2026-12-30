using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;

namespace Halewater.Edition
{
    /// <summary>Ajoute la vie aux scènes déjà montées : habitants, portes, textes, sol praticable et lumière du sol.</summary>
    public static class Peuple
    {
        const string Racine = "Peuple", Persos = "Assets/_Project/Art/Personnages/", Tissus = "Assets/_Project/Art/Textures/";
        const float PasLumiere = 0.4f;

        /// <summary>Un visage reçoit plus de lumière que le sol : façades claires dehors, murs et bougies dedans.</summary>
        const float ClarteDehors = 1.8f, ClarteDedans = 1.35f;

        sealed class Role
        {
            public string id, modele, marche = "walking"; public string[] gestes; public Vector3[] tournee; public float[] lacets; public int tour; public bool absorbe, muet;
            public Role(string id, string modele, string gestes, params float[] xzl)
            {
                (this.id, this.modele, this.gestes) = (id, modele, gestes.Split(' '));
                tournee = Enumerable.Range(0, xzl.Length / 3).Select(i => new Vector3(xzl[i * 3], 0f, xzl[i * 3 + 1])).ToArray();
                lacets = Enumerable.Range(0, xzl.Length / 3).Select(i => xzl[i * 3 + 2]).ToArray();
            }
        }

        sealed class Chose { public Interactif.Genre genre; public string id, invite, si, refus; public Vector3 place; public float portee; }
        sealed class Plan { public string titre, bruit; public float volume, sol; public Lieu.Arrivee[] arrivees; public Role[] gens; public Chose[] choses; }

        static Chose Porte(string scene, string invite, float x, float z, string si = "", string refus = "") =>
            new Chose { genre = Interactif.Genre.Porte, id = scene, invite = invite, place = new Vector3(x, 1.25f, z), portee = 2.1f, si = si, refus = refus };
        static Chose Foyer(string id, string invite, float x, float y, float z, Interactif.Genre genre = Interactif.Genre.Arranger) =>
            new Chose { genre = genre, id = id, invite = invite, place = new Vector3(x, y, z), portee = 1.9f };
        static Chose Ecrit(string id, string invite, float x, float y, float z, string si = "", string refus = "") =>
            new Chose { genre = Interactif.Genre.Lire, id = id, invite = invite, place = new Vector3(x, y, z), portee = 1.9f, si = si, refus = refus };
        static Lieu.Arrivee De(string scene, float x, float z, float lacet) => new Lieu.Arrivee { de = scene, place = new Vector3(x, 0f, z), lacet = lacet };

        static Dictionary<string, Plan> Plans() => new Dictionary<string, Plan>
        {
            ["Rue"] = new Plan
            {
                titre = "Halewater", bruit = "rue_nuit", volume = 0.34f, sol = 0f,
                arrivees = new[] { De("", -19.4f, -3.4f, 74f), De("Forge", -1.5f, -3.4f, 215f), De("Maison", -4.7f, -12.4f, 0f), De("Taverne", 9.4f, -4.6f, 270f), De("Herboristerie", -12.85f, -3.4f, 0f), De("Recensement", -14.5f, 10.3f, 180f), De("Chapelle", 11.5f, 6f, 235f), De("Thermes", 9.25f, 18.2f, 190f) },
                gens = new[]
                {
                    new Role("agnes", "maraichere", "breathing_idle weight_shift looking_around pointing", -13.6f, 4.9f, 200f, -15.2f, 0.4f, 60f),
                    new Role("oswin", "passeur", "breathing_idle looking_distance warming_hands bored", -12.9f, 3.4f, 340f, -18.6f, -4.6f, 270f, -4.6f, -7.5f, 180f) { tour = 1 },
                    new Role("hugh", "garde", "breathing_idle looking_around weight_shift", -15.9f, 10.4f, 180f, -3.6f, -4.8f, 0f, 8.9f, 1.4f, 200f),
                    new Role("amos", "crieur", "arguing yelling pointing breathing_idle", -11.2f, -1.6f, 215f),
                    new Role("aveline", "curiste", "breathing_idle sad_idle warming_hands", -10.0f, -2.9f, 320f, 9.2f, 15.6f, 0f),
                    new Role("nell", "lavandiere", "kneeling_idle", -14.4f, 0.1f, 0f, 8.6f, 16.9f, 60f),
                    new Role("silas", "clerc", "bored breathing_idle thinking", -13.2f, 9.6f, 200f, 8.2f, -4.4f, 80f, -9.4f, -3.4f, 300f) { tour = 1, muet = true },
                    new Role("rowan", "novice", "breathing_idle looking_distance", 11.2f, 7.6f, 270f, -13.1f, -0.6f, 330f) { tour = 2, muet = true },
                    new Role("kit", "apprenti", "box_idle yawn looking_around", -0.4f, -3.2f, 200f, -12.7f, 0.9f, 250f) { tour = 2 },
                    new Role("linnet", "baigneuse", "breathing_idle weight_shift looking_around", 9.9f, 17.7f, 215f),
                },
                choses = new[]
                {
                    Porte("Forge", "Entrer dans la forge", -1.5f, -2.35f), Porte("Taverne", "Entrer à la taverne", 10.5f, -4.6f),
                    Porte("Maison", "Rentrer chez toi", -4.7f, -13.9f, "cle", "Ta maison est fermée à clé"), Porte("Herboristerie", "Entrer à l'herboristerie", -12.85f, -4.6f),
                    Porte("Recensement", "Entrer au recensement", -14.5f, 11.5f), Porte("Chapelle", "Entrer dans la chapelle", 12.55f, 6f), Porte("Thermes", "Entrer aux thermes", 9.25f, 19.4f),
                },
            },
            ["Forge"] = new Plan
            {
                titre = "La forge", bruit = "forge_feu", volume = 0.5f, sol = 0.1f, arrivees = new[] { De("Rue", -2.6f, -1.55f, 28f) },
                gens = new[]
                {
                    new Role("bran", "bran", "forge", -1.445f, 0.18f, 180f) { absorbe = true },
                    new Role("kit", "apprenti", "box_idle yawn looking_around", -3.7f, 1.95f, 130f) { tour = 1 },
                },
                choses = new[] { Porte("Rue", "Sortir", -1.5f, -2.25f) },
            },
            ["Maison"] = new Plan
            {
                titre = "Ta maison", bruit = "rue_nuit", volume = 0.1f, sol = 0.1f, arrivees = new[] { De("Rue", -8.05f, -14.3f, 332f) }, gens = new Role[0],
                choses = new[]
                {
                    Porte("Rue", "Sortir", -8.05f, -15.05f), Ecrit("lettre1", "Lire la lettre", -9.55f, 0.92f, -12.65f),
                    Ecrit("berceuse", "Ouvrir le coffre", -12.1f, 0.5f, -14.1f, "hester1", "Un coffre fermé à clé"), Ecrit("entailles", "Regarder les entailles", -8.6f, 1f, -14.85f),
                    Ecrit("jouet", "Prendre le petit cheval", -7.1f, 1.65f, -13.5f), Ecrit("manteau", "Regarder le manteau", -9.2f, 1.5f, -14.75f),
                    Foyer("lit", "Arranger le lit", -11.05f, 0.75f, -11.9f), Foyer("table", "Arranger la table", -10.07f, 0.9f, -12.5f), Foyer("mur", "Accrocher quelque chose au mur", -9.43f, 1.8f, -11.35f),
                    Foyer("etagere", "Garnir l'étagère", -7.1f, 1.55f, -13.22f), Foyer("fenetre", "Garnir la fenêtre", -7.76f, 1.05f, -11.45f),
                    Foyer("oreiller", "S'allonger un moment", -12.15f, 0.8f, -11.85f, Interactif.Genre.Dormir), Foyer("courrier", "Ramasser le courrier", -8.03f, 0.13f, -14.5f, Interactif.Genre.Courrier),
                },
            },
            ["Recensement"] = new Plan
            {
                titre = "Le bureau du recensement", bruit = "forge_feu", volume = 0.12f, sol = 0.1f, arrivees = new[] { De("Rue", -16.34f, 14.6f, 25f) },
                gens = new[]
                {
                    new Role("julian", "julian", "breathing_idle weight_shift thinking looking_around", -14.2f, 17.85f, 180f),
                    new Role("silas", "clerc", "bored breathing_idle thinking", -16.6f, 16.6f, 270f, -12.2f, 15.6f, 90f) { tour = 2 },
                },
                choses = new[] { Porte("Rue", "Sortir", -16.35f, 13.85f), Ecrit("registre", "Ouvrir le registre", -13.7f, 0.95f, 16.8f) },
            },
            ["Herboristerie"] = new Plan
            {
                titre = "L'herboristerie", bruit = "forge_feu", volume = 0.14f, sol = 0.1f, arrivees = new[] { De("Rue", -12.95f, -5.6f, 165f) },
                gens = new[] { new Role("mira", "mira", "button_pushing breathing_idle thinking weight_shift", -11.9f, -8.6f, 0f) },
                choses = new[] { Porte("Rue", "Sortir", -12.95f, -4.95f) },
            },
            ["Taverne"] = new Plan
            {
                titre = "La taverne", bruit = "forge_feu", volume = 0.26f, sol = 0.1f, arrivees = new[] { De("Rue", 12.3f, -9.6f, 62f) },
                gens = new[]
                {
                    new Role("gideon", "tavernier", "bartending drinking laughing", 20.45f, -9.4f, 270f),
                    new Role("lysandre", "lysandre", "breathing_idle weight_shift laughing drinking", 18.5f, -1.1f, 225f),
                    new Role("oswin", "passeur", "breathing_idle bored warming_hands", 18.5f, -8.4f, 90f) { tour = 2 },
                },
                choses = new[] { Porte("Rue", "Sortir", 11.4f, -9.6f), Ecrit("affiche", "Lire l'affiche", 11.6f, 1.6f, -8.5f) },
            },
            ["Chapelle"] = new Plan
            {
                titre = "La chapelle des soins", bruit = "forge_feu", volume = 0.2f, sol = 0.1f, arrivees = new[] { De("Rue", 13.6f, 6f, 90f) },
                gens = new[]
                {
                    new Role("ilse", "ilse", "warming_hands breathing_idle weight_shift", 16.6f, 9.4f, 65f),
                    new Role("rowan", "novice", "breathing_idle looking_distance praying", 15.2f, 7.9f, 120f, 13.6f, 4.9f, 90f, 16.6f, 3.9f, 40f) { tour = 1 },
                },
                choses = new[] { Porte("Rue", "Sortir", 12.75f, 6f) },
            },
            ["Thermes"] = new Plan
            {
                titre = "Les thermes", bruit = "rue_nuit", volume = 0.06f, sol = 0.1f, arrivees = new[] { De("Rue", 9.25f, 21.7f, 0f) },
                gens = new[]
                {
                    new Role("hester", "hester", "breathing_idle weight_shift looking_around", 4.7f, 24.6f, 100f),
                    new Role("orvane", "orvane", "breathing_idle looking_around thinking", 7.2f, 21.9f, 110f),
                    new Role("reine", "reine", "sad_idle breathing_idle looking_distance", 13.9f, 25.4f, 285f) { marche = "old_man_walk" },
                },
                choses = new[] { Porte("Rue", "Sortir", 9.25f, 21f) },
            },
        };

        /// <summary>Retire des pièces les collisions de la rue, visible par les fenêtres mais plus étroite que l'intérieur.</summary>
        internal static void SansRue()
        {
            GameObject rue = GameObject.Find("rue");
            if (rue == null || UnityEngine.SceneManagement.SceneManager.GetActiveScene().name == "Rue") return;
            foreach (MeshCollider c in rue.GetComponentsInChildren<MeshCollider>(true)) UnityEngine.Object.DestroyImmediate(c);
        }

        /// <summary>Peuple les scènes nommées dans HAL_SCENES, toutes par défaut.</summary>
        public static void Tout()
        {
            string voulues = Environment.GetEnvironmentVariable("HAL_SCENES");
            foreach (KeyValuePair<string, Plan> p in Plans())
                if (string.IsNullOrEmpty(voulues) || voulues.Split(',').Contains(p.Key)) Monter(p.Key, p.Value);
        }

        static void Monter(string nom, Plan plan)
        {
            string chemin = "Assets/_Project/Scenes/" + nom + ".unity";
            var scene = EditorSceneManager.OpenScene(chemin);
            GameObject ancien = GameObject.Find(Racine);
            if (ancien != null) UnityEngine.Object.DestroyImmediate(ancien);
            var racine = new GameObject(Racine, typeof(Lieu), typeof(LumiereDuSol)).transform;
            var sol = AssetDatabase.LoadAssetAtPath<TextAsset>("Assets/_Project/Art/Decor/nav_" + nom.ToLowerInvariant() + ".json");
            Grille grille = Grille.Lire(sol);
            Vector3 AuSol(string quoi, Vector3 p, bool libre)
            {
                if (libre) { float e = grille.Ecart(p); if (e > 0.3f) Debug.Log("[Halewater] " + nom + " : " + quoi + " déplacé de " + e.ToString("0.00") + " m"); p = grille.Proche(p); }
                p.y = Physics.Raycast(new Vector3(p.x, 1.3f, p.z), Vector3.down, out RaycastHit h, 3f, 1 << Couches.Sol) ? h.point.y : plan.sol;
                return p;
            }
            SansRue();
            if (nom == "Rue") Degager();
            else
                foreach (MeshRenderer r in UnityEngine.Object.FindObjectsByType<MeshRenderer>(FindObjectsSortMode.None))
                {
                    if (r.gameObject.layer == Couches.Sol) r.gameObject.layer = 0;
                    if (r.name.StartsWith("Dalles|") || r.name.StartsWith("Plancher|")) r.gameObject.layer = Couches.Sol;
                }
            Physics.SyncTransforms();
            for (int i = 0; i < plan.arrivees.Length; i++) plan.arrivees[i].place = AuSol("arrivée " + plan.arrivees[i].de, plan.arrivees[i].place, true) + Vector3.up * 0.02f;
            racine.GetComponent<Lieu>().Preparer(plan.titre, sol, plan.arrivees, plan.bruit, plan.volume);
            float haute = Eclairer(racine.GetComponent<LumiereDuSol>(), grille, plan.sol, nom == "Rue" ? ClarteDehors : ClarteDedans);
            if (nom == "Thermes")
            {
                var bassin = new GameObject("Bord du bassin", typeof(BoxCollider));
                bassin.transform.SetParent(racine, false);
                bassin.transform.position = new Vector3(9.25f, 0.6f, 25.18f);
                bassin.GetComponent<BoxCollider>().size = new Vector3(5.5f, 1.2f, 2.9f);
            }
            foreach (Role r in plan.gens)
            {
                for (int i = 0; i < r.tournee.Length; i++) r.tournee[i] = AuSol(r.id, r.tournee[i], r.tournee.Length > 1);
                Installer(r, racine, haute);
            }
            foreach (Chose c in plan.choses)
            {
                var o = new GameObject(c.invite, typeof(Interactif));
                o.transform.SetParent(racine, false);
                o.transform.position = c.place;
                o.GetComponent<Interactif>().Preparer(c.genre, c.id, c.invite, c.si, c.refus, c.portee);
            }
            EditorSceneManager.SaveScene(scene, chemin);
            AssetDatabase.SaveAssets();
            Debug.Log("[Halewater] Peuplé : " + nom + ", " + plan.gens.Length + " habitants, " + plan.choses.Length + " choses");
        }

        static void Installer(Role r, Transform racine, float haute)
        {
            string chemin = Persos + r.modele + ".vper";
            var o = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(chemin));
            o.name = r.id;
            o.transform.SetParent(racine, false);
            o.transform.SetPositionAndRotation(r.tournee[0], Quaternion.Euler(0f, r.lacets[0], 0f));
            ImportVper.Entete e = ImportVper.LireEntete(chemin);
            var peau = o.GetComponentInChildren<SkinnedMeshRenderer>();
            peau.sharedMaterials = e.matieres.Select((m, i) => Habiller(r.modele, i, m)).ToArray();
            peau.lightProbeUsage = LightProbeUsage.Off;
            foreach (string c in r.gestes.Append(r.marche)) if (!e.clips.Any(k => k.nom == c)) throw new InvalidOperationException(r.id + " n'a pas le geste " + c);
            o.AddComponent<Habitant>().Preparer(r.id, r.marche, r.gestes, r.tournee, r.lacets, r.tour, r.absorbe);
            if (!r.muet) o.AddComponent<Interactif>().Preparer(Interactif.Genre.Parler, r.id, "Parler à " + Nom(r.id), "", "", 2.3f);
            var c1 = o.AddComponent<CapsuleCollider>();
            (c1.radius, c1.height, c1.center) = (0.24f, e.taille, Vector3.up * e.taille * 0.5f);
            if (r.id == "bran") Outiller(o, haute);
        }

        static string Nom(string id) { string n = Recit.Lu.Avec(id).qui; return n.StartsWith("La ") ? "la " + n.Substring(3) : n.StartsWith("Sœur") || n.StartsWith("Maître") || n.StartsWith("Dame") ? n : n.Split(' ')[0]; }

        static Material Habiller(string modele, int rang, ImportVper.Matiere d)
        {
            Material m = Matieres.Prendre("perso " + modele + " " + rang, "Halewater/Personnage");
            Texture2D T(string n) => string.IsNullOrEmpty(n) ? null : AssetDatabase.LoadAssetAtPath<Texture2D>(Persos + n + ".jpg");
            m.SetTexture("_BaseMap", T(d.couleur)); m.SetTexture("_Normale", T(d.normale)); m.SetTexture("_Masque", T(d.masque));
            bool corps = d.role == "corps";
            m.SetTexture("_Etoffe", corps ? AssetDatabase.LoadAssetAtPath<Texture2D>(Tissus + "laine/laine_nor_gl_2k.jpg") : null);
            m.SetFloat("_Grain", corps ? 0.45f : 0f);
            m.SetFloat("_Rugosite", d.rugosite); m.SetFloat("_Metal", d.metal);
            m.SetFloat("_Uni", d.role == "uni" ? 1f : 0f);
            EditorUtility.SetDirty(m);
            return m;
        }

        /// <summary>Marteau, pince, étincelles et fer frappé de Bran.</summary>
        static void Outiller(GameObject bran, float haute)
        {
            Dictionary<string, Material> matieres = Matieres.Toutes();
            foreach (string outil in new[] { "marteau", "pince" })
            {
                Transform main = bran.GetComponentsInChildren<Transform>().First(t => t.name == outil);
                var o = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(Persos + outil + ".vmsh"));
                o.transform.SetParent(main, false);
                foreach (MeshRenderer r in o.GetComponentsInChildren<MeshRenderer>())
                {
                    r.sharedMaterial = matieres[r.name.Substring(r.name.IndexOf('|') + 1)];
                    r.GetComponent<MeshFilter>().sharedMesh = Assombrir(r.GetComponent<MeshFilter>().sharedMesh, outil, haute);
                }
            }
            foreach (MeshRenderer r in UnityEngine.Object.FindObjectsByType<MeshRenderer>(FindObjectsSortMode.None))
                if (r.name.StartsWith("Outils|") && !r.transform.IsChildOf(bran.transform) && r.bounds.size.x < 0.6f && r.bounds.center.y > 0.8f) r.enabled = false;

            var e = new GameObject("Éclats", typeof(ParticleSystem));
            e.transform.SetParent(bran.transform, false);
            e.transform.localPosition = new Vector3(0f, 0.79f, 0.5f);
            e.transform.localRotation = Quaternion.Euler(-70f, 0f, 0f);
            var p = e.GetComponent<ParticleSystem>();
            p.Stop(true, ParticleSystemStopBehavior.StopEmittingAndClear);
            ParticleSystem.MainModule m = p.main;
            (m.loop, m.playOnAwake, m.simulationSpace, m.gravityModifier, m.maxParticles) = (false, true, ParticleSystemSimulationSpace.World, 0.9f, 160);
            (m.startLifetime, m.startSpeed, m.startSize) = (new ParticleSystem.MinMaxCurve(0.18f, 0.6f), new ParticleSystem.MinMaxCurve(1.2f, 4.2f), new ParticleSystem.MinMaxCurve(0.003f, 0.008f));
            ParticleSystem.EmissionModule em = p.emission; em.enabled = false;
            ParticleSystem.ShapeModule f = p.shape; (f.shapeType, f.angle, f.radius) = (ParticleSystemShapeType.Cone, 62f, 0.015f);
            ParticleSystem.ColorOverLifetimeModule c = p.colorOverLifetime; c.enabled = true;
            var g = new Gradient();
            g.SetKeys(new[] { new GradientColorKey(Color.white, 0f), new GradientColorKey(new Color(1f, 0.45f, 0.12f), 1f) }, new[] { new GradientAlphaKey(1f, 0f), new GradientAlphaKey(1f, 0.6f), new GradientAlphaKey(0f, 1f) });
            c.color = g;
            var rendu = e.GetComponent<ParticleSystemRenderer>();
            (rendu.renderMode, rendu.velocityScale, rendu.lengthScale, rendu.shadowCastingMode) = (ParticleSystemRenderMode.Stretch, 0.018f, 1.2f, ShadowCastingMode.Off);
            Material braise = Matieres.Prendre("éclat", "Universal Render Pipeline/Particles/Unlit");
            braise.SetFloat("_Surface", 1f); braise.SetFloat("_Blend", 2f); braise.SetFloat("_ZWrite", 0f);
            braise.SetInt("_SrcBlend", (int)BlendMode.SrcAlpha); braise.SetInt("_DstBlend", (int)BlendMode.One);
            braise.EnableKeyword("_SURFACE_TYPE_TRANSPARENT"); braise.renderQueue = 3000;
            braise.SetColor("_BaseColor", new Color(9f, 4.2f, 1.3f, 1f));
            EditorUtility.SetDirty(braise);
            rendu.sharedMaterial = braise;
            bran.AddComponent<Frappe>().Preparer(p);
        }

        /// <summary>Copie d'un objet porté, à la lumière du sol de la pièce : son fichier n'a pas de lumière cuite.</summary>
        static Mesh Assombrir(Mesh source, string outil, float haute)
        {
            Mesh m = UnityEngine.Object.Instantiate(source);
            m.SetUVs(1, Enumerable.Repeat(new Vector4(haute * 0.12f, haute * 0.12f, haute * 0.12f, haute * 0.64f), m.vertexCount).ToList());
            m.colors32 = Enumerable.Repeat(new Color32(0, 128, 0, 0), m.vertexCount).ToArray();
            string chemin = Persos + outil + " " + source.name.Replace('|', ' ') + ".asset";
            AssetDatabase.DeleteAsset(chemin);
            AssetDatabase.CreateAsset(m, chemin);
            return m;
        }

        /// <summary>Retire le rideau de lierre qui pend en travers de la montée.</summary>
        static void Degager()
        {
            var zone = new Bounds(new Vector3(8.5f, 1f, -2.35f), new Vector3(2.2f, 2.4f, 0.9f));
            foreach (MeshFilter f in UnityEngine.Object.FindObjectsByType<MeshFilter>(FindObjectsSortMode.None))
            {
                if (!f.name.StartsWith("Lierre") || !f.GetComponent<Renderer>().bounds.Intersects(zone)) continue;
                string chemin = "Assets/_Project/Art/Decor/" + f.name.Split('|')[0].Replace(' ', '_') + "_degage.asset";
                Mesh m = UnityEngine.Object.Instantiate(f.sharedMesh);
                Vector3[] v = m.vertices; int[] t = m.triangles;
                var garde = new List<int>(t.Length);
                for (int i = 0; i < t.Length; i += 3)
                    if (!zone.Contains((v[t[i]] + v[t[i + 1]] + v[t[i + 2]]) / 3f)) { garde.Add(t[i]); garde.Add(t[i + 1]); garde.Add(t[i + 2]); }
                if (garde.Count == t.Length) { UnityEngine.Object.DestroyImmediate(m); continue; }
                m.SetTriangles(garde, 0);
                AssetDatabase.DeleteAsset(chemin);
                AssetDatabase.CreateAsset(m, chemin);
                f.sharedMesh = m;
                Debug.Log("[Halewater] Lierre dégagé : " + f.name + ", " + (t.Length - garde.Count) / 3 + " triangles");
            }
        }

        /// <summary>Relève la lumière cuite du sol sur une grille, l'étale là où rien n'est praticable et l'adoucit.</summary>
        static float Eclairer(LumiereDuSol cible, Grille g, float sol, float clarte)
        {
            int large = Mathf.CeilToInt(g.large * g.pas / PasLumiere) + 2, haut = Mathf.CeilToInt(g.haut * g.pas / PasLumiere) + 2;
            var cuit = new Vector4[large * haut]; var ciel = new Vector2[large * haut]; var su = new bool[large * haut];
            var caches = new Dictionary<Mesh, (Vector4[], Color[], int[])>();
            int lus = 0;
            for (int j = 0; j < haut; j++)
                for (int i = 0; i < large; i++)
                {
                    var p = new Vector3(g.x0 + i * PasLumiere, sol + 0.9f, g.z0 + j * PasLumiere);
                    if (!Physics.Raycast(p, Vector3.down, out RaycastHit h, 2f, 1 << Couches.Sol) || !(h.collider is MeshCollider mc)) continue;
                    if (!caches.TryGetValue(mc.sharedMesh, out (Vector4[] l, Color[] c, int[] t) m))
                    {
                        var l = new List<Vector4>(); mc.sharedMesh.GetUVs(1, l);
                        caches[mc.sharedMesh] = m = (l.ToArray(), mc.sharedMesh.colors, mc.sharedMesh.triangles);
                    }
                    int a = m.t[h.triangleIndex * 3], b = m.t[h.triangleIndex * 3 + 1], c = m.t[h.triangleIndex * 3 + 2], k = j * large + i;
                    Vector3 q = h.barycentricCoordinate;
                    cuit[k] = m.l[a] * q.x + m.l[b] * q.y + m.l[c] * q.z;
                    Color s = m.c[a] * q.x + m.c[b] * q.y + m.c[c] * q.z;
                    ciel[k] = new Vector2(s.r, s.a); su[k] = true; lus++;
                }
            if (lus == 0) throw new InvalidOperationException("Aucun sol sous la grille");
            for (int tour = 0; tour < large + haut && su.Contains(false); tour++)
            {
                var avant = (bool[])su.Clone();
                for (int k = 0; k < su.Length; k++)
                {
                    if (avant[k]) continue;
                    int n = 0; Vector4 c = default; Vector2 s = default;
                    foreach (int v in Voisins(k, large, haut)) if (avant[v]) { n++; c += cuit[v]; s += ciel[v]; }
                    if (n > 0) { cuit[k] = c / n; ciel[k] = s / n; su[k] = true; }
                }
            }
            float Clair(Vector4 c) => c.x + c.y + c.z + c.w;
            float haute = cuit.Select(Clair).OrderBy(x => x).ElementAt(cuit.Length * 7 / 10), bas = haute * 0.55f;
            var doux = new Vector4[cuit.Length];
            for (int k = 0; k < cuit.Length; k++)
            {
                int n = 2; Vector4 c = cuit[k] * 2f;
                foreach (int v in Voisins(k, large, haut)) { n++; c += cuit[v]; }
                c /= n;
                doux[k] = c * clarte * Mathf.Max(1f, bas / Mathf.Max(Clair(c), 0.001f));
            }
            cible.Remplir(new Vector2(g.x0, g.z0), PasLumiere, large, haut, doux, ciel);
            Debug.Log("[Halewater] Lumière du sol " + cible.gameObject.scene.name + " : " + lus + " points, haute " + haute.ToString("0.000"));
            return haute;
        }

        static IEnumerable<int> Voisins(int k, int large, int haut)
        {
            int i = k % large, j = k / large;
            if (i > 0) yield return k - 1;
            if (i < large - 1) yield return k + 1;
            if (j > 0) yield return k - large;
            if (j < haut - 1) yield return k + large;
        }
    }
}
