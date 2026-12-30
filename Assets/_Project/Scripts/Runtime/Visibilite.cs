using UnityEngine;

namespace Halewater
{
    /// <summary>Ne dessine que le décor visible depuis la zone où se trouve l'œil. Les relevés sont faits dans l'éditeur, zone par zone ; une zone sans relevé montre tout.</summary>
    [DefaultExecutionOrder(100)]
    public sealed class Visibilite : MonoBehaviour
    {
        [SerializeField] Camera _yeux;
        [SerializeField] MeshRenderer[] _objets;
        [SerializeField] Vector2 _coin;
        [SerializeField] float _taille = 1f;
        [SerializeField] int _large, _haut;
        [SerializeField] bool[] _relevees;
        [SerializeField, HideInInspector] byte[] _vus;

        int _zone = int.MinValue;

        int Octets => (_objets.Length + 7) / 8;

        public void Preparer(Camera yeux, MeshRenderer[] objets, Vector2 coin, float taille, int large, int haut, bool[] relevees, byte[] vus) =>
            (_yeux, _objets, _coin, _taille, _large, _haut, _relevees, _vus) = (yeux, objets, coin, taille, large, haut, relevees, vus);

        void LateUpdate() => Trier(_yeux.transform.position);

        void OnDisable() => Tout();

        /// <summary>Applique le relevé de la zone qui contient ce point.</summary>
        public void Trier(Vector3 oeil)
        {
            int i = Mathf.FloorToInt((oeil.x - _coin.x) / _taille), j = Mathf.FloorToInt((oeil.z - _coin.y) / _taille);
            int zone = i < 0 || j < 0 || i >= _large || j >= _haut || !_relevees[j * _large + i] ? -1 : j * _large + i;
            if (zone == _zone) return;
            if (zone < 0) { Tout(); _zone = -1; return; }
            _zone = zone;
            int debut = zone * Octets;
            for (int k = 0; k < _objets.Length; k++)
                if (_objets[k] != null) _objets[k].forceRenderingOff = (_vus[debut + (k >> 3)] & 1 << (k & 7)) == 0;
        }

        /// <summary>Vrai si l'objet de ce rang est dessiné en ce moment.</summary>
        public bool Montre(int rang) => !_objets[rang].forceRenderingOff;
        public MeshRenderer[] Objets => _objets;

        void Tout()
        {
            _zone = int.MinValue;
            foreach (MeshRenderer r in _objets) if (r != null) r.forceRenderingOff = false;
        }
    }
}
