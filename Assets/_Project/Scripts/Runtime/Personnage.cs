using System.Collections.Generic;
using UnityEngine;

namespace Halewater
{
    /// <summary>Joue les clips d'un personnage, tourne sa tête, cligne et remue la bouche. La lumière du sol voisin éclaire son corps.</summary>
    public sealed class Personnage : MonoBehaviour
    {
        const float LacetMax = 62f, TangageMax = 28f, LoinDeLOeil = 34f;
        static readonly int Cuit = Shader.PropertyToID("_Cuit");
        static readonly int Ciel = Shader.PropertyToID("_CielSoleil");
        [SerializeField] Mouvements _mouvements;
        [SerializeField] Transform[] _os;
        [SerializeField] SkinnedMeshRenderer _peau;
        [SerializeField] string _repos = "breathing_idle";
        Mouvements.Clip _clip;
        Quaternion[] _avant, _pose;
        Vector3 _hancheAvant, _hanchePose;
        MaterialPropertyBlock _bloc;
        float _temps, _vitesse = 1f, _fondu, _dureeFondu = 0.4f, _regard, _lacet, _tangage, _graine, _souplesse, _detente;
        int _phase;
        Visage _visage;
        (Transform bras, Transform avant, Transform main)[] _membres;
        Vector3? _cible;

        public bool Ecoute { get; set; }
        public float DureeParole => _visage.Duree;
        public void Dire(string texte, string humeur) { Preparer(); _visage.Dire(texte, humeur); }
        public void Ressentir(string humeur) { Preparer(); _visage.Ressentir(humeur); }
        public void Taire() { Preparer(); _visage.Taire(); }
        public string Clip => _clip?.nom;
        public float Temps => _temps;
        public float Duree => _clip?.duree ?? 0f;
        public float Taille => _mouvements.taille;
        public float[] Coups => _mouvements.coups;
        public Vector3 Tete => _os[_mouvements.tete].position + Vector3.up * 0.07f;
        public float Avance => (_clip?.avance ?? 0f) * _vitesse;
        public SkinnedMeshRenderer Peau => _peau;

        [Tooltip("Objets tenus, éclairés comme lui")] [SerializeField] Renderer[] _outils = new Renderer[0];
        public void Tenir(Renderer[] outils) => _outils = outils;

        public void Lier(Mouvements mouvements, Transform[] os, SkinnedMeshRenderer peau) => (_mouvements, _os, _peau) = (mouvements, os, peau);

        void Awake() => Preparer();

        void Preparer()
        {
            if (_pose != null) return;
            _pose = new Quaternion[_os.Length]; _avant = new Quaternion[_os.Length];
            _graine = Mathf.Repeat(transform.position.x * 3.71f + transform.position.z * 1.93f + name.Length * 0.37f, 10f);
            _phase = Mathf.FloorToInt(_graine * 10f);
            _visage = new Visage(_peau, _graine);
            _membres = Bras();
            if (_clip == null) { Jouer(_repos, 1f, 0f); _temps = Mathf.Repeat(_graine * 1.7f, Mathf.Max(_clip.duree, 0.1f)); }
        }

        public bool Possede(string clip) => _mouvements.Trouver(clip) != null;

        /// <summary>Passe à un autre clip en fondu ; ne fait rien s'il est déjà en cours.</summary>
        public void Jouer(string nom, float vitesse = 1f, float fondu = 0.4f)
        {
            _vitesse = vitesse;
            if (_clip != null && _clip.nom == nom) return;
            Mouvements.Clip c = _mouvements.Trouver(nom) ?? _mouvements.Trouver("breathing_idle") ?? _mouvements.clips[0];
            if (c == _clip) return;
            c.Deplier();
            if (_pose != null) { System.Array.Copy(_pose, _avant, _pose.Length); _hancheAvant = _hanchePose; }
            (_clip, _temps, _fondu, _dureeFondu) = (c, 0f, _pose == null || fondu <= 0f ? 1f : 0f, Mathf.Max(fondu, 0.01f));
        }

        public void Regarder(Vector3? cible) => _cible = cible;

        void LateUpdate() => Avancer(Time.deltaTime);

        /// <summary>Pose le personnage tel qu'il est à cet instant ; sert aussi aux photos prises dans l'éditeur.</summary>
        public void Avancer(float dt)
        {
            Preparer();
            _temps = Mathf.Repeat(_temps + dt * _vitesse, _clip.duree);
            _fondu = Mathf.Min(1f, _fondu + dt / _dureeFondu);
            Camera oeil = Camera.main;
            if (Application.isPlaying && oeil != null)
            {
                if (!_peau.isVisible) return;
                if ((oeil.transform.position - transform.position).sqrMagnitude > LoinDeLOeil * LoinDeLOeil && ((Time.frameCount + _phase) & 1) == 0) return;
            }
            Poser();
            Assouplir(dt);
            _visage.Avancer(dt, Ecoute);
            TournerLaTete(dt);
            Eclairer();
        }

        void Poser()
        {
            float x = _temps / _clip.duree * (_clip.images - 1);
            int a = Mathf.Min((int)x, _clip.images - 1), b = Mathf.Min(a + 1, _clip.images - 1), n = _os.Length;
            float f = x - a, k = _fondu * _fondu * (3f - 2f * _fondu);
            Quaternion[] p = _clip.poses;
            float ampleur = Balance.Contains(_clip.nom) ? BalancementGarde : 1f;
            int milieu = _clip.Milieu;
            for (int i = 0; i < n; i++)
            {
                Quaternion q = Quaternion.Lerp(p[a * n + i], p[b * n + i], f);
                if (ampleur < 1f) q = Quaternion.Slerp(p[milieu * n + i], q, ampleur);
                _pose[i] = k < 1f ? Quaternion.Slerp(_avant[i], q, k) : q;
                _os[i].localRotation = _pose[i];
            }
            _hanchePose = Vector3.Lerp(_clip.hanches[a], _clip.hanches[b], f);
            if (ampleur < 1f) _hanchePose = Vector3.Lerp(_clip.hanches[milieu], _hanchePose, ampleur);
            if (k < 1f) _hanchePose = Vector3.Lerp(_hancheAvant, _hanchePose, k);
            _os[0].localPosition = _hanchePose;
        }

        /// <summary>Gestes de repos dont le balancement d'une jambe sur l'autre est réduit.</summary>
        static readonly HashSet<string> Balance = new HashSet<string> { "breathing_idle", "weight_shift", "thinking" };
        const float BalancementGarde = 0.32f, BaisseMax = 3f;
        static readonly HashSet<string> Debout = new HashSet<string> { "breathing_idle", "unarmed_idle", "looking_around", "weight_shift", "sad_idle", "looking_distance" };
        const float CoudeDetendu = 24f, EpauleBaissee = 15f, BrasEcarte = 5f;
        const string Precis = "forge";

        (Transform, Transform, Transform)[] Bras()
        {
            var r = new List<(Transform, Transform, Transform)>();
            foreach (Transform o in _os)
            {
                string n = o.name.ToLowerInvariant();
                if (n.EndsWith("forearm") && o.childCount > 0) r.Add((o.parent, o, o.GetChild(0)));
            }
            return r.ToArray();
        }

        /// <summary>Plie un peu les coudes trop droits quand le personnage se tient debout sans rien faire.</summary>
        void Assouplir(float dt)
        {
            _souplesse = dt <= 0f ? (Debout.Contains(_clip.nom) ? 1f : 0f) : Mathf.MoveTowards(_souplesse, Debout.Contains(_clip.nom) ? 1f : 0f, dt * 2f);
            _detente = dt <= 0f ? (_clip.nom == Precis ? 0f : 1f) : Mathf.MoveTowards(_detente, _clip.nom == Precis ? 0f : 1f, dt * 2f);
            foreach ((Transform bras, Transform avant, Transform main) in _membres)
            {
                Transform epaule = bras.parent;
                Quaternion tenu = bras.rotation;
                // Les poses haussent les clavicules : elles redescendent, le bras garde sa direction.
                float cote = Mathf.Sign(Vector3.Dot(bras.position - epaule.position, transform.right));
                epaule.rotation = Quaternion.AngleAxis(-cote * EpauleBaissee * _detente, transform.forward) * epaule.rotation;
                bras.rotation = Quaternion.AngleAxis(cote * BrasEcarte * _souplesse, transform.forward) * tenu;
                if (_souplesse <= 0f) continue;
                Vector3 haut = avant.position - bras.position, bas = main.position - avant.position;
                float manque = CoudeDetendu - Vector3.Angle(haut, bas);
                if (manque > 0f) avant.rotation = Quaternion.AngleAxis(manque * _souplesse, Vector3.Cross(bas, transform.forward).normalized) * avant.rotation;
            }
        }

        void TournerLaTete(float dt)
        {
            float lacet = 0f, tangage = 0f, but = 0f;
            if (_cible is Vector3 c)
            {
                Vector3 d = transform.InverseTransformDirection(c - Tete);
                lacet = Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg; tangage = -Mathf.Atan2(d.y, new Vector2(d.x, d.z).magnitude) * Mathf.Rad2Deg;
                but = Mathf.Abs(lacet) < 115f ? 1f : 0f;
            }
            float s = 1f - Mathf.Exp(-4f * dt);
            _regard = Mathf.Lerp(_regard, but, s);
            if (but > 0f) { _lacet = Mathf.Lerp(_lacet, Mathf.Clamp(lacet, -LacetMax, LacetMax), s); _tangage = Mathf.Lerp(_tangage, Mathf.Clamp(tangage, -TangageMax, TangageMax), s); }
            Transform tete = _os[_mouvements.tete], cou = _os[_mouvements.cou];
            Vector2 geste = _visage.Tete;
            if (_regard < 0.01f) { tete.rotation = Quaternion.AngleAxis(geste.x, transform.right) * tete.rotation; return; }
            // Le clip garde un quart de son propre mouvement de tête.
            Quaternion vise = transform.rotation * Quaternion.Euler(Mathf.Min(_tangage + geste.x, _visage.Articule ? BaisseMax : TangageMax), _lacet + geste.y, Mathf.Sin(Time.time * 0.6f + _graine) * 2.5f);
            Quaternion ecart = vise * Quaternion.Inverse(Orientation(tete));
            cou.rotation = Quaternion.Slerp(Quaternion.identity, ecart, _regard * Mathf.Lerp(0.7f, 0.35f, Mathf.Abs(_lacet) / 40f)) * cou.rotation;
            ecart = vise * Quaternion.Inverse(Orientation(tete));
            tete.rotation = Quaternion.Slerp(Quaternion.identity, ecart, _regard * 0.7f) * tete.rotation;
        }

        Quaternion _repere; bool _repereLu;
        Quaternion Orientation(Transform tete)
        {
            // Pose de repos : le visage regarde vers +Z du personnage.
            if (!_repereLu) { _repere = _peau.sharedMesh.bindposes[_mouvements.tete].rotation; _repereLu = true; }
            return tete.rotation * _repere;
        }

        void Eclairer()
        {
            _bloc ??= new MaterialPropertyBlock();
            (Vector4 cuit, Vector4 ciel) = LumiereDuSol.Lire(transform.position);
            _bloc.SetVector(Cuit, cuit); _bloc.SetVector(Ciel, ciel);
            _peau.SetPropertyBlock(_bloc);
            foreach (Renderer r in _outils) r.SetPropertyBlock(_bloc);
        }
    }
}
