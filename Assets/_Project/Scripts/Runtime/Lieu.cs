using System;
using UnityEngine;

namespace Halewater
{
    /// <summary>Ce qu'une scène dit d'elle-même : son nom, son sol praticable, ses arrivées et ses bruits.</summary>
    public sealed class Lieu : MonoBehaviour
    {
        [Serializable] public struct Arrivee { public string de; public Vector3 place; public float lacet; }

        [SerializeField] string _titre, _bruit;
        [SerializeField] TextAsset _sol;
        [SerializeField] Arrivee[] _arrivees;
        [SerializeField] float _volume = 0.5f;

        public string Titre => _titre;
        public string Bruit => _bruit;
        public float Volume => _volume;
        public Arrivee[] Arrivees => _arrivees;
        public Grille Sol => Grille.Lire(_sol);

        public void Preparer(string titre, TextAsset sol, Arrivee[] arrivees, string bruit, float volume) =>
            (_titre, _sol, _arrivees, _bruit, _volume) = (titre, sol, arrivees, bruit, volume);

        /// <summary>Place où l'on arrive en venant d'une autre scène ; la première sinon.</summary>
        public Arrivee Depuis(string scene)
        {
            int i = Array.FindIndex(_arrivees, a => a.de == scene);
            return _arrivees[Mathf.Max(0, i)];
        }
    }
}
