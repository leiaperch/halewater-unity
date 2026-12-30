using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

namespace Halewater
{
    /// <summary>Ce qui lie le joueur à un habitant, déduit de ce qu'il a entendu et fait.</summary>
    public static class Relations
    {
        public const int Coeurs = 5;
        const int PoidsAide = 2;
        /// <summary>Part des répliques et des services qui suffit pour cinq cœurs : aucune partie n'entend tout.</summary>
        const float Suffisant = 0.7f;
        static readonly string[] Etats = { "Pas encore rencontré", "Première rencontre", "Connaissance", "Confiance", "Amitié", "Proche" };

        public static bool Connu(string id) => Carnet.Entendues(id) > 0;

        public static int Niveau(Recit.Relation r)
        {
            int entendues = Carnet.Entendues(r.id);
            if (entendues == 0) return 0;
            string[] aides = Mots(r.aides);
            float total = Suffisant * (Recit.Lu.Avec(r.id).noeuds.Length + PoidsAide * aides.Length);
            float fait = entendues - 1 + PoidsAide * aides.Count(Carnet.A);
            int n = 1 + Mathf.FloorToInt((Coeurs - 1) * Mathf.Clamp01(fait / Mathf.Max(1f, total - 1f)) + 0.01f);
            return Mathf.Clamp(n - Mots(r.brouilles).Count(Carnet.A), 1, Coeurs);
        }

        public static string Etat(int niveau) => Etats[niveau];
        public static IEnumerable<string> Appris(Recit.Relation r) => r.notes.Where(n => Carnet.Vrai(n.si)).Select(n => n.corps);
        static string[] Mots(string s) => (s ?? "").Split(new[] { ',' }, StringSplitOptions.RemoveEmptyEntries);
    }
}
