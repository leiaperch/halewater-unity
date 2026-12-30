using System.Collections.Generic;
using UnityEngine;

namespace Halewater
{
    /// <summary>Mouvements du visage : bouche calée sur les lettres de la réplique, humeur, paupières et sourcils. N'utilise que les formes que le modèle possède déjà.</summary>
    public sealed class Visage
    {
        const float Lettre = 0.058f, Virgule = 0.24f, Fin = 0.42f, Suspens = 0.8f, DureeCligne = 0.16f, LevresJointes = 9f;

        /// <summary>Poids des formes pour une humeur, en pourcentage, et inclinaison de tête en degrés.</summary>
        readonly struct Humeur
        {
            public readonly float sourire, leve, fronce, paupiere, baisse;
            public Humeur(float sourire, float leve, float fronce, float paupiere, float baisse) => (this.sourire, this.leve, this.fronce, this.paupiere, this.baisse) = (sourire, leve, fronce, paupiere, baisse);
        }

        static readonly Humeur Neutre = new Humeur(10f, 0f, 0f, 4f, 0f);
        static readonly Dictionary<string, Humeur> Humeurs = new Dictionary<string, Humeur>
        {
            ["joie"] = new Humeur(46f, 14f, 0f, 12f, -2f), ["peine"] = new Humeur(0f, 60f, 6f, 26f, 6f), ["colere"] = new Humeur(0f, 0f, 68f, 14f, 3f),
            ["inquiet"] = new Humeur(0f, 48f, 26f, 2f, 1f), ["fatigue"] = new Humeur(2f, 20f, 0f, 34f, 5f), ["surprise"] = new Humeur(6f, 74f, 0f, 0f, -3f)
        };

        readonly SkinnedMeshRenderer _peau;
        readonly int _bouche, _gauche, _droite, _sourireG, _sourireD, _leve, _fronceG, _fronceD, _moue, _rond, _scelle;
        readonly float _graine;
        string _texte = "";
        float[] _instants = new float[0];
        Humeur _humeur = Neutre;
        float _temps, _machoire, _arrondi, _avance, _sourire, _haut, _fronce, _paupiere, _cligne, _prochain, _accent, _detour, _detourLacet, _detourTangage;
        int _lettre;
        bool _suspens;

        public Visage(SkinnedMeshRenderer peau, float graine)
        {
            (_peau, _graine, _prochain) = (peau, graine, 1f + graine * 0.3f);
            int I(string n) => peau.sharedMesh.GetBlendShapeIndex(n);
            (_bouche, _gauche, _droite, _sourireG, _sourireD) = (I("jawOpen"), I("eyeBlink_L"), I("eyeBlink_R"), I("mouthSmile_L"), I("mouthSmile_R"));
            (_leve, _fronceG, _fronceD, _moue, _rond, _scelle) = (I("browInnerUp"), I("browDown_L"), I("browDown_R"), I("mouthPucker"), I("mouthFunnel"), I("mouthClose"));
        }

        /// <summary>Vrai si le modèle a une bouche mobile.</summary>
        public bool Articule => _bouche >= 0;
        public bool Parle => _lettre < _texte.Length;
        public float Duree => _instants.Length == 0 ? 0f : _instants[_instants.Length - 1];
        /// <summary>Hochement, tête baissée et regard qui se détourne, en degrés.</summary>
        public Vector2 Tete { get; private set; }

        public void Dire(string texte, string humeur)
        {
            Ressentir(humeur, texte.TrimEnd().EndsWith("?"));
            (_texte, _temps, _lettre) = (texte.ToLowerInvariant(), 0f, 0);
            _instants = new float[_texte.Length];
            float t = 0.15f;
            for (int i = 0; i < _texte.Length; i++)
            {
                char c = _texte[i];
                t += c == '…' ? Suspens : c == ',' || c == ':' || c == ';' ? Virgule : c == '.' || c == '?' || c == '!' ? Fin : Lettre;
                _instants[i] = t;
            }
        }

        public void Ressentir(string humeur, bool question = false)
        {
            _humeur = humeur != null && Humeurs.TryGetValue(humeur, out Humeur h) ? h : Neutre;
            if (question) _humeur = new Humeur(_humeur.sourire, Mathf.Max(_humeur.leve, 38f), _humeur.fronce * 0.6f, _humeur.paupiere * 0.6f, _humeur.baisse - 1.5f);
        }

        public void Taire() => _lettre = _texte.Length;

        public void Avancer(float dt, bool ecoute)
        {
            (float ouvre, float arrondi, float avance, float etire) = Articuler(dt);
            _machoire = Vers(_machoire, ouvre, 20f, dt); _arrondi = Vers(_arrondi, arrondi, 16f, dt); _avance = Vers(_avance, avance, 16f, dt);
            float t = Time.time + _graine, frisson = Mathf.PerlinNoise(t * 0.35f, _graine) - 0.5f;
            _sourire = Vers(_sourire, _humeur.sourire * (0.85f + 0.5f * frisson) + etire, 5f, dt);
            _haut = Vers(_haut, _humeur.leve + _accent * 26f + Mathf.Max(0f, frisson) * 16f, 7f, dt);
            _fronce = Vers(_fronce, _humeur.fronce * (0.9f + 0.4f * frisson) + (_suspens ? 14f : 0f), 6f, dt);
            _paupiere = Vers(_paupiere, _humeur.paupiere + (_suspens ? 20f : 0f), 6f, dt);
            _accent = Mathf.MoveTowards(_accent, 0f, dt * 2.6f);
            Cligner(dt);
            Detourner(dt, ecoute);
            float ferme = Mathf.Max(_paupiere, Mathf.Sin(Mathf.Clamp01(_cligne / DureeCligne) * Mathf.PI) * 100f);
            Poser(_bouche, _machoire); Poser(_rond, _arrondi); Poser(_moue, _avance);
            Poser(_scelle, LevresJointes * Mathf.Clamp01(1f - _machoire / 6f));
            Poser(_gauche, ferme); Poser(_droite, ferme);
            // Un visage n'est jamais tout à fait symétrique.
            Poser(_sourireG, _sourire); Poser(_sourireD, _sourire * 0.84f);
            Poser(_leve, _haut); Poser(_fronceG, _fronce); Poser(_fronceD, _fronce * 0.9f);
            Tete = new Vector2(_humeur.baisse + _accent * 4.5f + (_suspens ? 7f : 0f) + _detourTangage, _detourLacet + frisson * 3f);
        }

        (float, float, float, float) Articuler(float dt)
        {
            _suspens = false;
            if (!Parle) return (0f, 0f, 0f, 0f);
            _temps += dt;
            while (_lettre < _texte.Length && _instants[_lettre] < _temps) { _lettre++; if (_lettre < _texte.Length && _lettre > 1 && Ponctue(_texte[_lettre - 1])) _accent = 1f; }
            if (!Parle) return (0f, 0f, 0f, 0f);
            char c = _texte[_lettre], suivante = _lettre + 1 < _texte.Length ? _texte[_lettre + 1] : ' ';
            _suspens = c == '…';
            float force = 0.8f + 0.4f * Mathf.PerlinNoise(_temps * 1.7f, _graine);
            (float o, float r, float a, float e) = Forme(c, suivante);
            return (o * force, r * force, a * force, e * force);
        }

        /// <summary>Ouverture, arrondi, avancée des lèvres et étirement pour une lettre française.</summary>
        static (float, float, float, float) Forme(char c, char suivante)
        {
            switch (c)
            {
                case 'a': case 'à': case 'â': return suivante == 'u' ? (17f, 30f, 12f, 0f) : (32f, 0f, 0f, 3f);
                case 'o': case 'ô': case 'œ': return suivante == 'u' ? (10f, 14f, 42f, 0f) : (20f, 34f, 10f, 0f);
                case 'u': case 'ù': case 'û': case 'w': return (9f, 10f, 46f, 0f);
                case 'e': case 'é': case 'è': case 'ê': case 'ë': return (18f, 0f, 0f, 7f);
                case 'i': case 'î': case 'ï': case 'y': return (11f, 0f, 0f, 14f);
                case 'm': case 'b': case 'p': return (0f, 0f, 9f, 0f);
                case 'f': case 'v': return (3f, 0f, 0f, 4f);
                case 'j': case 'g': return (9f, 14f, 16f, 0f);
                case ' ': case '\'': case '’': case '-': return (6f, 0f, 0f, 0f);
                default: return Ponctue(c) || c == '…' ? (0f, 0f, 0f, 0f) : (9f, 0f, 0f, 2f);
            }
        }

        static bool Ponctue(char c) => c == ',' || c == '.' || c == '?' || c == '!' || c == ':' || c == ';';

        void Cligner(float dt)
        {
            _prochain -= dt;
            if (_prochain < 0f) { _cligne = DureeCligne; _prochain = Random.value < 0.18f ? 0.3f : Random.Range(1.8f, 5.4f); }
            _cligne = Mathf.Max(0f, _cligne - dt);
        }

        /// <summary>Personne ne fixe son interlocuteur sans arrêt : le regard s'échappe un instant, plus souvent quand on parle.</summary>
        void Detourner(float dt, bool ecoute)
        {
            _detour -= dt;
            if (_detour < -Mathf.Lerp(2.6f, 5.5f, Mathf.Repeat(_graine + _temps * 0.31f, 1f)) * (ecoute ? 1.5f : 1f)) _detour = Random.Range(0.5f, 1.3f);
            bool ailleurs = _detour > 0f;
            float cote = Mathf.Repeat(_graine * 7f, 1f) > 0.5f ? 1f : -1f;
            _detourLacet = Vers(_detourLacet, ailleurs ? cote * 15f : 0f, 6f, dt);
            _detourTangage = Vers(_detourTangage, ailleurs ? 5f : 0f, 6f, dt);
        }

        void Poser(int forme, float poids) { if (forme >= 0) _peau.SetBlendShapeWeight(forme, Mathf.Clamp(poids, 0f, 100f)); }
        static float Vers(float a, float b, float vitesse, float dt) => Mathf.Lerp(a, b, 1f - Mathf.Exp(-vitesse * dt));
    }
}
