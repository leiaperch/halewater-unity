using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.SceneManagement;
using Vue = Halewater.Ecran.Vue;

namespace Halewater
{
    /// <summary>Fil de la partie : passe d'une scène à l'autre, ouvre les conversations et les lettres, enregistre.</summary>
    public sealed partial class Partie : MonoBehaviour
    {
        const string Rue = "Rue", Maison = "Maison", Taverne = "Taverne";
        /// <summary>L'écran d'accueil regarde la grand-rue dans l'axe du couchant.</summary>
        static readonly Vector3 VueTitre = new Vector3(-6f, 0.02f, -4.3f);
        const float LacetTitre = 275f;
        const float LectureMin = 1.7f, Angle = 34f, Recul = 3.4f, DelaiChoix = 0.25f, PauseBavardage = 25f, PorteeVoix = 7f, DureeBousculade = 3f;
        const string Prologue = "Tu avais six ans quand ta famille a quitté Halewater, de nuit, sans prévenir personne.\n\nVingt ans plus tard, ton parent est mort et la maison te revient. Elle est restée fermée tout ce temps. La rivière a débordé à l'automne, et la serrure n'a pas tenu.\n\nLe courrier du notaire finit par une ligne à la main : la clé est chez le forgeron.";

        public static Partie En { get; private set; }

        Ecran _ecran;
        Sons _sons;
        Joueur _joueur;
        Lieu _lieu;
        Interactif[] _choses = new Interactif[0];
        Interactif _cible;
        Habitant _avec;
        Recit.Dialogue _dialogue;
        Dictionary<string, Dictionary<string, string>> _heurts;
        float _depuis, _bavardage = 8f;
        bool _enPassage, _titre = true, _prologue;
        Vue _retour;
        int _lienAvant;

        public Grille Sol { get; private set; }
        public Vector3 Joueur => _joueur.transform.position;
        public Vector3 Regard => _joueur.Yeux.transform.position - Vector3.up * 0.06f;
        public Ecran Ecran => _ecran;
        public Joueur Corps => _joueur;
        public Interactif Cible => _cible;
        public Interactif[] Choses => _choses;
        public bool EnPassage => _enPassage;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Naitre()
        {
            var o = new GameObject("Partie");
            DontDestroyOnLoad(o);
            En = o.AddComponent<Partie>();
        }

        void Awake()
        {
            En = this;
            Essais.Preparer(gameObject);
            Carnet.Relire();
            _sons = gameObject.AddComponent<Sons>();
            var e = new GameObject("Ecran", typeof(RectTransform));
            e.transform.SetParent(transform, false);
            _ecran = e.AddComponent<Ecran>();
            _ecran.Construire();
            Reglages();
            _heurts = Heurts.Lire();
            SceneManager.sceneLoaded += (s, m) => Installer(s.name);
            _ecran.Voiler();
            Installer(SceneManager.GetActiveScene().name);
            Accueil();
        }

        void Installer(string scene)
        {
            _joueur = FindFirstObjectByType<Joueur>();
            _lieu = FindFirstObjectByType<Lieu>();
            _choses = FindObjectsByType<Interactif>(FindObjectsSortMode.None);
            if (_lieu == null || _joueur == null) return;
            Sol = _lieu.Sol;
            Sol.Assainir(_joueur.GetComponent<CharacterController>());
            _joueur.Sensibilite = PlayerPrefs.GetFloat("sensibilite", 1f);
            _sons.Ambiance(_lieu.Bruit, _lieu.Volume, scene == Taverne || _titre);
        }

        void Accueil()
        {
            _titre = true;
            _joueur.Fige = true;
            _joueur.Placer(VueTitre, LacetTitre);
            _ecran.Voiler(false, 1.6f);
            _ecran.Montrer(Vue.Titre);
            var choix = new List<(string, Action)>();
            if (Carnet.Existe && Carnet.Faits.Count > 0) choix.Add(("Continuer", Continuer));
            choix.Add(("Commencer", Commencer));
            choix.Add(("Quitter", Application.Quit));
            _ecran.MenuTitre(choix.ToArray());
        }

        public void Commencer()
        {
            Carnet.Vider();
            _titre = false; _prologue = true;
            _ecran.Conclure("Le retour", Prologue);
            _ecran.Montrer(Vue.Fin);
            _depuis = 0f;
        }

        void Continuer()
        {
            _titre = false;
            if (Carnet.Scene == SceneManager.GetActiveScene().name) Entrer("");
            else StartCoroutine(Passer(Carnet.Scene, false));
        }

        void Entrer(string de)
        {
            Lieu.Arrivee a = _lieu.Depuis(de);
            _joueur.Placer(a.place, a.lacet);
            bool chezSoi = SceneManager.GetActiveScene().name == Maison;
            if (chezSoi) Carnet.Poser("entree");
            _ecran.Annoncer(_lieu.Titre);
            Marcher();
            if (chezSoi && Recit.Lu.Arrive != null) _ecran.Rapprocher("Du courrier a été glissé sous la porte.");
            _ecran.Voiler(false, 0.7f);
            string scene = SceneManager.GetActiveScene().name;
            _sons.Ambiance(_lieu.Bruit, _lieu.Volume, scene == Taverne);
            Carnet.Scene = scene; Carnet.Ecrire();
        }

        IEnumerator Passer(string scene, bool porte = true)
        {
            _enPassage = true; _joueur.Fige = true;
            string de = SceneManager.GetActiveScene().name;
            if (porte) _sons.Coup("porte_grince");
            _ecran.Inviter("");
            _ecran.Voiler(true, 0.45f);
            while (!_ecran.Noir) yield return null;
            if (scene == Rue) Carnet.Passages++;
            yield return Charger(scene);
            _enPassage = false;
            Entrer(de);
        }

        /// <summary>Montre l'écran de chargement, charge la scène dans son dos et ne la découvre qu'une fois prête.</summary>
        IEnumerator Charger(string scene)
        {
            _ecran.Partir(scene);
            _ecran.Voiler(false, 0.25f);
            AsyncOperation o = SceneManager.LoadSceneAsync(scene);
            o.allowSceneActivation = false;
            float fin = Time.unscaledTime + (Essais.EnCours ? 0f : LectureMin);
            // Unity s'arrête à 0,9 tant que la scène n'est pas activée.
            while (o.progress < 0.9f || !_ecran.Rempli || Time.unscaledTime < fin) { _ecran.Avancer(o.progress / 0.9f); yield return null; }
            if (Essais.EnCours) yield return Essais.Cliche("chargement_" + scene.ToLowerInvariant());
            _ecran.Voiler(true, 0.25f);
            while (!_ecran.Noir) yield return null;
            o.allowSceneActivation = true;
            yield return o;
            yield return null;
        }

        public void Marcher()
        {
            _joueur.Fige = false; _joueur.Viser(null);
            _ecran.Montrer(Vue.Marche);
            _ecran.Viser(Recit.Lu.Courant?.texte ?? "");
        }

        void Update()
        {
            if (_joueur == null || _enPassage) return;
            _depuis += Time.unscaledDeltaTime;
            Commandes c = _joueur.Commandes;
            _sons.Marcher(_ecran.Montree == Vue.Marche ? _joueur.Allure : 0f);
            switch (_ecran.Montree)
            {
                case Vue.Marche:
                    Chercher();
                    if (_cible != null && c.Agir) Agir();
                    else if (c.Pause) Pauser();
                    else if (c.Carnet) Feuilleter(false);
                    Bavarder();
                    break;
                case Vue.Dialogue:
                    if (_depuis < DelaiChoix) break;
                    if (c.Chiffre >= 0) _ecran.Choisir(c.Chiffre);
                    else if (c.Valider) _ecran.ChoisirCourant();
                    else if (c.Pause) Quitter();
                    break;
                case Vue.Lecture:
                    if (_depuis > DelaiChoix && (c.Agir || c.Pause)) Refermer();
                    break;
                case Vue.Carnet:
                    if (c.Pause || c.Carnet) Marcher(); else if (c.Chiffre == 0 || c.Chiffre == 1) Feuilleter(c.Chiffre == 1); else if (c.Valider) _ecran.ChoisirCourant();
                    break;
                case Vue.Pause:
                    if (c.Pause) Reprendre(); else if (c.Valider) _ecran.ChoisirCourant();
                    break;
                case Vue.Titre:
                    if (c.Valider) _ecran.ChoisirCourant();
                    break;
                case Vue.Fin:
                    if (_depuis > 1f && (c.Agir || c.Pause)) Tourner();
                    break;
            }
        }

        // Repérer et agir

        void Chercher()
        {
            Transform o = _joueur.Yeux.transform;
            Interactif mieux = null;
            float note = float.MaxValue;
            foreach (Interactif i in _choses)
            {
                if (i == null || !i.isActiveAndEnabled || i.Absent) continue;
                Vector3 d = i.Point - o.position;
                float a = Vector3.Angle(o.forward, d), plat = new Vector2(d.x, d.z).magnitude;
                if (plat > i.Portee || a > Angle + (plat < 1f ? 20f : 0f)) continue;
                if (a + plat * 8f < note) { note = a + plat * 8f; mieux = i; }
            }
            _cible = mieux;
            _ecran.Inviter(mieux == null ? "" : mieux.Refus ?? _joueur.Commandes.ToucheAgir + "   " + mieux.Invite);
        }

        public void Agir()
        {
            if (_cible == null || _cible.Refus != null) return;
            switch (_cible.Sorte)
            {
                case Interactif.Genre.Porte: StartCoroutine(Passer(_cible.Id)); break;
                case Interactif.Genre.Lire: OuvrirTexte(_cible.Id, Vue.Marche); Carnet.Poser(_cible.Id); break;
                case Interactif.Genre.Arranger: Arranger(Array.Find(Recit.Lu.places, p => p.id == _cible.Id)); break;
                case Interactif.Genre.Dormir: StartCoroutine(Dormir()); break;
                case Interactif.Genre.Courrier: string pli = Recit.Lu.Arrive.id; OuvrirTexte(pli, Vue.Marche); Carnet.Poser(pli); FindFirstObjectByType<Foyer>().Montrer(); break;
                default: Parler(_cible); break;
            }
        }

        void OuvrirTexte(string id, Vue retour)
        {
            _retour = retour; _depuis = 0f; _joueur.Fige = true;
            _ecran.Lire(Recit.Lu.Ecrit(id));
            _ecran.Montrer(Vue.Lecture);
        }

        /// <summary>Referme la page lue ou tourne celle du début, comme la touche d'action.</summary>
        public void Passer() { if (_ecran.Montree == Vue.Lecture) Refermer(); else if (_ecran.Montree == Vue.Fin) Tourner(); }

        void Refermer() { if (_retour == Vue.Carnet) Feuilleter(true); else { Marcher(); Recevoir(""); } }

        void Parler(Interactif i)
        {
            _avec = i.GetComponent<Habitant>();
            _dialogue = Recit.Lu.Avec(i.Id);
            _lienAvant = Relations.Niveau(Recit.Lu.Liens(i.Id));
            _joueur.Fige = true;
            _avec.Converser(true);
            _ecran.Inviter("");
            _ecran.Montrer(Vue.Dialogue);
            Dire(Recit.Debut(_dialogue));
        }

        /// <summary>Réplique à l'écran.</summary>
        public Recit.Noeud Noeud { get; private set; }

        void Dire(Recit.Noeud n)
        {
            Noeud = n; _depuis = 0f;
            _joueur.Viser(_avec.Corps.Tete - Vector3.up * 0.12f);
            Carnet.Entendre(_dialogue.id, n.id);
            StopCoroutine(nameof(Taire)); StartCoroutine(nameof(Taire), _avec.Dire(n.texte, n.humeur) + 0.2f);
            if (_dialogue.id == "bran") _sons.Parler("marmonne_0" + UnityEngine.Random.Range(1, 9), 0.5f);
            _ecran.Dire(_dialogue.qui, n.texte, n.reponses.Where(r => Carnet.Vrai(r.si)).Select(r => (r.texte, (Action)(() => Repondre(r)))).ToArray());
        }

        IEnumerator Taire(float delai) { yield return new WaitForSeconds(delai); if (_avec != null) _avec.Taire(); }

        void Repondre(Recit.Reponse r)
        {
            Carnet.Poser(r.pose);
            Recit.Texte fin = Array.Find(Recit.Lu.fins, f => f.id == r.pose);
            if (fin != null) { Quitter(); Conclure(fin); }
            else if (string.IsNullOrEmpty(r.va)) Quitter();
            else Dire(Recit.Suivant(_dialogue, r.va));
        }

        public void Quitter()
        {
            StopCoroutine(nameof(Taire));
            if (_avec != null) _avec.Converser(false);
            _avec = null;
            Marcher();
            if (_dialogue == null) return;
            int niveau = Relations.Niveau(Recit.Lu.Liens(_dialogue.id));
            Recevoir(niveau > _lienAvant ? _dialogue.qui + " : " + Relations.Etat(niveau).ToLowerInvariant() + "\nTab pour ouvrir le carnet" : "");
        }

        void Conclure(Recit.Texte fin)
        {
            _joueur.Fige = true; _depuis = 0f; _prologue = false;
            _ecran.Conclure(fin.titre, string.Join("\n\n", new[] { fin.corps }.Concat(Recit.Lu.suites.Where(s => Carnet.Vrai(s.si)).Select(s => s.corps))));
            _ecran.Montrer(Vue.Fin);
        }

        void Tourner()
        {
            if (_prologue) { _prologue = false; Entrer(""); return; }
            Carnet.Vider();
            StartCoroutine(Recommencer());
        }

        IEnumerator Recommencer()
        {
            _enPassage = true; _titre = true;
            _ecran.Voiler(true, 0.6f);
            while (!_ecran.Noir) yield return null;
            yield return Charger(Rue);
            _enPassage = false;
            Accueil();
        }

        // Écrans

        void Pauser()
        {
            _joueur.Fige = true; Time.timeScale = 0f; AudioListener.pause = true;
            _ecran.Montrer(Vue.Pause);
            Menu();
        }

        void Menu() => _ecran.MenuPause(
            ("Reprendre", Reprendre),
            ("Volume : " + Mathf.RoundToInt(AudioListener.volume * 100f) + " %", () => Regler("volume", AudioListener.volume, 0.25f, 0f)),
            ("Sensibilité de la souris : " + Mathf.RoundToInt(_joueur.Sensibilite * 100f) + " %", () => Regler("sensibilite", _joueur.Sensibilite, 0.25f, 0.5f)),
            ("Revenir au titre", () => { Lever(); StartCoroutine(Recommencer()); }),
            ("Quitter le jeu", Application.Quit));

        /// <summary>Monte la valeur d'un cran et repart du bas une fois en haut.</summary>
        void Regler(string cle, float valeur, float cran, float bas)
        {
            float haut = cle == "volume" ? 1f : 2f;
            PlayerPrefs.SetFloat(cle, valeur + cran > haut + 0.01f ? bas : valeur + cran);
            Reglages();
            Menu();
        }

        void Reglages()
        {
            AudioListener.volume = Essais.EnCours ? 0f : PlayerPrefs.GetFloat("volume", 0.75f);
            if (_joueur != null) _joueur.Sensibilite = PlayerPrefs.GetFloat("sensibilite", 1f);
        }

        static void Lever() { Time.timeScale = 1f; AudioListener.pause = false; }
        void Reprendre() { Lever(); Marcher(); }

        public void Feuilleter(bool lettres)
        {
            _joueur.Fige = true;
            var lignes = Recit.Lu.Papiers.Where(t => Carnet.A(t.id)).Select(t => (t.titre, (Action)(() => OuvrirTexte(t.id, Vue.Carnet)))).ToList();
            lignes.Add(("Refermer le carnet", Marcher));
            _ecran.Feuilleter(lettres, () => Feuilleter(false), () => Feuilleter(true), lettres ? lignes.ToArray() : new (string, Action)[0]);
            _ecran.Montrer(Vue.Carnet);
        }

        // Vie de la rue

        public void SousTitre(Habitant h, string texte)
        {
            if (_ecran.Montree == Vue.Marche && (h.transform.position - Joueur).magnitude < PorteeVoix) _ecran.SousTitrer(Prenom(h.Id), texte);
        }

        static string Prenom(string id) => Ecran.Court(Recit.Lu.Avec(id).qui);

        /// <summary>Le joueur barre la route d'un passant, qui le lui dit.</summary>
        public void Bousculer(Habitant h)
        {
            if (_ecran.Montree != Vue.Marche || !_heurts.TryGetValue(h.Id, out Dictionary<string, string> mots)) return;
            KeyValuePair<string, string> m = mots.ElementAt(UnityEngine.Random.Range(0, mots.Count));
            _sons.Parler("bousculades/" + m.Value);
            _ecran.SousTitrer(Prenom(h.Id), m.Key, DureeBousculade);
        }

        void Bavarder()
        {
            _bavardage -= Time.deltaTime;
            if (_bavardage > 0f) return;
            _bavardage = 2f;
            foreach (Recit.Bavardage b in Recit.Lu.bavardages)
            {
                Habitant x = Habitant.Presents.FirstOrDefault(h => h.Id == b.a), y = Habitant.Presents.FirstOrDefault(h => h.Id == b.b);
                if (x == null || y == null || x.EnRoute || y.EnRoute || x.Bavarde || (x.transform.position - y.transform.position).magnitude > 2.6f) continue;
                StartCoroutine(x.Bavarder(y, b.lignes));
                _bavardage = PauseBavardage;
                return;
            }
        }
    }
}
