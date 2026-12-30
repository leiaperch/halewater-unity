using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using Vue = Halewater.Ecran.Vue;

namespace Halewater
{
    /// <summary>Essais courts lancés par -cible maison ou -cible fins : ils partent d'une partie déjà avancée.</summary>
    public sealed partial class Essais
    {
        const string Avancee = "cle,entree,lettre1,julian1,mira1,onguent,mains,lysandre1,ilse1,hester1,berceuse,reine,voir_reine";
        const float Pose = 0.6f, DelaiVisee = 8f;
        const int Alternances = 8, ImagesParTour = 40, ImagesDeChauffe = 6;

        static void Tout() { foreach (Recit.Relation r in Recit.Lu.relations) foreach (Recit.Noeud n in Recit.Lu.Avec(r.id).noeuds) Carnet.Entendre(r.id, n.id); }

        IEnumerator ChezSoi()
        {
            Carnet.Poser(Avancee);
            yield return Franchir("Maison");
            yield return Photo("maison_vide");
            Interactif De(string id) => Partie.En.Choses.First(c => c != null && c.Id == id);
            string[] places = Recit.Lu.places.Select(p => p.id).ToArray();

            for (Recit.Pli p; (p = Recit.Lu.Arrive) != null;)
            {
                yield return Aller(De("courrier")); Partie.En.Agir();
                yield return new WaitForSecondsRealtime(Pose);
                Noter(Partie.En.Ecran.Montree == Vue.Lecture && Carnet.A(p.id), "courrier : " + p.titre);
                if (Partie.En.Ecran.Montree != Vue.Lecture) break;
                Partie.En.Passer();
                yield return new WaitForSecondsRealtime(Pose);
            }
            yield return Photo("trouvailles");
            Noter(De("courrier").Absent, "plus rien sous la porte");
            Tout(); Partie.En.Recevoir("");

            for (int tour = 0; tour < 2; tour++)
                foreach (string place in places)
                {
                    yield return Aller(De(place));
                    if (Partie.En.Cible?.Id != place) { Noter(false, place + " hors de portée, vu : " + Partie.En.Cible?.Id); continue; }
                    if (tour == 0 && place == places[0]) { Partie.En.Agir(); Partie.En.Quitter(); }
                    Partie.En.Agir(); Partie.En.Ecran.Choisir(tour);
                    yield return new WaitForSecondsRealtime(Pose + 0.4f);
                    Recit.Objet[] ceux = Recit.Lu.objets.Where(o => o.place == place).ToArray();
                    int sortis = ceux.Count(o => Carnet.Expose(o.id));
                    Noter(sortis == 1 && Carnet.Expose(ceux[tour].id), place + " garni, tour " + (tour + 1) + ", " + sortis + " objet");
                    yield return Photo(place + (tour + 1));
                    Partie.En.Quitter();
                }
            yield return Aller(De("lit")); Partie.En.Agir(); Partie.En.Ecran.Choisir(2);
            Noter(!Recit.Lu.objets.Any(o => o.place == "lit" && Carnet.Expose(o.id)), "le lit se vide");
            Partie.En.Quitter();
            yield return Aller(De("oreiller")); Partie.En.Agir();
            yield return new WaitForSecondsRealtime(1f);
            while (Partie.En.EnPassage) yield return null;
            yield return new WaitForSecondsRealtime(2f);
            Noter(Partie.En.Ecran.Montree == Vue.Marche, "réveil");
            yield return Franchir("Rue"); yield return Franchir("Maison");
            Noter(FindFirstObjectByType<Foyer>().GetComponentsInChildren<Transform>().Count(t => Carnet.Expose(t.name)) == 4, "les objets restent en place au retour");
            yield return Photo("maison_garnie");
        }

        /// <summary>Durée d'image avec et sans rendu peint, en alternance pour que la charge du poste pèse autant des deux côtés.</summary>
        IEnumerator Mesurer()
        {
            Carnet.Poser(Avancee);
            foreach (string lieu in new[] { "Rue", "Taverne" })
            {
                if (lieu != "Rue") yield return Franchir(lieu);
                List<float> avec = new List<float>(), sans = new List<float>();
                for (int tour = 0; tour < Alternances * 2; tour++)
                {
                    Peinture.Active = tour % 2 == 0;
                    for (int n = 0; n < ImagesParTour + ImagesDeChauffe; n++)
                    {
                        yield return null;
                        if (n >= ImagesDeChauffe) (Peinture.Active ? avec : sans).Add(Time.unscaledDeltaTime * 1000f);
                    }
                }
                Peinture.Active = true;
                avec.Sort(); sans.Sort();
                float Rang(List<float> l, float part) => l[Mathf.CeilToInt(part * l.Count) - 1];
                Noter(true, FormattableString.Invariant($"{lieu} {Screen.width}x{Screen.height} : peint médiane {Rang(avec, 0.5f):0.0} ms, p95 {Rang(avec, 0.95f):0.0} ms ; sans médiane {Rang(sans, 0.5f):0.0} ms, p95 {Rang(sans, 0.95f):0.0} ms"));
            }
        }

        /// <summary>Rejoue la dernière conversation avec Julian une fois par fin, depuis le même état.</summary>
        IEnumerator Fins()
        {
            Carnet.Poser(Avancee);
            yield return Franchir("Recensement");
            string depart = Carnet.Copie;
            Interactif julian = Partie.En.Choses.First(c => c != null && c.Id == "julian");
            yield return Aller(julian);
            foreach (Recit.Texte fin in Recit.Lu.fins)
            {
                Carnet.Copie = depart;
                Partie.En.Marcher();
                yield return Aller(julian);
                if (Partie.En.Cible != julian) { Noter(false, "Julian hors de portée"); yield break; }
                Partie.En.Agir();
                int tours = 0;
                while (Partie.En.Ecran.Montree == Vue.Dialogue && tours++ < 30)
                {
                    Partie.En.Ecran.Choisir(Vers(Partie.En.Noeud, fin.id));
                    yield return new WaitForSecondsRealtime(0.3f);
                }
                yield return new WaitForSecondsRealtime(1.6f);
                Noter(Partie.En.Ecran.Montree == Vue.Fin && Carnet.A(fin.id), fin.titre + " (" + fin.id + "), " + tours + " répliques");
                yield return Photo(fin.id);
            }
        }

        /// <summary>Réponse visible qui mène à la fin voulue par le moins de répliques.</summary>
        static int Vers(Recit.Noeud depart, string fin)
        {
            Recit.Dialogue d = Recit.Lu.Avec("julian");
            Recit.Reponse[] ici = depart.reponses.Where(r => Carnet.Vrai(r.si)).ToArray();
            int Distance(Recit.Reponse r)
            {
                var file = new Queue<(Recit.Reponse, int)>(); var vus = new HashSet<string>();
                file.Enqueue((r, 0));
                while (file.Count > 0)
                {
                    (Recit.Reponse q, int n) = file.Dequeue();
                    if (q.pose == fin) return n;
                    if (string.IsNullOrEmpty(q.va) || !vus.Add(q.va)) continue;
                    foreach (Recit.Reponse s in Recit.Suivant(d, q.va).reponses.Where(x => Carnet.Vrai(x.si))) file.Enqueue((s, n + 1));
                }
                return int.MaxValue;
            }
            return Array.IndexOf(ici, ici.OrderBy(Distance).First());
        }
    }
}
