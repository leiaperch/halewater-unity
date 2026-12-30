using UnityEngine;

namespace Halewater
{
    /// <summary>Chose que le joueur peut parler, lire ou ouvrir.</summary>
    public sealed class Interactif : MonoBehaviour
    {
        public enum Genre { Parler, Lire, Porte, Arranger, Dormir, Courrier }

        [SerializeField] Genre _genre;
        [Tooltip("Identifiant du dialogue ou du texte, ou scène derrière la porte")] [SerializeField] string _id;
        [SerializeField] string _invite;
        [Tooltip("Fait du carnet sans lequel rien ne s'ouvre")] [SerializeField] string _si;
        [SerializeField] string _refus;
        [SerializeField] float _portee = 2.1f;

        public Genre Sorte => _genre;
        public string Id => _id;
        public string Invite => _invite;
        public float Portee => _portee;
        /// <summary>Rien à montrer : aucun pli n'attend sous la porte.</summary>
        public bool Absent => _genre == Genre.Courrier && Recit.Lu.Arrive == null;
        public string Refus => Carnet.Vrai(_si) ? null : _refus;
        public Vector3 Point => _genre == Genre.Parler ? transform.position + Vector3.up * 1.45f : transform.position;

        const float Distance = 1.25f, EcartMax = 0.35f;

        /// <summary>Place où se tenir pour s'en servir : devant un habitant, ou sur son côté si un meuble occupe le devant.</summary>
        public Vector3 Abord(Grille sol, Vector3 depart)
        {
            if (_genre != Genre.Parler) return transform.position;
            var c = new System.Collections.Generic.List<Vector3>();
            foreach (float angle in new[] { 0f, 40f, -40f, 80f, -80f, 130f, -130f, 180f })
            {
                Vector3 p = transform.position + Quaternion.Euler(0f, angle, 0f) * transform.forward * Distance;
                if (sol.Ecart(p) < EcartMax && sol.Chemin(depart, p, c)) return p;
            }
            return transform.position + transform.forward * Distance;
        }

        public void Preparer(Genre genre, string id, string invite, string si, string refus, float portee) =>
            (_genre, _id, _invite, _si, _refus, _portee) = (genre, id, invite, si, refus, portee);
    }
}
