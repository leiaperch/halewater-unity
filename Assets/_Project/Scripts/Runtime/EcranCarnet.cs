using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace Halewater
{
    /// <summary>Carnet : les habitants, leurs portraits et ce qui nous lie à eux ; les lettres dans un second onglet.</summary>
    public sealed partial class Ecran
    {
        const int Colonnes = 5;
        const float LargeurCase = 176f, HauteurCase = 218f, AirCase = 14f, HautCarnet = 190f, HautFiche = 84f, LargeurFiche = 680f;
        static readonly Color Ombree = new Color(0.075f, 0.082f, 0.095f), Vide = new Color(0.42f, 0.4f, 0.37f);

        sealed class Case { public Recit.Relation relation; public Button bouton; public RawImage portrait; public Text nom, inconnu; public Image cadre; public Image[] coeurs; }

        readonly List<Case> _cases = new List<Case>();
        RectTransform _planche, _fiche;
        Button _ongletGens, _ongletLettres;
        Image _traitGens, _traitLettres;
        RawImage _grandPortrait;
        Text _ficheNom, _ficheMetier, _ficheEtat, _ficheCorps, _ficheInconnu;
        Image[] _ficheCoeurs;
        Sprite _coeur;
        Action _versGens, _versLettres;

        void Onglets(Transform cadre)
        {
            (_ongletGens, _traitGens) = Onglet(cadre, "Habitants", Marge, 270f, () => _versGens());
            (_ongletLettres, _traitLettres) = Onglet(cadre, "Lettres", Marge + 330f, 200f, () => _versLettres());
            Ecrire(cadre, Vector2.zero, Vector2.zero, new Vector2(Marge, 28f), new Vector2(1500f, 66f), Petit - 2, Sourd, TextAnchor.LowerLeft).text = "1 et 2 pour changer de page, Tab pour refermer";
        }

        (Button, Image) Onglet(Transform cadre, string texte, float x, float large, Action action)
        {
            RectTransform r = Boite(cadre, texte, new Vector2(0f, 1f), new Vector2(0f, 1f), new Vector2(x, -150f), new Vector2(x + large, -70f));
            Text t = Ecrire(r, Vector2.zero, Vector2.one, Vector2.zero, Vector2.zero, 50, Color.white, TextAnchor.MiddleLeft, true);
            (t.text, t.raycastTarget) = (texte, true);
            var b = r.gameObject.AddComponent<Button>();
            b.targetGraphic = t; b.colors = Teintes(b.colors);
            b.onClick.AddListener(() => action());
            Image trait = Aplat(Boite(r, "Trait", Vector2.zero, new Vector2(1f, 0f), new Vector2(0f, -4f), Vector2.zero), Cuivre);
            return (b, trait);
        }

        static ColorBlock Teintes(ColorBlock c)
        {
            (c.normalColor, c.highlightedColor, c.selectedColor, c.pressedColor, c.fadeDuration) = (Sourd, Cuivre, Cuivre, Encre, 0.08f);
            return c;
        }

        void Habitants(Transform cadre)
        {
            _coeur = Coeur();
            _planche = Boite(cadre, "Planche", new Vector2(0f, 1f), new Vector2(0f, 1f), new Vector2(Marge, -1040f), new Vector2(1070f, -HautCarnet));
            for (int i = 0; i < Recit.Lu.relations.Length; i++) _cases.Add(Vignette(Recit.Lu.relations[i], i % Colonnes, i / Colonnes));
            _fiche = Boite(cadre, "Fiche", new Vector2(0f, 0f), new Vector2(0f, 1f), new Vector2(1150f, 60f), new Vector2(1150f + LargeurFiche, -HautFiche));
            RectTransform grand = Boite(_fiche, "Portrait", new Vector2(0f, 1f), new Vector2(0f, 1f), new Vector2(0f, -330f), new Vector2(264f, 0f));
            Aplat(grand, Ombree);
            _ficheInconnu = Ecrire(grand, Vector2.zero, Vector2.one, Vector2.zero, Vector2.zero, 120, Vide, TextAnchor.MiddleCenter, true);
            _ficheInconnu.text = "?";
            _grandPortrait = Boite(grand, "Image", Vector2.zero, Vector2.one, Vector2.zero, Vector2.zero).gameObject.AddComponent<RawImage>();
            _grandPortrait.raycastTarget = false;
            _ficheNom = Ecrire(_fiche, new Vector2(0f, 1f), Vector2.one, new Vector2(296f, -112f), Vector2.zero, 46, Encre, TextAnchor.UpperLeft, true);
            _ficheNom.lineSpacing = 0.86f;
            _ficheMetier = Ecrire(_fiche, new Vector2(0f, 1f), Vector2.one, new Vector2(296f, -196f), new Vector2(0f, -124f), Petit, Sourd, TextAnchor.UpperLeft);
            _ficheMetier.lineSpacing = 1f;
            _ficheCoeurs = Rang(_fiche, new Vector2(296f, -252f), 34f);
            _ficheEtat = Ecrire(_fiche, new Vector2(0f, 1f), Vector2.one, new Vector2(296f, -330f), new Vector2(0f, -266f), Petit, Cuivre, TextAnchor.UpperLeft);
            _ficheCorps = Ecrire(_fiche, Vector2.zero, Vector2.one, Vector2.zero, new Vector2(0f, -362f), Petit, Encre, TextAnchor.UpperLeft);
            _ficheCorps.lineSpacing = 1f;
            (_ficheCorps.verticalOverflow, _ficheCorps.resizeTextForBestFit, _ficheCorps.resizeTextMinSize, _ficheCorps.resizeTextMaxSize) = (VerticalWrapMode.Truncate, true, Petit - 6, Petit);
        }

        Case Vignette(Recit.Relation r, int colonne, int rang)
        {
            float x = colonne * (LargeurCase + AirCase), y = -rang * (HauteurCase - 8f);
            RectTransform b = Boite(_planche, r.id, new Vector2(0f, 1f), new Vector2(0f, 1f), new Vector2(x, y - HauteurCase + AirCase), new Vector2(x + LargeurCase, y));
            var c = new Case { relation = r, cadre = b.gameObject.AddComponent<Image>() };
            c.cadre.color = Color.clear;
            RectTransform vue = Boite(b, "Vue", new Vector2(0f, 1f), Vector2.one, new Vector2(4f, -138f), new Vector2(-4f, -4f));
            Aplat(vue, Ombree);
            c.inconnu = Ecrire(vue, Vector2.zero, Vector2.one, Vector2.zero, Vector2.zero, 60, Vide, TextAnchor.MiddleCenter, true);
            c.inconnu.text = "?";
            c.portrait = Boite(vue, "Image", Vector2.zero, Vector2.one, Vector2.zero, Vector2.zero).gameObject.AddComponent<RawImage>();
            // Les portraits sont en 4:5 ; la vignette n'en garde que le visage.
            (c.portrait.raycastTarget, c.portrait.uvRect) = (false, new Rect(0.06f, 0.3f, 0.88f, 0.561f));
            c.nom = Ecrire(b, new Vector2(0f, 1f), Vector2.one, new Vector2(6f, -170f), new Vector2(0f, -140f), Petit - 3, Encre, TextAnchor.MiddleLeft);
            c.coeurs = Rang(b, new Vector2(6f, -192f), 19f);
            c.bouton = b.gameObject.AddComponent<Button>();
            c.bouton.transition = Selectable.Transition.None;
            b.gameObject.AddComponent<Choisie>().Faire = () => Detailler(c);
            return c;
        }

        /// <summary>Montre la fiche dès que la vignette est choisie, à la souris, au clavier ou à la manette.</summary>
        sealed class Choisie : MonoBehaviour, IPointerEnterHandler, ISelectHandler
        {
            public Action Faire;
            public void OnPointerEnter(PointerEventData d) => EventSystem.current.SetSelectedGameObject(gameObject);
            public void OnSelect(BaseEventData d) => Faire();
        }

        Image[] Rang(Transform parent, Vector2 coin, float taille)
        {
            var r = new Image[Relations.Coeurs];
            for (int i = 0; i < r.Length; i++)
            {
                float x = coin.x + i * taille * 1.22f;
                r[i] = Boite(parent, "Cœur", new Vector2(0f, 1f), new Vector2(0f, 1f), new Vector2(x, coin.y), new Vector2(x + taille, coin.y + taille)).gameObject.AddComponent<Image>();
                (r[i].sprite, r[i].raycastTarget) = (_coeur, false);
            }
            return r;
        }

        static void Garnir(Image[] rang, int niveau) { for (int i = 0; i < rang.Length; i++) rang[i].color = i < niveau ? Cuivre : new Color(Vide.r, Vide.g, Vide.b, 0.45f); }

        /// <summary>Cœur tracé par sa courbe implicite (x² + y² - 1)³ = x²y³, bord adouci.</summary>
        static Sprite Coeur()
        {
            const int n = 64;
            var t = new Texture2D(n, n, TextureFormat.RGBA32, true) { wrapMode = TextureWrapMode.Clamp };
            for (int j = 0; j < n; j++)
                for (int i = 0; i < n; i++)
                {
                    float x = (i + 0.5f - n / 2f) / (n / 2f) * 1.22f, y = (j + 0.5f - n / 2f) / (n / 2f) * 1.22f + 0.1f, a = x * x + y * y - 1f;
                    t.SetPixel(i, j, new Color(1f, 1f, 1f, Mathf.Clamp01(0.5f - (a * a * a - x * x * y * y * y) * 7f)));
                }
            t.Apply();
            return Sprite.Create(t, new Rect(0f, 0f, n, n), Vector2.one * 0.5f, 100f);
        }

        /// <summary>Prépare les deux onglets ; les lettres ne sont que des boutons qui ouvrent un texte.</summary>
        public void Feuilleter(bool lettres, Action versGens, Action versLettres, params (string, Action)[] choix)
        {
            (_versGens, _versLettres) = (versGens, versLettres);
            _planche.gameObject.SetActive(!lettres); _fiche.gameObject.SetActive(!lettres); _listeCarnet.gameObject.SetActive(lettres);
            (_traitGens.enabled, _traitLettres.enabled) = (!lettres, lettres);
            Remplir(_listeCarnet, Corps - 2, choix);
            if (lettres) return;
            foreach (Case c in _cases)
            {
                int n = Relations.Niveau(c.relation);
                c.portrait.texture = n > 0 ? Resources.Load<Texture2D>("Portraits/" + c.relation.id) : null;
                c.portrait.enabled = c.portrait.texture != null; c.inconnu.enabled = !c.portrait.enabled;
                c.nom.text = n > 0 ? Court(Recit.Lu.Avec(c.relation.id).qui) : "Inconnu";
                c.nom.color = n > 0 ? Encre : Vide;
                foreach (Image i in c.coeurs) i.enabled = n > 0;
                Garnir(c.coeurs, n);
            }
            _boutons.Clear(); _boutons.AddRange(_cases.Select(c => c.bouton));
            Case premiere = _cases.FirstOrDefault(c => Relations.Connu(c.relation.id)) ?? _cases[0];
            EventSystem.current.SetSelectedGameObject(null);
            EventSystem.current.SetSelectedGameObject(premiere.bouton.gameObject);
        }

        /// <summary>Ouvre la fiche d'un habitant par son identifiant.</summary>
        public void Detailler(string id) => EventSystem.current.SetSelectedGameObject(_cases.Find(c => c.relation.id == id).bouton.gameObject);

        /// <summary>Nom usuel : prénom, ou titre et prénom pour ceux qu'on n'appelle pas autrement.</summary>
        public static string Court(string qui) => qui.StartsWith("La ") ? "La dame" : qui.StartsWith("Dame ") ? "Aveline" : qui.StartsWith("Maître ") || qui.StartsWith("Sœur ") ? qui : qui.Split(' ')[0];

        void Detailler(Case choisie)
        {
            foreach (Case c in _cases) c.cadre.color = c == choisie ? Cuivre : Color.clear;
            Recit.Relation r = choisie.relation;
            int n = Relations.Niveau(r);
            _grandPortrait.texture = choisie.portrait.texture; _grandPortrait.enabled = choisie.portrait.enabled; _ficheInconnu.enabled = !choisie.portrait.enabled;
            _ficheNom.text = n > 0 ? Recit.Lu.Avec(r.id).qui : "Inconnu";
            _ficheMetier.text = n > 0 ? r.metier : "";
            _ficheEtat.text = Relations.Etat(n);
            Garnir(_ficheCoeurs, n);
            string Titre(string t) => "<color=#F2B06B>" + t + "</color>\n";
            _ficheCorps.text = n == 0 ? "Vous ne vous êtes pas encore parlé." :
                Titre("Où le trouver".Replace("le", Feminin(r.id) ? "la" : "le")) + r.lieu + "\n\n" + Titre("Ce que tu sais") + string.Join("\n", Relations.Appris(r)) +
                (n > 1 ? "\n\n" + Titre("Aime") + r.aime : "");
        }

        static bool Feminin(string id) => Array.IndexOf(new[] { "mira", "ilse", "hester", "reine", "linnet", "agnes", "nell", "aveline" }, id) >= 0;
    }
}
