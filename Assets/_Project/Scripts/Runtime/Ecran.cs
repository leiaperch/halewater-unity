using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.InputSystem.UI;
using UnityEngine.UI;

namespace Halewater
{
    /// <summary>Interface du jeu : titre, repères de marche, conversation, lecture, carnet, pause et fins.</summary>
    public sealed partial class Ecran : MonoBehaviour
    {
        public enum Vue { Rien, Titre, Marche, Dialogue, Lecture, Carnet, Pause, Fin, Chargement }

        const int Corps = 34, Petit = 27, Titres = 58, Marge = 110;
        static readonly Color Encre = new Color(0.95f, 0.92f, 0.87f), Cuivre = new Color(0.95f, 0.69f, 0.42f), Sourd = new Color(0.8f, 0.77f, 0.72f), Nuit = new Color(0.035f, 0.04f, 0.05f);

        sealed class Page { public CanvasGroup groupe; public RectTransform cadre; public float voulu; }

        readonly Dictionary<Vue, Page> _pages = new Dictionary<Vue, Page>();
        readonly List<Button> _boutons = new List<Button>();
        Font _romain, _capitales;
        Texture2D _bas, _gauche;
        Canvas _toile;
        Text _lien, _objectif, _invite, _sousTitre, _lieu, _qui, _parole, _titreTexte, _texte, _titreFin, _texteFin;
        RectTransform _reponses, _listeCarnet, _menuTitre, _menuPause;
        Image _voile;
        float _tempsLien, _tempsLieu, _tempsSousTitre, _voileVoulu, _voileDuree = 0.5f, _tempsObjectif;
        Vue _vue;

        public Vue Montree => _vue;
        public Canvas Toile => _toile;
        public bool Noir => _voile.color.a > 0.995f;
        public string Invite => _invite.text;
        public string Parole => _parole.text;

        public void Construire()
        {
            _romain = Resources.Load<Font>("Polices/Eczar"); _capitales = Resources.Load<Font>("Polices/EczarGras");
            _bas = Degrade(true); _gauche = Degrade(false);
            _toile = gameObject.AddComponent<Canvas>();
            _toile.renderMode = RenderMode.ScreenSpaceOverlay; _toile.sortingOrder = 10;
            var e = gameObject.AddComponent<CanvasScaler>();
            (e.uiScaleMode, e.referenceResolution, e.matchWidthOrHeight) = (CanvasScaler.ScaleMode.ScaleWithScreenSize, new Vector2(1920f, 1080f), 1f);
            gameObject.AddComponent<GraphicRaycaster>();
            var s = new GameObject("Saisie", typeof(EventSystem), typeof(InputSystemUIInputModule));
            s.transform.SetParent(transform.parent, false);

            Marche(); Dialogue(); Lecture(); Titre(); Pause(); Carnets(); Fin(); Chargement();
            _voile = Aplat(transform, new Color(Nuit.r * 0.3f, Nuit.g * 0.3f, Nuit.b * 0.3f, 1f));
            _voile.raycastTarget = false;
        }

        // Construction

        static Texture2D Degrade(bool vertical)
        {
            const int n = 128;
            var t = new Texture2D(vertical ? 1 : n, vertical ? n : 1, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Clamp };
            for (int i = 0; i < n; i++) { float k = 1f - i / (n - 1f); t.SetPixel(vertical ? 0 : i, vertical ? i : 0, new Color(1f, 1f, 1f, k * k * (3f - 2f * k))); }
            t.Apply();
            return t;
        }

        Page Ouvrir(Vue v)
        {
            RectTransform r = Boite(transform, v.ToString(), Vector2.zero, Vector2.one, Vector2.zero, Vector2.zero);
            var g = r.gameObject.AddComponent<CanvasGroup>();
            (g.alpha, g.interactable, g.blocksRaycasts) = (0f, false, false);
            return _pages[v] = new Page { groupe = g, cadre = r };
        }

        static RectTransform Boite(Transform parent, string nom, Vector2 ancreMin, Vector2 ancreMax, Vector2 min, Vector2 max)
        {
            var r = (RectTransform)new GameObject(nom, typeof(RectTransform)).transform;
            r.SetParent(parent, false);
            (r.anchorMin, r.anchorMax, r.offsetMin, r.offsetMax) = (ancreMin, ancreMax, min, max);
            return r;
        }

        static Image Aplat(Transform parent, Color c)
        {
            var i = Boite(parent, "Aplat", Vector2.zero, Vector2.one, Vector2.zero, Vector2.zero).gameObject.AddComponent<Image>();
            i.color = c; i.raycastTarget = false;
            return i;
        }

        void Ombre(Transform parent, Texture2D t, Vector2 ancreMin, Vector2 ancreMax, float force)
        {
            var i = Boite(parent, "Ombre", ancreMin, ancreMax, Vector2.zero, Vector2.zero).gameObject.AddComponent<RawImage>();
            (i.texture, i.color, i.raycastTarget) = (t, new Color(Nuit.r, Nuit.g, Nuit.b, force), false);
        }

        Text Ecrire(Transform parent, Vector2 ancreMin, Vector2 ancreMax, Vector2 min, Vector2 max, int taille, Color c, TextAnchor place, bool capitales = false)
        {
            var t = Boite(parent, "Texte", ancreMin, ancreMax, min, max).gameObject.AddComponent<Text>();
            (t.font, t.fontSize, t.color, t.alignment, t.lineSpacing, t.raycastTarget) = (capitales ? _capitales : _romain, taille, c, place, 1.12f, false);
            t.horizontalOverflow = HorizontalWrapMode.Wrap; t.verticalOverflow = VerticalWrapMode.Overflow;
            return t;
        }

        static RectTransform Colonne(Transform parent, Vector2 ancreMin, Vector2 ancreMax, Vector2 min, Vector2 max, float air, TextAnchor place)
        {
            RectTransform r = Boite(parent, "Colonne", ancreMin, ancreMax, min, max);
            var v = r.gameObject.AddComponent<VerticalLayoutGroup>();
            (v.spacing, v.childAlignment, v.childForceExpandHeight, v.childForceExpandWidth, v.childControlHeight, v.childControlWidth) = (air, place, false, true, true, true);
            return r;
        }

        Button Bouton(RectTransform colonne, string texte, int taille, Action action)
        {
            var o = new GameObject("Bouton", typeof(RectTransform), typeof(Text), typeof(Button));
            o.transform.SetParent(colonne, false);
            var t = o.GetComponent<Text>();
            (t.font, t.fontSize, t.color, t.text, t.lineSpacing) = (_romain, taille, Color.white, texte, 1.05f);
            t.horizontalOverflow = HorizontalWrapMode.Wrap; t.verticalOverflow = VerticalWrapMode.Overflow;
            var b = o.GetComponent<Button>();
            ColorBlock c = b.colors;
            (c.normalColor, c.highlightedColor, c.selectedColor, c.pressedColor, c.fadeDuration) = (Sourd, Cuivre, Cuivre, Encre, 0.08f);
            b.colors = c; b.targetGraphic = t;
            var trait = Boite(o.transform, "Trait", new Vector2(0f, 0f), new Vector2(0f, 1f), new Vector2(-26f, 6f), new Vector2(-22f, -4f)).gameObject.AddComponent<Image>();
            trait.color = Cuivre; trait.raycastTarget = false;
            o.AddComponent<Repere>().Trait = trait;
            b.onClick.AddListener(() => action());
            return b;
        }

        /// <summary>Trait de cuivre à gauche du choix en cours : l'état ne tient pas qu'à la couleur.</summary>
        sealed class Repere : MonoBehaviour, IPointerEnterHandler
        {
            public Image Trait;
            void Update() => Trait.enabled = EventSystem.current != null && EventSystem.current.currentSelectedGameObject == gameObject;
            public void OnPointerEnter(PointerEventData d) => EventSystem.current.SetSelectedGameObject(gameObject);
        }

        void Marche()
        {
            Page p = Ouvrir(Vue.Marche);
            Ombre(p.cadre, _gauche, new Vector2(0f, 0.86f), new Vector2(0.5f, 1f), 0.5f);
            _objectif = Ecrire(p.cadre, new Vector2(0f, 1f), new Vector2(0f, 1f), new Vector2(Marge * 0.6f, -110f), new Vector2(900f, -48f), Petit, Encre, TextAnchor.UpperLeft);
            _invite = Ecrire(p.cadre, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), new Vector2(-500f, -170f), new Vector2(500f, -120f), Petit + 3, Encre, TextAnchor.MiddleCenter);
            _sousTitre = Ecrire(p.cadre, new Vector2(0.5f, 0f), new Vector2(0.5f, 0f), new Vector2(-650f, 90f), new Vector2(650f, 190f), Petit + 3, Encre, TextAnchor.LowerCenter);
            _lieu = Ecrire(p.cadre, new Vector2(0f, 0f), new Vector2(1f, 0f), new Vector2(Marge * 0.6f, 70f), new Vector2(-Marge, 160f), Titres, Encre, TextAnchor.LowerLeft, true);
            _lien = Ecrire(p.cadre, Vector2.one, Vector2.one, new Vector2(-900f, -110f), new Vector2(-Marge * 0.6f, -48f), Petit, Cuivre, TextAnchor.UpperRight);
            foreach (Text t in new[] { _objectif, _invite, _sousTitre, _lieu, _lien }) { var o = t.gameObject.AddComponent<Shadow>(); (o.effectColor, o.effectDistance) = (new Color(0f, 0f, 0f, 0.85f), new Vector2(1.5f, -1.5f)); }
        }

        void Dialogue()
        {
            Page p = Ouvrir(Vue.Dialogue);
            Ombre(p.cadre, _bas, Vector2.zero, new Vector2(1f, 0.56f), 0.95f);
            _qui = Ecrire(p.cadre, Vector2.zero, Vector2.zero, new Vector2(Marge * 2f, 372f), new Vector2(1500f, 420f), Petit + 7, Cuivre, TextAnchor.LowerLeft, true);
            _parole = Ecrire(p.cadre, Vector2.zero, Vector2.zero, new Vector2(Marge * 2f, 230f), new Vector2(1500f, 362f), Corps, Encre, TextAnchor.UpperLeft);
            _reponses = Colonne(p.cadre, Vector2.zero, Vector2.zero, new Vector2(Marge * 2f + 30f, 40f), new Vector2(1500f, 212f), 10f, TextAnchor.UpperLeft);
        }

        void Lecture()
        {
            Page p = Ouvrir(Vue.Lecture);
            Aplat(p.cadre, new Color(Nuit.r, Nuit.g, Nuit.b, 0.86f));
            _titreTexte = Ecrire(p.cadre, new Vector2(0f, 1f), new Vector2(0f, 1f), new Vector2(Marge * 3f, -200f), new Vector2(1500f, -120f), 46, Cuivre, TextAnchor.LowerLeft, true);
            _texte = Ecrire(p.cadre, new Vector2(0f, 0f), new Vector2(0f, 1f), new Vector2(Marge * 3f, 120f), new Vector2(1390f, -235f), Corps - 2, Encre, TextAnchor.UpperLeft);
            Ecrire(p.cadre, Vector2.zero, Vector2.zero, new Vector2(Marge * 3f, 50f), new Vector2(1200f, 95f), Petit, Sourd, TextAnchor.LowerLeft).text = "E ou clic pour refermer";
        }

        void Titre()
        {
            Page p = Ouvrir(Vue.Titre);
            Ombre(p.cadre, _gauche, Vector2.zero, new Vector2(0.62f, 1f), 0.9f);
            Ecrire(p.cadre, Vector2.zero, Vector2.zero, new Vector2(Marge, 610f), new Vector2(1300f, 800f), 148, Encre, TextAnchor.LowerLeft, true).text = "Halewater";
            _menuTitre = Colonne(p.cadre, Vector2.zero, Vector2.zero, new Vector2(Marge + 34f, 250f), new Vector2(760f, 540f), 16f, TextAnchor.UpperLeft);
        }

        void Pause()
        {
            Page p = Ouvrir(Vue.Pause);
            Aplat(p.cadre, new Color(Nuit.r, Nuit.g, Nuit.b, 0.82f));
            Ecrire(p.cadre, Vector2.zero, Vector2.zero, new Vector2(Marge, 720f), new Vector2(1300f, 820f), Titres, Encre, TextAnchor.LowerLeft, true).text = "Pause";
            _menuPause = Colonne(p.cadre, Vector2.zero, Vector2.zero, new Vector2(Marge + 34f, 200f), new Vector2(900f, 670f), 16f, TextAnchor.UpperLeft);
        }

        void Carnets()
        {
            Page p = Ouvrir(Vue.Carnet);
            Aplat(p.cadre, new Color(Nuit.r, Nuit.g, Nuit.b, 0.93f));
            Onglets(p.cadre);
            Habitants(p.cadre);
            _listeCarnet = Colonne(p.cadre, Vector2.zero, new Vector2(0f, 1f), new Vector2(Marge + 34f, 90f), new Vector2(1300f, -230f), 14f, TextAnchor.UpperLeft);
        }

        void Fin()
        {
            Page p = Ouvrir(Vue.Fin);
            Aplat(p.cadre, new Color(0.012f, 0.013f, 0.016f, 1f));
            _titreFin = Ecrire(p.cadre, new Vector2(0f, 1f), new Vector2(0f, 1f), new Vector2(Marge * 3f, -300f), new Vector2(1600f, -190f), Titres, Cuivre, TextAnchor.LowerLeft, true);
            _texteFin = Ecrire(p.cadre, Vector2.zero, new Vector2(0f, 1f), new Vector2(Marge * 3f, 130f), new Vector2(1440f, -345f), Corps, Encre, TextAnchor.UpperLeft);
            Ecrire(p.cadre, Vector2.zero, Vector2.zero, new Vector2(Marge * 3f, 50f), new Vector2(1200f, 95f), Petit, Sourd, TextAnchor.LowerLeft).text = "E pour continuer";
        }

        // Affichage

        public void Montrer(Vue v)
        {
            _vue = v;
            foreach (KeyValuePair<Vue, Page> p in _pages) { bool oui = p.Key == v; p.Value.voulu = oui ? 1f : 0f; p.Value.groupe.interactable = p.Value.groupe.blocksRaycasts = oui; }
            bool souris = v != Vue.Marche && v != Vue.Rien && v != Vue.Chargement;
            Cursor.lockState = souris ? CursorLockMode.None : CursorLockMode.Locked;
            Cursor.visible = souris;
        }

        void Remplir(RectTransform colonne, int taille, params (string texte, Action action)[] choix)
        {
            foreach (Transform t in colonne) Destroy(t.gameObject);
            _boutons.Clear();
            foreach ((string texte, Action action) in choix) _boutons.Add(Bouton(colonne, texte, taille, action));
            if (_boutons.Count > 0) EventSystem.current.SetSelectedGameObject(_boutons[0].gameObject);
        }

        public void MenuTitre(params (string, Action)[] choix) => Remplir(_menuTitre, 44, choix);
        public void MenuPause(params (string, Action)[] choix) => Remplir(_menuPause, 38, choix);

        public void Dire(string qui, string texte, params (string, Action)[] choix)
        {
            (_qui.text, _parole.text) = (qui, texte);
            for (int i = 0; i < choix.Length; i++) choix[i].Item1 = (i + 1) + ".  " + choix[i].Item1;
            Remplir(_reponses, Corps - 3, choix);
        }

        public int Choix => _boutons.Count;
        public string Reponse(int i) => _boutons[i].GetComponent<Text>().text;
        public void Choisir(int i) { if (i >= 0 && i < _boutons.Count) _boutons[i].onClick.Invoke(); }
        public void ChoisirCourant() => Choisir(_boutons.FindIndex(b => b.gameObject == EventSystem.current.currentSelectedGameObject));

        /// <summary>Après un clic dans le vide, le clavier retrouve un choix sélectionné.</summary>
        void Reprendre()
        {
            if (_boutons.Count > 0 && _vue != Vue.Marche && EventSystem.current.currentSelectedGameObject == null) EventSystem.current.SetSelectedGameObject(_boutons[0].gameObject);
        }

        public void Lire(Recit.Texte t) => (_titreTexte.text, _texte.text) = (t.titre, t.corps);
        public void Conclure(string titre, string corps) => (_titreFin.text, _texteFin.text) = (titre, corps);
        public void Inviter(string texte) { if (_invite.text != texte) _invite.text = texte; }
        public void Annoncer(string lieu) { _lieu.text = lieu; _tempsLieu = 4.5f; }

        /// <summary>Prévient qu'un habitant se rapproche du joueur.</summary>
        public void Rapprocher(string texte, float duree = 5f) => (_lien.text, _tempsLien) = (texte, duree);

        public void Viser(string objectif)
        {
            if (_objectif.text == objectif) return;
            _objectif.text = objectif; _tempsObjectif = 3f;
        }

        public void SousTitrer(string qui, string texte)
        {
            string t = "<color=#F2B06B>" + qui + "</color>  " + texte;
            if (_sousTitre.text != t) _sousTitre.text = t;
            _tempsSousTitre = 0.4f;
        }

        public void SousTitrer(string qui, string texte, float duree) { SousTitrer(qui, texte); _tempsSousTitre = duree; }

        public void Voiler(bool oui, float duree) => (_voileVoulu, _voileDuree) = (oui ? 1f : 0f, duree);
        public void Voiler() => _voile.color = new Color(_voile.color.r, _voile.color.g, _voile.color.b, _voileVoulu = 1f);

        void Update()
        {
            float dt = Time.unscaledDeltaTime;
            foreach (Page p in _pages.Values) p.groupe.alpha = Mathf.MoveTowards(p.groupe.alpha, p.voulu, dt * 5f);
            Color c = _voile.color; c.a = Mathf.MoveTowards(c.a, _voileVoulu, dt / _voileDuree); _voile.color = c;
            _tempsLieu -= dt; _tempsSousTitre -= dt; _tempsObjectif -= dt;
            _lieu.color = new Color(Encre.r, Encre.g, Encre.b, Mathf.Clamp01(_tempsLieu) * Mathf.Clamp01(4.5f - _tempsLieu));
            if (_tempsSousTitre <= 0f && _sousTitre.text.Length > 0) _sousTitre.text = "";
            _sousTitre.color = new Color(Encre.r, Encre.g, Encre.b, Mathf.Clamp01(_tempsSousTitre * 4f));
            _objectif.color = Color.Lerp(Encre, Cuivre, Mathf.Clamp01(_tempsObjectif));
            _lien.color = new Color(Cuivre.r, Cuivre.g, Cuivre.b, Mathf.Clamp01(_tempsLien -= dt));
            Charger(dt);
            Reprendre();
        }
    }
}
