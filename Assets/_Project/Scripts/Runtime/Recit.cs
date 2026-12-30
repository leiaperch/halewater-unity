using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEngine;

namespace Halewater
{
    /// <summary>Dialogues, lettres, objectifs et fins, lus dans Resources/recit.json.</summary>
    [Serializable]
    public sealed class Recit
    {
        [Serializable] public sealed class Reponse { public string texte, va, si, pose; }
        [Serializable] public sealed class Noeud { public string id, texte, humeur; public Reponse[] reponses; }
        [Serializable] public sealed class Entree { public string si, va; }
        [Serializable] public sealed class Dialogue { public string id, qui; public Entree[] entrees; public Noeud[] noeuds; }
        [Serializable] public sealed class Objectif { public string si, texte, scene, cible; }
        [Serializable] public sealed class Pose { public string si, pose; }
        [Serializable] public sealed class Texte { public string id, titre, corps; }
        [Serializable] public sealed class Place { public string id, nom, question; }
        /// <summary>Ce qui se pose chez le joueur : trouvé quand « si » est vrai, ou offert par « de » à partir de « coeurs » cœurs.</summary>
        [Serializable] public sealed class Objet { public string id, place, nom, si, de, don; public int coeurs; }
        [Serializable] public sealed class Pli { public string id, si, titre, corps; }
        [Serializable] public sealed class Suite { public string si, corps; }
        [Serializable] public sealed class Bavardage { public string a, b; public string[] lignes; }

        [Serializable] public sealed class Relation { public string id, metier, lieu, aime, aides, brouilles; public Suite[] notes; }
        [Serializable] public sealed class Chargement { public string scene, titre; public string[] phrases; }

        public Place[] places; public Objet[] objets; public Pli[] courrier;
        public Relation[] relations; public Chargement[] chargements;
        public Dialogue[] dialogues; public Objectif[] objectifs; public Pose[] poses; public Texte[] textes, fins; public Suite[] suites; public Bavardage[] bavardages;

        static Recit _lu;
        public static Recit Lu => _lu ??= JsonUtility.FromJson<Recit>(Resources.Load<TextAsset>("recit").text);

        public Dialogue Avec(string id) => Array.Find(dialogues, d => d.id == id);
        public Relation Liens(string id) => Array.Find(relations, r => r.id == id);
        /// <summary>Lettres, objets lus et courrier reçu.</summary>
        public IEnumerable<Texte> Papiers => textes.Concat(courrier.Select(p => new Texte { id = p.id, titre = p.titre, corps = p.corps }));
        public Texte Ecrit(string id) => Papiers.First(t => t.id == id);
        /// <summary>Premier pli glissé sous la porte et pas encore lu.</summary>
        public Pli Arrive => Array.Find(courrier, p => Carnet.Vrai(p.si) && !Carnet.A(p.id));
        public Objectif Courant => Array.Find(objectifs, o => Carnet.Vrai(o.si));
        public static Noeud Debut(Dialogue d) => Suivant(d, Array.Find(d.entrees, e => Carnet.Vrai(e.si)).va);
        public static Noeud Suivant(Dialogue d, string id) => Array.Find(d.noeuds, n => n.id == id);
    }

    /// <summary>Ce que le joueur a fait et appris, enregistré sur le disque.</summary>
    public static class Carnet
    {
        [Serializable] sealed class Page { public List<string> faits = new List<string>(), entendus = new List<string>(), exposes = new List<string>(); public string scene = "Rue"; public int passages; }

        static Page _page = new Page();
        static string Fichier => Path.Combine(Application.persistentDataPath, "partie.json");
        /// <summary>Faux pendant les essais : la partie du joueur n'est ni lue ni écrite.</summary>
        public static bool Garder = true;

        public static IReadOnlyList<string> Faits => _page.faits;
        public static string Scene { get => _page.scene; set => _page.scene = value; }
        public static int Passages { get => _page.passages; set => _page.passages = value; }
        public static bool Existe => Garder && File.Exists(Fichier);
        /// <summary>« personne/réplique » : le joueur a entendu cette réplique ; sinon un fait posé par l'histoire.</summary>
        public static bool A(string fait) => (fait.IndexOf('/') < 0 ? _page.faits : _page.entendus).Contains(fait);
        public static void Entendre(string personne, string replique) { string e = personne + "/" + replique; if (!_page.entendus.Contains(e)) _page.entendus.Add(e); }
        public static int Entendues(string personne)
        {
            int n = 0;
            foreach (string e in _page.entendus) if (e.StartsWith(personne + "/", StringComparison.Ordinal)) n++;
            return n;
        }

        public static bool Vrai(string si)
        {
            if (string.IsNullOrEmpty(si)) return true;
            foreach (string mot in si.Split(','))
            {
                string m = mot.Trim();
                if (m.Length > 0 && (m[0] == '!' ? A(m.Substring(1)) : !A(m))) return false;
            }
            return true;
        }

        public static void Poser(string faits)
        {
            if (string.IsNullOrEmpty(faits)) return;
            foreach (string f in faits.Split(',')) if (!A(f.Trim())) _page.faits.Add(f.Trim());
            foreach (Recit.Pose p in Recit.Lu.poses) if (Vrai(p.si) && !A(p.pose)) _page.faits.Add(p.pose);
            Ecrire();
        }

        /// <summary>Objets sortis chez le joueur, un par emplacement au plus.</summary>
        public static bool Expose(string objet) => _page.exposes.Contains(objet);

        public static void Exposer(string place, string objet)
        {
            foreach (Recit.Objet o in Recit.Lu.objets) if (o.place == place) _page.exposes.Remove(o.id);
            if (!string.IsNullOrEmpty(objet)) _page.exposes.Add(objet);
            Ecrire();
        }

        /// <summary>État complet de la partie, pour en rejouer un moment pendant les essais.</summary>
        public static string Copie { get => JsonUtility.ToJson(_page); set => _page = JsonUtility.FromJson<Page>(value); }

        public static void Vider() { _page = new Page(); Ecrire(); }

        public static void Ecrire() { if (Garder) File.WriteAllText(Fichier, JsonUtility.ToJson(_page)); }

        public static void Relire()
        {
            if (!Existe) return;
            try { _page = JsonUtility.FromJson<Page>(File.ReadAllText(Fichier)) ?? new Page(); }
            catch (ArgumentException) { _page = new Page(); }
        }
    }
}
