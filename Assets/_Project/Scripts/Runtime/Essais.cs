using System;
using System.Collections;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Text;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.SceneManagement;
using Vue = Halewater.Ecran.Vue;

namespace Halewater
{
    /// <summary>Partie jouée toute seule jusqu'à une fin, lancée par -recette ; son coupé, partie du joueur intacte, compte rendu dans le dossier -sortie.</summary>
    public sealed partial class Essais : MonoBehaviour
    {
        const float DelaiTrajet = 90f, Allure = 3.4f, Coin = 0.3f;
        const int ImagesParSeconde = 30;

        public static bool EnCours { get; } = Environment.GetCommandLineArgs().Contains("-recette");

        readonly StringBuilder _rapport = new StringBuilder();
        readonly Dictionary<string, int> _dits = new Dictionary<string, int>();
        readonly List<float> _temps = new List<float>();
        readonly List<Vector3> _chemin = new List<Vector3>();
        string _sortie;
        int _echecs, _photo;

        public static void Preparer(GameObject hote)
        {
            if (!EnCours) return;
            Carnet.Garder = false;
            Application.runInBackground = true;
            QualitySettings.vSyncCount = 0;
            InputSystem.settings.backgroundBehavior = InputSettings.BackgroundBehavior.IgnoreFocus;
            hote.AddComponent<Essais>();
        }

        static string Option(string nom) { string[] a = Environment.GetCommandLineArgs(); int i = Array.IndexOf(a, nom); return i < 0 ? "" : a[i + 1]; }

        IEnumerator Start()
        {
            _un = this;
            _sortie = Option("-sortie");
            bool mesure = Environment.GetCommandLineArgs().Contains("-libre");
            Application.targetFrameRate = mesure ? -1 : ImagesParSeconde;
            Application.logMessageReceived += (m, pile, t) => { if (t == LogType.Exception || t == LogType.Error) Noter(false, m + " " + pile.Split('\n')[0]); if (t == LogType.Exception && pile.Contains(nameof(Essais))) Finir(); };
            yield return new WaitForSecondsRealtime(3f);
            yield return Photo("titre");
            Partie.En.Commencer();
            yield return new WaitForSecondsRealtime(1.5f);
            yield return Photo("prologue");
            Partie.En.Passer();
            yield return new WaitForSecondsRealtime(2.5f);
            yield return Photo("arrivee");
            if (Option("-cible") == "maison") { yield return ChezSoi(); Finir(); yield break; }
            if (Option("-cible") == "fins") { yield return Fins(); Finir(); yield break; }
            if (Option("-cible") == "couts" || Option("-cible") == "gain") { yield return Couts(Option("-cible") == "gain"); Finir(); yield break; }
            if (Option("-cible") == "mesure") { yield return Mesurer(); Finir(); yield break; }
            string avant = "";
            int sur = 0;
            while (Partie.En.Ecran.Montree != Vue.Fin)
            {
                Recit.Objectif o = Recit.Lu.Courant;
                sur = o.texte == avant ? sur + 1 : 0;
                if (sur > 4) { Noter(false, "objectif bloqué : " + o.texte + " | faits " + string.Join(",", Carnet.Faits)); break; }
                avant = o.texte;
                yield return Rejoindre(o);
            }
            Noter(Partie.En.Ecran.Montree == Vue.Fin, "une fin est atteinte : " + Carnet.Faits.LastOrDefault(f => f.StartsWith("fin")));
            yield return new WaitForSecondsRealtime(1f);
            yield return Photo("fin");
            Finir();
        }

        void Finir()
        {
            _temps.Sort();
            if (_temps.Count > 0) _rapport.AppendLine(string.Format(CultureInfo.InvariantCulture, "image au p95 : {0:0.0} ms, médiane {1:0.0} ms, {2} images", _temps[Mathf.CeilToInt(0.95f * _temps.Count) - 1] * 1000f, _temps[_temps.Count / 2] * 1000f, _temps.Count));
            _rapport.AppendLine(_echecs == 0 ? "TOUT EST BON" : _echecs + " ÉCHECS");
            File.WriteAllText(Path.Combine(_sortie, "rapport.txt"), _rapport.ToString());
            Application.Quit(_echecs);
        }

        void Noter(bool bon, string quoi) { if (!bon) _echecs++; _rapport.AppendLine((bon ? "ok     " : "ÉCHEC  ") + quoi); File.WriteAllText(Path.Combine(_sortie, "rapport.txt"), _rapport.ToString()); }

        static Essais _un;
        public static IEnumerator Cliche(string nom) => _un.Photo(nom);

        IEnumerator Photo(string nom)
        {
            ScreenCapture.CaptureScreenshot(Path.Combine(_sortie, (_photo++).ToString("00") + "_" + nom + ".png"));
            yield return null; yield return null;
        }

        IEnumerator Rejoindre(Recit.Objectif o)
        {
            string ici = SceneManager.GetActiveScene().name;
            if (ici != o.scene && ici != "Rue") yield return Franchir("Rue");
            if (o.scene != "Rue" && SceneManager.GetActiveScene().name != o.scene) yield return Franchir(o.scene);
            yield return Photo(o.scene.ToLowerInvariant());
            if (o.cible == "") yield break;
            Interactif i = Partie.En.Choses.FirstOrDefault(c => c != null && c.isActiveAndEnabled && c.Id == o.cible);
            if (i == null) { Noter(false, o.cible + " introuvable dans " + o.scene); yield break; }
            yield return Aller(i);
            if (Partie.En.Cible == null || Partie.En.Cible.Id != o.cible) { Noter(false, o.cible + " hors de portée, vu : " + Partie.En.Cible?.Id); yield break; }
            Partie.En.Agir();
            yield return new WaitForSecondsRealtime(1.6f);
            yield return Photo(o.cible);
            if (i.Sorte == Interactif.Genre.Lire) { Partie.En.Passer(); yield return new WaitForSecondsRealtime(0.4f); Noter(true, "lu : " + o.cible); yield break; }
            int tours = 0;
            while (Partie.En.Ecran.Montree == Vue.Dialogue && tours++ < 60)
            {
                Ecran e = Partie.En.Ecran;
                int choix = tours > 40 ? e.Choix - 1 : Enumerable.Range(0, e.Choix).OrderBy(k => _dits.TryGetValue(o.cible + e.Reponse(k), out int n) ? n : 0).First();
                string dit = o.cible + e.Reponse(choix);
                _dits[dit] = _dits.TryGetValue(dit, out int m) ? m + 1 : 1;
                e.Choisir(choix);
                yield return new WaitForSecondsRealtime(0.3f);
            }
            if (Partie.En.Ecran.Montree == Vue.Marche)
            {
                yield return new WaitForSecondsRealtime(0.5f);
                Partie.En.Feuilleter(false); Partie.En.Ecran.Detailler(o.cible);
                yield return new WaitForSecondsRealtime(0.5f);
                yield return Photo("carnet_" + o.cible);
                Partie.En.Feuilleter(true);
                yield return new WaitForSecondsRealtime(0.4f);
                if (o.cible == "hester") yield return Photo("lettres");
                Partie.En.Ecran.Choisir(Partie.En.Ecran.Choix - 1);
                Noter(Partie.En.Ecran.Montree == Vue.Marche, "carnet refermé après " + o.cible);
            }
            Noter(tours < 60, "conversation avec " + o.cible + ", " + tours + " répliques");
        }

        IEnumerator Franchir(string scene)
        {
            Interactif porte = Partie.En.Choses.First(c => c != null && c.Sorte == Interactif.Genre.Porte && c.Id == scene);
            yield return Aller(porte);
            if (Partie.En.Cible != porte || porte.Refus != null) { Noter(false, "porte vers " + scene + " hors de portée ou fermée, vu : " + Partie.En.Cible?.Id); yield return Photo("blocage"); }
            else Partie.En.Agir();
            float t = 0f;
            while (SceneManager.GetActiveScene().name != scene && (t += Time.unscaledDeltaTime) < 40f) yield return null;
            while (Partie.En.EnPassage) yield return null;
            Noter(SceneManager.GetActiveScene().name == scene, "passage vers " + scene + ", " + t.ToString("0.0") + " s");
            yield return new WaitForSecondsRealtime(1.4f);
        }

        static float Plat(Vector3 v) => new Vector2(v.x, v.z).magnitude;

        IEnumerator Aller(Interactif but)
        {
            Joueur j = Partie.En.Corps;
            Vector3 place = but.Abord(Partie.En.Sol, j.transform.position);
            if (!Partie.En.Sol.Chemin(j.transform.position, place, _chemin)) { Noter(false, "pas de chemin vers " + but.Id); yield break; }
            float t = 0f;
            foreach (Vector3 p in _chemin.ToArray())
                while (true)
                {
                    Vector3 v = p - j.transform.position; v.y = 0f;
                    if (v.magnitude < Coin || but.Sorte != Interactif.Genre.Parler && Plat(but.Point - j.transform.position) < but.Portee * 0.6f) break;
                    j.Impose = v.normalized * Mathf.Min(Allure, 1.2f + v.magnitude * 2f);
                    j.Viser(j.Yeux.transform.position + v.normalized * 3f);
                    _temps.Add(Time.unscaledDeltaTime);
                    if ((t += Time.deltaTime) > DelaiTrajet) { j.Impose = null; Noter(false, "bloqué vers " + but.Id + " en " + j.transform.position.ToString("0.00")); yield return Photo("blocage"); yield break; }
                    yield return null;
                }
            j.Impose = Vector3.zero;
            j.Viser(but.Point);
            yield return new WaitForSecondsRealtime(1.1f);
            for (float a = 0f; a < DelaiVisee && Partie.En.Cible != but; a += Time.unscaledDeltaTime) yield return null;
            j.Impose = null; j.Viser(null);
        }
    }
}
