using UnityEngine;
using UnityEngine.Rendering;

namespace Halewater
{
    /// <summary>Lumière du lieu, partagée par tous les shaders : ciel cuit, flammes, brume et reflets de la rue.</summary>
    [ExecuteAlways]
    public sealed class Ambiance : MonoBehaviour
    {
        const int FeuxMax = 12;

        public Light Soleil;
        public Color Jour = Color.white;
        [Range(0f, 1f)] public float Pluie = 0.8f;
        [ColorUsage(false, true)] public Color Lampes = new Color(1f, 0.5f, 0.19f);
        public float ForceLampes = 1f;
        [ColorUsage(false, true)] public Color Brume = Color.grey, BrumeSoleil = Color.white;
        public float Densite = 0.006f, HauteurBrume = 14f;
        public Vector4[] Feux = new Vector4[0];
        public Cubemap Rue;
        public Vector3 Centre, Mini, Maxi;
        public float Reflets = 1f;
        public Texture2D Bruit;
        [Tooltip("Part du rendu peint dans les matières")] [Range(0f, 1f)] public float Peint = 1f;
        [Header("Pièce, pour un intérieur")]
        public Cubemap Piece;
        public Vector3 PieceCentre, PieceMini, PieceMaxi, Porte;
        public float JourDedans = 1f;

        readonly Vector4[] _feux = new Vector4[FeuxMax];

        void OnEnable() => Poser();
        void OnValidate() => Poser();
        void Start() { if (Application.isPlaying) FigerOmbres(); }
        void OnDestroy() { if (Application.isPlaying) OmbreFixe.Retirer(); }

        /// <summary>Calcule une fois l'ombre du décor, autour de la zone où l'on marche.</summary>
        public void FigerOmbres()
        {
            var lieu = FindFirstObjectByType<Lieu>();
            if (Soleil != null && lieu != null) OmbreFixe.Poser(Soleil, lieu.Sol.Etendue);
        }

        public void Poser()
        {
            if (Soleil == null) return;
            Shader.SetGlobalVector("_HJour", new Vector4(Jour.r, Jour.g, Jour.b, Pluie));
            Shader.SetGlobalVector("_HLampes", new Vector4(Lampes.r, Lampes.g, Lampes.b, ForceLampes));
            Shader.SetGlobalVector("_HBrume", new Vector4(Brume.r, Brume.g, Brume.b, Densite));
            Shader.SetGlobalVector("_HBrumeSoleil", new Vector4(BrumeSoleil.r, BrumeSoleil.g, BrumeSoleil.b, HauteurBrume));
            for (int i = 0; i < FeuxMax; i++) _feux[i] = i < Feux.Length ? Feux[i] : Vector4.zero;
            Shader.SetGlobalVectorArray("_HFeux", _feux);
            Shader.SetGlobalFloat("_HFeuxNombre", Mathf.Min(Feux.Length, FeuxMax));
            Shader.SetGlobalVector("_HBoite", Centre);
            Shader.SetGlobalVector("_HBoiteMin", Mini);
            Shader.SetGlobalVector("_HBoiteMax", Maxi);
            Shader.SetGlobalVector("_HReflets", new Vector4(Reflets, 0f, 0f, 0f));
            Shader.SetGlobalVector("_HSoleilDir", -Soleil.transform.forward);
            Shader.SetGlobalTexture("_HRue", Rue != null ? Rue : CoreUtils.blackCubeTexture);
            Shader.SetGlobalVector("_HRue_HDR", new Vector4(1f, 1f, 0f, 0f));
            Shader.SetGlobalTexture("_HBruit", Bruit);
            Shader.SetGlobalFloat("_HPeint", Peint);
            bool piece = PieceMaxi != PieceMini;
            Shader.SetGlobalVector("_HPieceCentre", new Vector4(PieceCentre.x, PieceCentre.y, PieceCentre.z, piece ? 1f : 0f));
            Shader.SetGlobalVector("_HPieceMin", PieceMini);
            Shader.SetGlobalVector("_HPieceMax", PieceMaxi);
            Shader.SetGlobalVector("_HPiecePorte", new Vector4(Porte.x, Porte.y, Porte.z, JourDedans));
            Shader.SetGlobalTexture("_HPiece", Piece != null ? Piece : CoreUtils.blackCubeTexture);
        }
    }
}
