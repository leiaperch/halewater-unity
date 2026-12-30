using UnityEngine;

namespace Halewater
{
    /// <summary>Sons rangés dans Resources/Sons : ambiance du lieu, musique, pas, voix brèves.</summary>
    public sealed class Sons : MonoBehaviour
    {
        const float Fondu = 1.2f, VolumeMusique = 0.16f, VolumePas = 0.32f;
        AudioSource _fond, _musique, _pas, _coup, _voix;
        float _voulu, _musiqueVoulue, _marche;

        public static AudioClip Lire(string nom) => Resources.Load<AudioClip>("Sons/" + nom);

        /// <summary>Source placée dans le décor, qui faiblit avec la distance.</summary>
        public static AudioSource Source(GameObject o, string nom, float volume, float portee)
        {
            var s = o.AddComponent<AudioSource>();
            (s.clip, s.volume, s.playOnAwake, s.spatialBlend, s.rolloffMode, s.minDistance, s.maxDistance) = (Lire(nom), volume, false, 1f, AudioRolloffMode.Linear, 1.2f, portee);
            return s;
        }

        void Awake()
        {
            AudioSource Plate(bool boucle) { var s = gameObject.AddComponent<AudioSource>(); (s.loop, s.playOnAwake, s.volume) = (boucle, false, 0f); return s; }
            (_fond, _musique, _pas, _coup, _voix) = (Plate(true), Plate(true), Plate(true), Plate(false), Plate(false));
            _musique.clip = Lire("musique"); _pas.clip = Lire("pas_pave");
            _coup.volume = _voix.volume = 1f;
            _musique.Play(); _pas.Play();
        }

        public void Ambiance(string nom, float volume, bool musique)
        {
            if (_fond.clip == null || _fond.clip.name != nom) { _fond.clip = Lire(nom); _fond.volume = 0f; _fond.Play(); }
            (_voulu, _musiqueVoulue) = (volume, musique ? VolumeMusique : 0f);
        }

        public void Marcher(float vitesse) => _marche = Mathf.Clamp01(vitesse / 1.9f);
        public void Coup(string nom, float volume = 0.6f) => _coup.PlayOneShot(Lire(nom), volume);

        public void Parler(string nom, float volume = 0.8f)
        {
            _voix.Stop();
            _voix.clip = Lire(nom);
            if (_voix.clip == null) return;
            _voix.volume = volume; _voix.Play();
        }

        void Update()
        {
            float d = Time.unscaledDeltaTime / Fondu;
            _fond.volume = Mathf.MoveTowards(_fond.volume, _voulu, d);
            _musique.volume = Mathf.MoveTowards(_musique.volume, _musiqueVoulue, d * 0.3f);
            _pas.volume = Mathf.MoveTowards(_pas.volume, _marche * VolumePas, d * 6f);
            _pas.pitch = 0.9f + 0.25f * _marche;
        }
    }
}
