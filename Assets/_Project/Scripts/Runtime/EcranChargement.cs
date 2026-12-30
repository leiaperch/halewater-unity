using UnityEngine;
using UnityEngine.UI;

namespace Halewater
{
    /// <summary>Écran de chargement : une vue du lieu où l'on va, son nom, une phrase sur la ville et l'avancée réelle.</summary>
    public sealed partial class Ecran
    {
        const float ZoomParSeconde = 0.012f;

        RawImage _vueLieu;
        Text _nomCharge, _phrase;
        Image _avancee;
        float _charge, _chargeVoulue;

        void Chargement()
        {
            Page p = Ouvrir(Vue.Chargement);
            Aplat(p.cadre, new Color(0.012f, 0.013f, 0.016f, 1f));
            _vueLieu = Boite(p.cadre, "Vue du lieu", new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), new Vector2(-1290f, -726f), new Vector2(1290f, 726f)).gameObject.AddComponent<RawImage>();
            (_vueLieu.color, _vueLieu.raycastTarget) = (new Color(0.82f, 0.82f, 0.82f, 1f), false);
            var a = _vueLieu.gameObject.AddComponent<AspectRatioFitter>();
            (a.aspectMode, a.aspectRatio) = (AspectRatioFitter.AspectMode.EnvelopeParent, 16f / 9f);
            Ombre(p.cadre, _bas, Vector2.zero, new Vector2(1f, 0.55f), 0.96f);
            _nomCharge = Ecrire(p.cadre, Vector2.zero, Vector2.zero, new Vector2(Marge, 190f), new Vector2(1500f, 290f), 76, Encre, TextAnchor.LowerLeft, true);
            _phrase = Ecrire(p.cadre, Vector2.zero, Vector2.zero, new Vector2(Marge, 108f), new Vector2(1500f, 180f), Petit + 3, Encre, TextAnchor.UpperLeft);
            Image fond = Aplat(Boite(p.cadre, "Avancée", Vector2.zero, new Vector2(1f, 0f), new Vector2(Marge, 70f), new Vector2(-Marge, 74f)), new Color(Encre.r, Encre.g, Encre.b, 0.22f));
            _avancee = Aplat(fond.transform, Cuivre);
        }

        /// <summary>Affiche le lieu de destination tout de suite, sans fondu : le voile s'en charge.</summary>
        public void Partir(string scene)
        {
            Recit.Chargement c = System.Array.Find(Recit.Lu.chargements, x => x.scene == scene);
            (_nomCharge.text, _phrase.text) = (c.titre, c.phrases[Random.Range(0, c.phrases.Length)]);
            _vueLieu.texture = Resources.Load<Texture2D>("Lieux/" + scene);
            _vueLieu.transform.localScale = Vector3.one;
            _charge = _chargeVoulue = 0f;
            foreach (Page p in _pages.Values) p.groupe.alpha = 0f;
            Montrer(Vue.Chargement);
            _pages[Vue.Chargement].groupe.alpha = 1f;
        }

        public void Avancer(float part) => _chargeVoulue = part;
        public bool Rempli => _charge > 0.995f;

        void Charger(float dt)
        {
            if (_vue != Vue.Chargement) return;
            _charge = Mathf.MoveTowards(_charge, _chargeVoulue, dt * 1.6f);
            _avancee.rectTransform.anchorMax = new Vector2(_charge, 1f);
            _vueLieu.transform.localScale += Vector3.one * (ZoomParSeconde * Mathf.Min(dt, 0.05f));
        }
    }
}
