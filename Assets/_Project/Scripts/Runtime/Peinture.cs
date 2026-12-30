using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.RenderGraphModule;
using UnityEngine.Rendering.Universal;

namespace Halewater
{
    /// <summary>Rendu peint : l'image terminée, avant l'interface, est reprise à la touche et à l'encre.</summary>
    [DisallowMultipleRendererFeature("Peinture")]
    public sealed class Peinture : ScriptableRendererFeature
    {
        public static bool Active = true;

        public Shader Nuanceur;
        [Tooltip("Rayon de la touche, en pixels pour une image de 1080 lignes")] [Range(0f, 10f)] public float Rayon = 4.5f;
        [Tooltip("Netteté des aplats")] [Range(1f, 12f)] public float Nettete = 8f;
        [Tooltip("Part de l'image reprise à la touche")] [Range(0f, 1f)] public float Force = 0.9f;
        [Tooltip("Saturation des couleurs")] [Range(0f, 2f)] public float Saturation = 1.12f;
        [Tooltip("Encre autour des silhouettes")] [Range(0f, 1f)] public float Silhouettes = 0.85f;
        [Tooltip("Encre dans les creux")] [Range(0f, 1f)] public float Creux = 0.6f;
        [Tooltip("Lumière sur les arêtes")] [Range(0f, 2f)] public float Aretes = 0.7f;
        [Tooltip("Épaisseur du trait, en pixels pour une image de 1080 lignes")] [Range(0.5f, 4f)] public float Epaisseur = 1.3f;
        [Tooltip("Teinte des ombres")] public Color Ombres = new Color(0.9f, 0.97f, 1.2f);
        [Tooltip("Teinte des lumières")] public Color Lumieres = new Color(1.05f, 1.01f, 0.95f);
        [Tooltip("Grain de la toile")] [Range(0f, 0.2f)] public float Toile = 0.016f;

        Material _matiere;
        Passe _passe;

        public override void Create() => _passe = new Passe { renderPassEvent = RenderPassEvent.AfterRenderingPostProcessing };

        public override void AddRenderPasses(ScriptableRenderer rendu, ref RenderingData donnees)
        {
            CameraType genre = donnees.cameraData.cameraType;
            if (!Active || Nuanceur == null || !donnees.cameraData.postProcessEnabled || (genre != CameraType.Game && genre != CameraType.SceneView)) return;
            if (_matiere == null) _matiere = CoreUtils.CreateEngineMaterial(Nuanceur);
            _matiere.SetVector(Passe.Touche, new Vector4(Rayon, Nettete, Force, Saturation));
            _matiere.SetVector(Passe.Trait, new Vector4(Silhouettes, Creux, Aretes, Epaisseur));
            _matiere.SetVector(Passe.Sombre, new Vector4(Ombres.r, Ombres.g, Ombres.b, Toile));
            _matiere.SetVector(Passe.Clair, new Vector4(Lumieres.r, Lumieres.g, Lumieres.b, 0f));
            _passe.Matiere = _matiere;
            _passe.ConfigureInput(ScriptableRenderPassInput.Depth);
            rendu.EnqueuePass(_passe);
        }

        protected override void Dispose(bool tout) => CoreUtils.Destroy(_matiere);

        sealed class Passe : ScriptableRenderPass
        {
            public static readonly int Touche = Shader.PropertyToID("_Touche"), Trait = Shader.PropertyToID("_Trait"), Sombre = Shader.PropertyToID("_Ombres"), Clair = Shader.PropertyToID("_Lumieres");
            static readonly int Tenseur = Shader.PropertyToID("_Tenseur"), TenseurTaille = Shader.PropertyToID("_Tenseur_TexelSize"), Peint = Shader.PropertyToID("_Peint"), PeintTaille = Shader.PropertyToID("_Peint_TexelSize");
            public Material Matiere;

            sealed class Donnees { public TextureHandle Source, Tenseur, Peint; public Material Matiere; public Vector4 Taille; }

            public Passe() => requiresIntermediateTexture = true;

            public override void RecordRenderGraph(RenderGraph graphe, ContextContainer cadre)
            {
                var vues = cadre.Get<UniversalResourceData>();
                if (vues.isActiveTargetBackBuffer || !vues.cameraDepthTexture.IsValid()) return;
                TextureHandle source = vues.activeColorTexture;
                TextureDesc plein = graphe.GetTextureDesc(source);
                plein.name = "_Peinture"; plein.msaaSamples = MSAASamples.None; plein.clearBuffer = false; plein.depthBufferBits = DepthBits.None;
                TextureDesc demi = plein;
                demi.name = "_PeintureSens"; demi.width = Mathf.Max(1, plein.width / 2); demi.height = Mathf.Max(1, plein.height / 2); demi.filterMode = FilterMode.Bilinear;
                demi.format = UnityEngine.Experimental.Rendering.GraphicsFormat.R16G16B16A16_SFloat;
                TextureHandle tenseur = graphe.CreateTexture(demi);
                demi.name = "_PeintureTouche";
                TextureHandle peint = graphe.CreateTexture(demi), sortie = graphe.CreateTexture(plein);
                Vector4 taille = new Vector4(1f / demi.width, 1f / demi.height, demi.width, demi.height);

                using (var b = graphe.AddRasterRenderPass<Donnees>("Peinture, sens", out Donnees d))
                {
                    d.Source = source; d.Matiere = Matiere;
                    b.UseTexture(source);
                    b.SetRenderAttachment(tenseur, 0);
                    b.SetRenderFunc((Donnees q, RasterGraphContext c) => Blitter.BlitTexture(c.cmd, q.Source, new Vector4(1f, 1f, 0f, 0f), q.Matiere, 0));
                }
                using (var b = graphe.AddRasterRenderPass<Donnees>("Peinture, touche", out Donnees d))
                {
                    d.Source = source; d.Tenseur = tenseur; d.Matiere = Matiere; d.Taille = taille;
                    b.UseTexture(source); b.UseTexture(tenseur); b.UseTexture(vues.cameraDepthTexture);
                    b.SetRenderAttachment(peint, 0);
                    b.AllowGlobalStateModification(true);
                    b.SetRenderFunc((Donnees q, RasterGraphContext c) =>
                    {
                        c.cmd.SetGlobalTexture(Tenseur, q.Tenseur); c.cmd.SetGlobalVector(TenseurTaille, q.Taille);
                        Blitter.BlitTexture(c.cmd, q.Source, new Vector4(1f, 1f, 0f, 0f), q.Matiere, 1);
                    });
                }
                using (var b = graphe.AddRasterRenderPass<Donnees>("Peinture, encre", out Donnees d))
                {
                    d.Source = source; d.Peint = peint; d.Matiere = Matiere; d.Taille = taille;
                    b.UseTexture(source); b.UseTexture(peint); b.UseTexture(vues.cameraDepthTexture);
                    b.SetRenderAttachment(sortie, 0);
                    b.AllowGlobalStateModification(true);
                    b.SetRenderFunc((Donnees q, RasterGraphContext c) =>
                    {
                        c.cmd.SetGlobalTexture(Peint, q.Peint); c.cmd.SetGlobalVector(PeintTaille, q.Taille);
                        Blitter.BlitTexture(c.cmd, q.Source, new Vector4(1f, 1f, 0f, 0f), q.Matiere, 2);
                    });
                }
                vues.cameraColor = sortie;
            }
        }
    }
}
