using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using Vue = Halewater.Ecran.Vue;

namespace Halewater
{
    /// <summary>Le chez-soi : objets reçus, emplacements à garnir, repos sur le lit.</summary>
    public sealed partial class Partie
    {
        const float Repos = 2.6f, DureeDon = 9f;
        const string ChezToi = "\nTu peux le poser chez toi.", ChezToiPlusieurs = "\nTu peux les poser chez toi.", Cadeau = "objet_";

        static IEnumerable<Recit.Objet> Possedes(string place) => Recit.Lu.objets.Where(o => o.place == place && Carnet.A(Cadeau + o.id));

        /// <summary>Donne les objets mérités depuis la dernière fois et les annonce après le mot passé en paramètre.</summary>
        public void Recevoir(string annonce)
        {
            List<Recit.Objet> neufs = Recit.Lu.objets.Where(o => !Carnet.A(Cadeau + o.id) && Carnet.Vrai(o.si)
                && (string.IsNullOrEmpty(o.de) || Relations.Niveau(Recit.Lu.Liens(o.de)) >= o.coeurs)).ToList();
            if (neufs.Count == 0) { if (annonce != "") _ecran.Rapprocher(annonce); return; }
            Carnet.Poser(string.Join(",", neufs.Select(o => Cadeau + o.id)));
            _ecran.Rapprocher(string.Join("\n", neufs.Select(o => o.don).Distinct()) + (neufs.Count > 1 ? ChezToiPlusieurs : ChezToi), DureeDon);
        }

        /// <summary>Chaque choix se voit aussitôt à sa place ; le dernier referme.</summary>
        void Arranger(Recit.Place place)
        {
            _dialogue = null; _depuis = 0f;
            _joueur.Fige = true; _joueur.Viser(_cible.Point);
            _ecran.Inviter("");
            _ecran.Montrer(Vue.Dialogue);
            Recit.Objet[] miens = Possedes(place.id).ToArray();
            var choix = new List<(string, Action)>();
            foreach (Recit.Objet o in miens)
                choix.Add((o.nom + (Carnet.Expose(o.id) ? " (en place)" : ""), () => Exposer(place, o.id)));
            if (miens.Any(o => Carnet.Expose(o.id))) choix.Add(("Laisser vide", () => Exposer(place, "")));
            choix.Add((miens.Length > 0 ? "C'est bien comme ça" : "Revenir", Quitter));
            _ecran.Dire(place.nom, miens.Length > 0 ? place.question : "Tu n'as encore rien à mettre ici.", choix.ToArray());
        }

        void Exposer(Recit.Place place, string objet)
        {
            Carnet.Exposer(place.id, objet);
            FindFirstObjectByType<Foyer>().Montrer();
            Arranger(place);
        }

        IEnumerator Dormir()
        {
            _enPassage = true; _joueur.Fige = true;
            _ecran.Inviter("");
            _ecran.Voiler(true, 1.4f);
            while (!_ecran.Noir) yield return null;
            yield return new WaitForSecondsRealtime(Repos);
            _enPassage = false;
            Marcher();
            _ecran.Voiler(false, 1.8f);
            _ecran.Rapprocher("Tu as fermé les yeux un moment.");
        }
    }
}
