using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Experimental.Rendering;
using UnityEngine.Rendering;

namespace Halewater
{
    /// <summary>Ombre du soleil sur le décor immobile, dessinée une fois par lieu à trois finesses ; les habitants gardent l'ombre calculée à chaque image.</summary>
    public static class OmbreFixe
    {
        const int Rangs = 3, TailleMax = 8192;
        const float NoyauDoux = 2.5f, PenteMateriel = 2.5f;
        // Finesse au sol et portée de chaque carte, reprises des trois cascades du pipeline.
        static readonly float[] Texels = { 0.013f, 0.04f, 0.1f }, Portees = { 9f, 27f, 60f };
        static readonly ShaderTagId LightMode = new ShaderTagId("LightMode"), PasseOmbre = new ShaderTagId("ShadowCaster");
        static readonly RenderTexture[] Cartes = new RenderTexture[Rangs];
        static readonly List<(MeshRenderer rendu, ShadowCastingMode mode)> Retires = new List<(MeshRenderer, ShadowCastingMode)>();

        /// <summary>Dessine les cartes du lieu puis retire son décor des ombres recalculées.</summary>
        public static void Poser(Light soleil, Bounds marche)
        {
            Retirer();
            var decor = new List<MeshRenderer>();
            foreach (MeshRenderer r in Object.FindObjectsByType<MeshRenderer>(FindObjectsSortMode.None))
                if (r.enabled && r.shadowCastingMode != ShadowCastingMode.Off && r.GetComponentInParent<Habitant>() == null && r.GetComponentInParent<Foyer>() == null && !r.name.StartsWith("Courrier")) decor.Add(r);
            if (decor.Count == 0) return;
            Bounds tout = decor[0].bounds;
            foreach (MeshRenderer r in decor) tout.Encapsulate(r.bounds);
            Quaternion sens = soleil.transform.rotation;
            Matrix4x4 regard = Matrix4x4.Scale(new Vector3(1f, 1f, -1f)) * Matrix4x4.Rotate(Quaternion.Inverse(sens));
            Bounds profondeur = Vu(tout, regard);
            var matrices = new Matrix4x4[Rangs];
            var cmd = new CommandBuffer { name = "Ombre fixe" };
            for (int k = 0; k < Rangs; k++)
            {
                Bounds zone = marche;
                zone.Expand(Portees[k] * 2f);
                zone.SetMinMax(Vector3.Max(zone.min, tout.min), Vector3.Min(zone.max, tout.max));
                Bounds b = Vu(zone, regard);
                float texel = Mathf.Max(Texels[k], Mathf.Max(b.size.x, b.size.y) / TailleMax);
                int large = Mathf.CeilToInt(b.size.x / texel), haut = Mathf.CeilToInt(b.size.y / texel);
                Matrix4x4 projection = Matrix4x4.Ortho(b.min.x, b.min.x + large * texel, b.min.y, b.min.y + haut * texel, -profondeur.max.z - 1f, -profondeur.min.z + 1f);
                var forme = new RenderTextureDescriptor(large, haut, GraphicsFormat.None, GraphicsFormat.D16_UNorm) { shadowSamplingMode = ShadowSamplingMode.CompareDepths };
                var carte = new RenderTexture(forme) { name = "Ombre fixe " + k, filterMode = FilterMode.Bilinear, wrapMode = TextureWrapMode.Clamp, hideFlags = HideFlags.HideAndDontSave };
                carte.Create();
                Cartes[k] = carte;
                cmd.SetRenderTarget(carte);
                cmd.ClearRenderTarget(true, false, Color.clear);
                cmd.SetViewProjectionMatrices(regard, projection);
                cmd.SetGlobalVector("_ShadowBias", new Vector4(-soleil.shadowBias * texel * NoyauDoux, -soleil.shadowNormalBias * texel * NoyauDoux, 0f, 0f));
                cmd.SetGlobalVector("_LightDirection", -soleil.transform.forward);
                cmd.SetGlobalDepthBias(1f, PenteMateriel);
                foreach (MeshRenderer r in decor)
                {
                    int passe = Passe(r.sharedMaterial);
                    if (passe >= 0) cmd.DrawMesh(r.GetComponent<MeshFilter>().sharedMesh, r.localToWorldMatrix, r.sharedMaterial, 0, passe);
                }
                cmd.SetGlobalDepthBias(0f, 0f);
                cmd.SetGlobalTexture("_HFixe" + k, carte);
                matrices[k] = VersCarte(projection * regard);
                cmd.SetGlobalVector("_HFixeTaille" + k, new Vector4(1f / large, 1f / haut, large, haut));
                Debug.Log("[Halewater] Ombre fixe " + k + " : " + large + "x" + haut + ", " + (texel * 100f).ToString("0.0") + " cm, " + decor.Count + " objets");
            }
            Graphics.ExecuteCommandBuffer(cmd);
            cmd.Release();
            Shader.SetGlobalMatrixArray("_HFixeVers", matrices);
            Shader.SetGlobalVector("_HFixePortee", new Vector4(Portees[0], Portees[1], Portees[2], 1f));
            foreach (MeshRenderer r in decor)
            {
                Retires.Add((r, r.shadowCastingMode));
                if (r.shadowCastingMode == ShadowCastingMode.ShadowsOnly) r.enabled = false; else r.shadowCastingMode = ShadowCastingMode.Off;
            }
        }

        /// <summary>Rend les cartes et remet le décor dans les ombres recalculées à chaque image.</summary>
        public static void Retirer()
        {
            foreach ((MeshRenderer r, ShadowCastingMode mode) in Retires)
                if (r != null) { r.shadowCastingMode = mode; if (mode == ShadowCastingMode.ShadowsOnly) r.enabled = true; }
            Retires.Clear();
            Shader.SetGlobalVector("_HFixePortee", Vector4.zero);
            for (int k = 0; k < Rangs; k++)
            {
                if (Cartes[k] == null) continue;
                Cartes[k].Release();
                CoreUtils.Destroy(Cartes[k]);
                Cartes[k] = null;
            }
        }

        static int Passe(Material m)
        {
            if (m == null) return -1;
            for (int p = 0; p < m.passCount; p++) if (m.shader.FindPassTagValue(p, LightMode) == PasseOmbre) return p;
            return -1;
        }

        static Bounds Vu(Bounds b, Matrix4x4 regard)
        {
            var r = new Bounds(regard.MultiplyPoint3x4(b.min), Vector3.zero);
            for (int i = 1; i < 8; i++) r.Encapsulate(regard.MultiplyPoint3x4(new Vector3((i & 1) == 0 ? b.min.x : b.max.x, (i & 2) == 0 ? b.min.y : b.max.y, (i & 4) == 0 ? b.min.z : b.max.z)));
            return r;
        }

        static Matrix4x4 VersCarte(Matrix4x4 m)
        {
            if (SystemInfo.usesReversedZBuffer) m.SetRow(2, -m.GetRow(2));
            return Matrix4x4.TRS(Vector3.one * 0.5f, Quaternion.identity, Vector3.one * 0.5f) * m;
        }
    }
}
