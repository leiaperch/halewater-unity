using UnityEditor;
using UnityEngine;

namespace Halewater.Edition
{
    /// <summary>Réglages d'import par convention de nom : normales, masques linéaires, ciel et cliché de la rue en HDR.</summary>
    public sealed class Imports : AssetPostprocessor
    {
        const string Racine = "Assets/_Project/Art/";

        public override uint GetVersion() => 3;

        void OnPreprocessTexture()
        {
            if (!assetPath.StartsWith(Racine)) return;
            var t = (TextureImporter)assetImporter;
            string nom = assetPath.ToLowerInvariant();
            if (nom.EndsWith(".hdr") || nom.EndsWith(".exr"))
            {
                bool cube = nom.Contains("_reflets");
                t.textureShape = cube ? TextureImporterShape.TextureCube : TextureImporterShape.Texture2D;
                var s = new TextureImporterSettings();
                t.ReadTextureSettings(s);
                if (cube) { s.generateCubemap = TextureImporterGenerateCubemap.FullCubemap; s.cubemapConvolution = TextureImporterCubemapConvolution.Specular; s.seamlessCubemap = true; }
                s.mipmapEnabled = cube;
                t.SetTextureSettings(s);
                t.wrapModeU = TextureWrapMode.Repeat;
                t.wrapModeV = TextureWrapMode.Clamp;
                t.filterMode = cube ? FilterMode.Trilinear : FilterMode.Bilinear;
                t.maxTextureSize = 2048;
                t.textureCompression = TextureImporterCompression.CompressedHQ;
                return;
            }
            bool normale = nom.Contains("_nor_gl") || nom.EndsWith("_normale.jpg"), masque = nom.Contains("_arm_") || nom.EndsWith("_mask.png") || nom.EndsWith("_masque.jpg");
            t.textureType = normale ? TextureImporterType.NormalMap : TextureImporterType.Default;
            t.sRGBTexture = !normale && !masque;
            t.mipmapEnabled = true;
            t.anisoLevel = 8;
            t.filterMode = FilterMode.Trilinear;
            t.wrapMode = TextureWrapMode.Repeat;
            t.maxTextureSize = 2048;
            t.textureCompression = TextureImporterCompression.CompressedHQ;
        }
    }
}
