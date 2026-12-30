using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace Halewater
{
    public sealed partial class Essais
    {
        const int ToursDeCout = 3, ToursDeGain = 8, ImagesDeCout = 25, ChauffeDeCout = 8;

        /// <summary>Retire un élément du rendu à la fois et relève la durée d'image, tours entrelacés.</summary>
        IEnumerator Couts(bool gain)
        {
            Carnet.Poser(Avancee);
            foreach (string lieu in new[] { "Rue", "Taverne" })
            {
                if (lieu != "Rue") yield return Franchir(lieu);
                var pipeline = (UniversalRenderPipelineAsset)GraphicsSettings.currentRenderPipeline;
                Light soleil = FindObjectsByType<Light>(FindObjectsSortMode.None).First(l => l.type == LightType.Directional);
                LightShadows ombres = soleil.shadows;
                Renderer[] tous = FindObjectsByType<Renderer>(FindObjectsSortMode.None).Where(r => r.enabled).ToArray();
                Renderer[] Sous(params string[] racines) => tous.Where(r => racines.Contains(r.transform.root.name)).ToArray();
                Renderer[] corps = tous.Where(r => r is SkinnedMeshRenderer).ToArray(), pieces = Sous("rue", "loin", "objets", "sol", lieu.ToLowerInvariant());
                Noter(true, lieu + " racines : " + string.Join(", ", tous.GroupBy(r => r.transform.root.name).Select(g => g.Key + " " + g.Count())));
                var tri = FindFirstObjectByType<Visibilite>();
                var ambiance = FindFirstObjectByType<Ambiance>();
                void Recalculer(bool oui) { if (oui) OmbreFixe.Retirer(); else ambiance.FigerOmbres(); }
                (string nom, Action<bool> retire)[] gains =
                {
                    ("allégé", _ => { }),
                    ("comme avant", o => { Recalculer(o); tri.enabled = !o; }),
                    ("ombres recalculées", Recalculer),
                    ("décor caché dessiné", o => tri.enabled = !o)
                };
                (string nom, Action<bool> retire)[] essais = gain ? gains : new (string, Action<bool>)[]
                {
                    ("complet", _ => { }),
                    ("sans peinture", o => Peinture.Active = !o),
                    ("sans ombres", o => soleil.shadows = o ? LightShadows.None : ombres),
                    ("sans lissage", o => pipeline.msaaSampleCount = o ? 1 : 4),
                    ("sans habitants", o => Montrer(corps, !o)),
                    ("sans loin", o => Montrer(Sous("loin"), !o)),
                    ("sans rue", o => Montrer(Sous("rue"), !o)),
                    ("sans objets", o => Montrer(Sous("objets"), !o)),
                    ("sans sol", o => Montrer(Sous("sol"), !o)),
                    ("sans aucun décor", o => Montrer(pieces, !o)),
                    ("rien du tout", o => Montrer(tous, !o)),
                    ("moitié des pixels", o => pipeline.renderScale = o ? 0.7071f : 1f)
                };
                var durees = essais.Select(_ => new List<float>()).ToArray();
                var gpu = essais.Select(_ => new List<float>()).ToArray();
                var fil = essais.Select(_ => new List<float>()).ToArray();
                var lu = new FrameTiming[1];
                for (int tour = 0; tour < (gain ? ToursDeGain : ToursDeCout); tour++)
                    for (int e = 0; e < essais.Length; e++)
                    {
                        essais[e].retire(true);
                        for (int n = 0; n < ChauffeDeCout + ImagesDeCout; n++)
                        {
                            yield return null;
                            FrameTimingManager.CaptureFrameTimings();
                            if (n < ChauffeDeCout) continue;
                            durees[e].Add(Time.unscaledDeltaTime * 1000f);
                            if (FrameTimingManager.GetLatestTimings(1, lu) == 0) continue;
                            gpu[e].Add((float)lu[0].gpuFrameTime);
                            fil[e].Add((float)Math.Max(lu[0].cpuMainThreadFrameTime - lu[0].cpuMainThreadPresentWaitTime, lu[0].cpuRenderThreadFrameTime));
                        }
                        essais[e].retire(false);
                    }
                float Milieu(List<float> l) { if (l.Count == 0) return 0f; l.Sort(); return l[l.Count / 2]; }
                for (int e = 0; e < essais.Length; e++) Noter(true, FormattableString.Invariant($"{lieu} | {essais[e].nom} | image {Milieu(durees[e]):0.0} | gpu {Milieu(gpu[e]):0.0} | cpu {Milieu(fil[e]):0.0}"));
            }
        }

        static void Montrer(Renderer[] rendus, bool oui) { foreach (Renderer r in rendus) if (r != null) r.enabled = oui; }
    }
}
