using UnityEngine;

namespace Halewater
{
    /// <summary>Marche et regard en première personne.</summary>
    [RequireComponent(typeof(CharacterController))]
    public sealed class Joueur : MonoBehaviour
    {
        const float VitesseMarche = 1.9f, VitesseCourse = 4f, Reactivite = 9f, Gravite = 20f, Collage = 2f;
        const float DegresParPixel = 0.022f, DegresManche = 26f * 5f, LimiteVerticale = 82f, HauteurMarche = 0.2f, PenteMax = 38f, Pas = 0.76f, AmplitudePas = 0.018f;

        [SerializeField] Camera _yeux;
        [SerializeField] float _hauteurYeux = 1.6f;

        CharacterController _corps;
        Commandes _commandes;
        Vector3 _vitesse;
        float _lacet, _tangage, _chute, _parcouru;
        Vector3? _vise;

        /// <summary>Vrai quand un écran ou une conversation retient le joueur.</summary>
        public bool Fige { get; set; }
        public Commandes Commandes => _commandes;
        public Camera Yeux => _yeux;
        public float Sensibilite { get; set; } = 1f;
        /// <summary>Marche imposée par les essais, dans le repère du monde.</summary>
        public Vector3? Impose { get; set; }
        public float Allure { get; private set; }

        void Awake()
        {
            _corps = GetComponent<CharacterController>();
            (_corps.stepOffset, _corps.slopeLimit) = (HauteurMarche, PenteMax);
            _commandes = new Commandes();
            _lacet = transform.eulerAngles.y;
        }

        void OnDestroy() => _commandes.Dispose();

        /// <summary>Place le joueur sans qu'il traverse le décor.</summary>
        public void Placer(Vector3 place, float lacet, float tangage = 0f)
        {
            _corps.enabled = false;
            transform.position = place;
            (_lacet, _tangage, _vitesse, _chute) = (lacet, tangage, Vector3.zero, 0f);
            _corps.enabled = true;
        }

        /// <summary>Tourne doucement le regard vers un point ; null rend la main.</summary>
        public void Viser(Vector3? point) => _vise = point;

        void Update()
        {
            float dt = Time.deltaTime;
            if (_vise is Vector3 c)
            {
                Vector3 r = c - _yeux.transform.position;
                float s = 1f - Mathf.Exp(-4f * dt);
                _lacet = Mathf.LerpAngle(_lacet, Mathf.Atan2(r.x, r.z) * Mathf.Rad2Deg, s);
                _tangage = Mathf.Lerp(_tangage, -Mathf.Atan2(r.y, new Vector2(r.x, r.z).magnitude) * Mathf.Rad2Deg, s);
            }
            else if (!Fige)
            {
                Vector2 d = (_commandes.Souris * DegresParPixel * 2f + _commandes.Manche * (DegresManche * dt)) * Sensibilite;
                _lacet += d.x;
                _tangage = Mathf.Clamp(_tangage - d.y, -LimiteVerticale, LimiteVerticale);
            }
            Vector2 e = Fige ? Vector2.zero : Vector2.ClampMagnitude(_commandes.Bouger, 1f);
            Vector3 voulue = Quaternion.Euler(0f, _lacet, 0f) * new Vector3(e.x, 0f, e.y) * (_commandes.Courir && e.y > 0.1f ? VitesseCourse : VitesseMarche);
            if (Impose is Vector3 force) voulue = force;
            _vitesse = Vector3.Lerp(_vitesse, voulue, 1f - Mathf.Exp(-Reactivite * dt));
            _chute = _corps.isGrounded ? -Collage : _chute - Gravite * dt;
            Vector3 avant = transform.position;
            _corps.Move((_vitesse + Vector3.up * _chute) * dt);
            Vector3 fait = transform.position - avant;
            fait.y = 0f;
            _parcouru += fait.magnitude;
            Allure = fait.magnitude / Mathf.Max(dt, 0.001f);
        }

        void LateUpdate()
        {
            float bal = AmplitudePas * Mathf.Clamp01(_vitesse.magnitude / VitesseMarche), phase = _parcouru / Pas * Mathf.PI;
            transform.rotation = Quaternion.Euler(0f, _lacet, 0f);
            _yeux.transform.localPosition = new Vector3(Mathf.Sin(phase) * bal * 0.6f, _hauteurYeux - Mathf.Abs(Mathf.Cos(phase)) * bal, 0f);
            _yeux.transform.localRotation = Quaternion.Euler(_tangage, 0f, 0f);
        }
    }
}
