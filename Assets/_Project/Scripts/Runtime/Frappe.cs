using UnityEngine;

namespace Halewater
{
    /// <summary>Étincelles et bruit du marteau, au moment exact où il touche le fer.</summary>
    [RequireComponent(typeof(Personnage))]
    public sealed class Frappe : MonoBehaviour
    {
        const string Geste = "forge";
        const int Eclats = 26;

        [SerializeField] ParticleSystem _eclats;
        Personnage _corps;
        AudioSource _bruit;
        float _avant;

        public void Preparer(ParticleSystem eclats) => _eclats = eclats;

        void Awake()
        {
            _corps = GetComponent<Personnage>();
            _bruit = Sons.Source(_eclats.gameObject, "marteau", 0.55f, 14f);
        }

        void Update()
        {
            float t = _corps.Temps;
            if (_corps.Clip == Geste)
                foreach (float c in _corps.Coups)
                    if (_avant < c && t >= c)
                    {
                        _eclats.Emit(Eclats);
                        _bruit.pitch = Random.Range(0.94f, 1.05f);
                        _bruit.PlayOneShot(_bruit.clip, Random.Range(0.8f, 1f));
                    }
            _avant = t;
        }
    }
}
