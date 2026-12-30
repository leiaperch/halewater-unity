using System.Collections.Generic;
using UnityEngine;

namespace Halewater
{
    /// <summary>Emploi du temps d'un habitant : son poste, ses trajets, ses bavardages et sa façon d'accueillir le joueur.</summary>
    [RequireComponent(typeof(Personnage))]
    public sealed class Habitant : MonoBehaviour
    {
        const float Allure = 0.72f, Demi = 150f, Attention = 3.2f, Gene = 0.95f, Arrivee = 0.18f;
        /// <summary>Contournement : part de l'allure gardée en faisant un pas de côté, délai avant de renoncer, serrage avant de céder le passage.</summary>
        const float PasDeCote = 0.8f, Patience = 5f, Marge = 0.15f, Serre = 0.72f, Cede = 0.6f;

        [SerializeField] string _id, _marche = "walking";
        [Tooltip("Gestes joués au poste, le premier revient le plus souvent")] [SerializeField] string[] _gestes;
        [Tooltip("Étapes de sa tournée ; vide s'il reste à son poste")] [SerializeField] Vector3[] _tournee;
        [SerializeField] float[] _lacets;
        [Tooltip("0 : toujours là ; 1 ou 2 : un passage sur deux")] [SerializeField] int _tour;
        [Tooltip("Garde son geste même quand on lui parle de loin")] [SerializeField] bool _absorbe;

        static readonly List<Habitant> Tous = new List<Habitant>();
        readonly List<Vector3> _chemin = new List<Vector3>();
        Personnage _corps;
        int _etape, _point;
        float _attente, _geste, _lacet, _silence, _vitesse, _bloque, _serre;
        CapsuleCollider _volume;
        bool _enRoute, _enDialogue;

        public string Id => _id;
        public Personnage Corps => _corps;
        public bool EnRoute => _enRoute;
        public bool Bavarde { get; private set; }
        public static IReadOnlyList<Habitant> Presents => Tous;

        public void Preparer(string id, string marche, string[] gestes, Vector3[] tournee, float[] lacets, int tour, bool absorbe) =>
            (_id, _marche, _gestes, _tournee, _lacets, _tour, _absorbe) = (id, marche, gestes, tournee, lacets, tour, absorbe);

        void Awake()
        {
            _corps = GetComponent<Personnage>();
            _volume = GetComponent<CapsuleCollider>();
            _lacet = transform.eulerAngles.y;
            if (_tour != 0 && Carnet.Passages % 2 != _tour - 1) { gameObject.SetActive(false); return; }
        }

        void OnEnable() => Tous.Add(this);
        void OnDisable() => Tous.Remove(this);

        void Start()
        {
            _corps.Jouer(_gestes[0], 1f, 0f);
            _attente = Random.Range(2f, 9f);
            _geste = Random.Range(5f, 14f);
            if (_tournee.Length > 1) _etape = Random.Range(0, _tournee.Length);
        }

        /// <summary>Fige l'habitant face au joueur pendant une conversation.</summary>
        public void Converser(bool oui)
        {
            _enDialogue = oui;
            _corps.Taire(); _corps.Ecoute = oui; _corps.Ressentir(null);
            if (oui) _corps.Jouer("breathing_idle", 1f, 0.5f);
            else { _corps.Jouer(_gestes[0], 1f, 0.7f); _attente = Random.Range(2f, 5f); _enRoute = false; }
        }

        /// <summary>Dit une réplique : la bouche suit le texte, le corps suit l'humeur. Rend la durée de la parole.</summary>
        public float Dire(string texte, string humeur = null)
        {
            _corps.Dire(texte, humeur);
            string geste = texte.TrimEnd().EndsWith("?") ? "talking_question" : humeur == "peine" || humeur == "fatigue" ? "weight_shift" : "talking";
            _corps.Jouer(_corps.Possede(geste) ? geste : "talking", humeur == "colere" ? 1.05f : 0.88f, 0.55f);
            return _corps.DureeParole;
        }

        public void Taire() { _corps.Taire(); _corps.Jouer("breathing_idle", 1f, 0.6f); }

        void Update()
        {
            Partie partie = Partie.En;
            float dt = Time.deltaTime;
            Vector3 joueur = partie != null ? partie.Joueur : Vector3.one * 999f, d = joueur - transform.position;
            float loin = new Vector2(d.x, d.z).magnitude;
            if (_enDialogue) { Viser(d, dt); _corps.Regarder(partie.Regard); return; }
            if (_tournee.Length > 1) Ceder(d, loin, dt);
            if (Bavarde) return;
            _corps.Regarder(loin < Attention && partie != null && !_absorbe ? partie.Regard : (Vector3?)null);
            if (_enRoute) Marcher(dt, d, loin); else Attendre(dt);
            transform.rotation = Quaternion.RotateTowards(transform.rotation, Quaternion.Euler(0f, _lacet, 0f), Demi * dt);
        }

        void Attendre(float dt)
        {
            _geste -= dt;
            if (_geste < 0f)
            {
                bool varie = _gestes.Length > 1 && _corps.Clip == _gestes[0];
                _corps.Jouer(varie ? _gestes[Random.Range(1, _gestes.Length)] : _gestes[0], 1f, 0.7f);
                _geste = varie ? Mathf.Max(3f, _corps.Duree - 0.7f) : Random.Range(7f, 18f);
            }
            if (_tournee.Length < 2) return;
            _attente -= dt;
            if (_attente > 0f || Partie.En == null || Partie.En.Sol == null) return;
            _etape = (_etape + 1) % _tournee.Length;
            _point = 0;
            _enRoute = Partie.En.Sol.Chemin(transform.position, _tournee[_etape], _chemin) && _chemin.Count > 0;
            if (_enRoute) _corps.Jouer(_marche, _marche == "walking" ? Allure : 1f, 0.45f);
            else _attente = 6f;
        }

        void Marcher(float dt, Vector3 versJoueur, float loin)
        {
            Vector3 v = _chemin[_point] - transform.position;
            v.y = 0f;
            if (v.magnitude < Arrivee && ++_point >= _chemin.Count) { Arriver(); return; }
            _silence -= dt;
            Vector3 gene = Devant(versJoueur, loin) ? versJoueur : Vector3.zero;
            if (gene != Vector3.zero && _silence < 0f) { _silence = 12f; Partie.En.Bousculer(this); }
            foreach (Habitant h in Tous)
            {
                Vector3 e = h.transform.position - transform.position;
                if (h != this && Devant(e, e.magnitude) && (gene == Vector3.zero || e.sqrMagnitude < gene.sqrMagnitude)) gene = e;
            }
            if (gene != Vector3.zero) { Contourner(gene, dt); return; }
            if (_bloque > 0f) { _bloque = 0f; if (!Repartir()) return; v = _chemin[0] - transform.position; v.y = 0f; }
            if (_corps.Clip != _marche) _corps.Jouer(_marche, _marche == "walking" ? Allure : 1f, 0.4f);
            _lacet = Mathf.Atan2(v.x, v.z) * Mathf.Rad2Deg;
            float ecart = Mathf.Abs(Mathf.DeltaAngle(transform.eulerAngles.y, _lacet));
            _vitesse = Mathf.MoveTowards(_vitesse, ecart > 70f ? 0.15f : _corps.Avance, 2.2f * dt);
            transform.position += Vector3.ClampMagnitude(v.normalized * (_vitesse * dt), v.magnitude);
        }

        /// <summary>Pas de côté autour de ce qui barre la route ; après un moment sans issue, l'habitant change de destination.</summary>
        void Contourner(Vector3 gene, float dt)
        {
            _bloque += dt;
            if (_bloque > Patience) { _bloque = 0f; _etape = (_etape + 1) % _tournee.Length; Repartir(); return; }
            Vector3 avant = Vector3.ProjectOnPlane(gene, Vector3.up).normalized, cote = Vector3.Cross(Vector3.up, avant);
            float sens = Vector3.Dot(cote, _chemin[_point] - transform.position) >= 0f ? 1f : -1f, pas = Mathf.Max(_corps.Avance, 0.4f) * PasDeCote * dt;
            for (int i = 0; i < 2; i++)
            {
                float s = i == 0 ? sens : -sens;
                if (!Libre(transform.position + cote * (s * 0.3f))) continue;
                if (_corps.Clip != _marche) _corps.Jouer(_marche, _marche == "walking" ? Allure : 1f, 0.3f);
                _lacet = Mathf.Atan2(cote.x * s, cote.z * s) * Mathf.Rad2Deg;
                transform.position += cote * (s * pas);
                return;
            }
            if (_vitesse > 0f) { _vitesse = 0f; _corps.Jouer("breathing_idle", 1f, 0.3f); }
        }

        /// <summary>Recalcule le trajet depuis la place atteinte ; faux si l'étape n'est plus joignable.</summary>
        bool Repartir()
        {
            _point = 0;
            _enRoute = Partie.En.Sol.Chemin(transform.position, _tournee[_etape], _chemin) && _chemin.Count > 0;
            if (!_enRoute) { _attente = 4f; _corps.Jouer(_gestes[0], 1f, 0.5f); }
            return _enRoute;
        }

        /// <summary>Serré par le joueur, il recule ; s'il n'a pas la place, il se laisse dépasser pour ne jamais fermer la rue.</summary>
        void Ceder(Vector3 versJoueur, float loin, float dt)
        {
            _serre = loin < Serre ? _serre + dt : 0f;
            if (_volume.isTrigger) { if (loin > Serre) _volume.isTrigger = false; }
            else if (_serre > Cede) _volume.isTrigger = true;
            if (_serre < Cede * 0.4f) return;
            Vector3 recul = -Vector3.ProjectOnPlane(versJoueur, Vector3.up).normalized * (0.5f * dt);
            if (Libre(transform.position + recul * (0.25f / Mathf.Max(recul.magnitude, 1e-4f)))) transform.position += recul;
        }

        static bool Libre(Vector3 p) => Partie.En.Sol.Ecart(p) < Marge;

        bool Devant(Vector3 v, float loin) => loin < Gene && Vector3.Dot(new Vector3(v.x, 0f, v.z).normalized, Vector3.ProjectOnPlane(_chemin[_point] - transform.position, Vector3.up).normalized) > 0.55f;

        void Arriver()
        {
            _enRoute = false; _vitesse = 0f;
            _lacet = _lacets[_etape];
            _attente = Random.Range(7f, 22f);
            _geste = Random.Range(3f, 8f);
            _corps.Jouer(_gestes[0], 1f, 0.5f);
        }

        void Viser(Vector3 d, float dt)
        {
            _lacet = Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg;
            transform.rotation = Quaternion.Slerp(transform.rotation, Quaternion.Euler(0f, _lacet, 0f), 1f - Mathf.Exp(-3.5f * dt));
        }

        /// <summary>Tourne deux habitants l'un vers l'autre et les fait parler, une ligne à la fois.</summary>
        public System.Collections.IEnumerator Bavarder(Habitant autre, string[] lignes)
        {
            Bavarde = autre.Bavarde = true;
            foreach (string l in lignes)
            {
                Habitant qui = l[0] == 'a' ? this : autre, ecoute = qui == this ? autre : this;
                string texte = l.Substring(2);
                ecoute.Taire();
                for (float t = qui.Dire(texte) + 0.8f; t > 0f; t -= Time.deltaTime)
                {
                    if (autre == null || Partie.En.EnPassage) yield break;
                    if (_enDialogue || autre._enDialogue) { Finir(autre); yield break; }
                    Viser(autre.transform.position - transform.position, Time.deltaTime); autre.Viser(transform.position - autre.transform.position, Time.deltaTime);
                    _corps.Regarder(autre._corps.Tete); autre._corps.Regarder(_corps.Tete);
                    Partie.En.SousTitre(qui, texte);
                    yield return null;
                }
                qui._corps.Taire();
            }
            Finir(autre);
        }

        void Finir(Habitant autre)
        {
            Bavarde = autre.Bavarde = false;
            foreach (Habitant h in new[] { this, autre }) { h._corps.Taire(); if (!h._enDialogue) h._corps.Jouer(h._gestes[0], 1f, 0.6f); h._attente = Random.Range(2f, 6f); }
        }
    }
}
