using System;
using System.Collections.Generic;
using System.IO;
using UnityEditor.SceneManagement;
using UnityEditor;
using UnityEngine;

namespace Halewater.Edition
{
    /// <summary>Monte un intérieur dans sa propre scène, avec la vraie rue derrière la porte ouverte.</summary>
    public static class Interieurs
    {
        [Serializable] sealed class Piece
        {
            public Vector3 mini, maxi, centre, porte, depart, soleil;
            public float lacet, exposition, jour, lampes;
            public string[] facade;
            public Rue.Point[] flammes, etincelles, vapeurs;
        }

        public static string Scene(string nom) => "Assets/_Project/Scenes/" + char.ToUpperInvariant(nom[0]) + nom.Substring(1) + ".unity";

        /// <summary>Pose les objets que le joueur peut sortir chez lui, réunis par nom sous le composant Foyer.</summary>
        static void Garnir(Dictionary<string, Material> matieres)
        {
            var foyer = new GameObject("Foyer", typeof(Foyer)).GetComponent<Foyer>();
            var groupes = new Dictionary<string, GameObject>();
            foreach (string couche in new[] { "maison_a", "maison_b" })
            {
                Rue.Poser(couche, matieres);
                GameObject modele = GameObject.Find(couche);
                PrefabUtility.UnpackPrefabInstance(modele, PrefabUnpackMode.Completely, InteractionMode.AutomatedAction);
                foreach (MeshRenderer r in modele.GetComponentsInChildren<MeshRenderer>())
                {
                    string id = r.name.Split(' ')[1];
                    if (!groupes.TryGetValue(id, out GameObject g)) { groupes[id] = g = new GameObject(id); g.transform.SetParent(foyer.transform, false); }
                    foreach (Collider c in r.GetComponents<Collider>()) UnityEngine.Object.DestroyImmediate(c);
                    r.transform.SetParent(g.transform, true);
                }
                UnityEngine.Object.DestroyImmediate(modele);
            }
            foreach (Recit.Objet o in Recit.Lu.objets) if (!groupes.ContainsKey(o.id)) throw new InvalidOperationException("Objet sans modèle : " + o.id);
            var plis = new List<GameObject>();
            foreach (MeshRenderer r in UnityEngine.Object.FindObjectsByType<MeshRenderer>(FindObjectsSortMode.None)) if (r.name.StartsWith("Courrier")) plis.Add(r.gameObject);
            if (plis.Count == 0) throw new InvalidOperationException("Lettres au sol introuvables.");
            foyer.Preparer(new List<GameObject>(groupes.Values).ToArray(), plis.ToArray());
        }

        public static void Monter(string nom)
        {
            Reglages.Appliquer();
            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            Dictionary<string, Material> matieres = Matieres.Toutes();
            string repere = File.ReadAllText(Rue.Decor + "reperes_" + nom + ".json");
            var reperes = JsonUtility.FromJson<Rue.Reperes>(repere);
            var piece = JsonUtility.FromJson<Piece>(repere);
            foreach (string f in new[] { "sol", "rue", "objets", "loin" })
                Rue.Poser(f, matieres, n => Array.Exists(piece.facade, p => n.StartsWith(p, StringComparison.Ordinal)));
            Rue.Poser(nom, matieres, null, true);

            Ambiance a = Rue.Lumiere(reperes);
            if (piece.soleil != Vector3.zero) a.Soleil.transform.rotation = Quaternion.LookRotation(-piece.soleil);
            a.Rue = AssetDatabase.LoadAssetAtPath<Cubemap>(Rue.Decor + "rue_reflets.exr");
            (a.PieceCentre, a.PieceMini, a.PieceMaxi, a.Porte) = (piece.centre, piece.mini, piece.maxi, piece.porte);
            (a.JourDedans, a.ForceLampes) = (piece.jour, piece.lampes);
            a.Lampes = new Color(1f, 0.6f, 0.31f);
            a.Poser();
            Rue.Formes("effets_" + nom);
            Rue.Effets(reperes);
            Feu(piece);
            Vapeur(piece);
            Rue.Marcheur(piece.depart, piece.lacet);
            Rue.Image("Image " + nom, piece.exposition);
            for (int k = 0; k < 2; k++) a.Piece = Rue.Photographier(nom + "_reflets", piece.centre, "_HPiece");
            if (nom == "maison") Garnir(matieres);
            Rue.Ranger(scene, a, Scene(nom));
            Debug.Log("[Halewater] Intérieur monté : " + nom);
        }

        /// <summary>Vapeur qui traîne au ras de l'eau chaude ; la force d'un point règle le nombre de bouffées.</summary>
        static void Vapeur(Piece piece)
        {
            if (piece.vapeurs == null || piece.vapeurs.Length == 0) return;
            var g = new System.Random(19);
            float U() => (float)g.NextDouble();
            var bouffees = new List<(Vector3, Color)>();
            foreach (Rue.Point q in piece.vapeurs)
                for (int i = 0; i < Mathf.RoundToInt(q.force); i++) bouffees.Add((q.V + new Vector3(U() - 0.5f, 0f, U() - 0.5f) * 0.6f, new Color(U(), U(), U())));
            Material m = Matieres.Prendre("vapeur dedans", "Halewater/Vapeur");
            m.SetFloat("_Monte", 2.6f);
            m.SetFloat("_Vie", 15f);
            m.SetVector("_Taille", new Vector4(0.35f, 1.5f, 0f, 0f));
            m.SetVector("_Derive", new Vector4(0.12f, 0f, 0.1f, 0f));
            m.SetVector("_Couleur", new Vector4(0.55f, 0.56f, 0.55f, 0.11f));
            EditorUtility.SetDirty(m);
            Rue.Nuage("Vapeur dedans", bouffees, m, 4f);
        }

        static void Feu(Piece piece)
        {
            if (piece.flammes.Length == 0) return;
            var g = new System.Random(11);
            float U() => (float)g.NextDouble();
            var flammes = new List<(Vector3, Color)>();
            foreach (Rue.Point q in piece.flammes) flammes.Add((q.V, new Color(U(), q.force, U())));
            Rue.Nuage("Feu", flammes, Matieres.Prendre("feu", "Halewater/Feu"), 0.4f);
            var etincelles = new List<(Vector3, Color)>();
            foreach (Rue.Point q in piece.etincelles) etincelles.Add((q.V, new Color(U(), U(), U())));
            Rue.Nuage("Étincelles", etincelles, Matieres.Prendre("étincelle", "Halewater/Etincelle"), 1.2f);
        }
    }
}
