using System;
using System.IO;
using System.Text;
using UnityEditor.AssetImporters;
using UnityEngine;
using UnityEngine.Rendering;

namespace Halewater.Edition
{
    /// <summary>Lit un .vmsh produit par Source/decor : un enfant par objet, nommé « objet|matière », la lumière cuite dans le second jeu d'UV et l'alpha des sommets.</summary>
    [ScriptedImporter(1, "vmsh")]
    public sealed class ImportVmsh : ScriptedImporter
    {
        [Serializable] sealed class Entete { public Objet[] objets; }
        [Serializable] sealed class Objet { public string nom, matiere; public int sommets, triangles, debut, lumiere; }

        public override void OnImportAsset(AssetImportContext ctx)
        {
            byte[] d = File.ReadAllBytes(ctx.assetPath);
            int n = BitConverter.ToInt32(d, 0);
            var entete = JsonUtility.FromJson<Entete>(Encoding.UTF8.GetString(d, 4, n));
            var racine = new GameObject(Path.GetFileNameWithoutExtension(ctx.assetPath));
            for (int k = 0; k < entete.objets.Length; k++)
            {
                Objet o = entete.objets[k];
                string nom = o.nom + "|" + o.matiere;
                Mesh maillage = Lire(d, 4 + n + o.debut, 4 + n + o.lumiere, o);
                maillage.name = nom;
                ctx.AddObjectToAsset(nom + k, maillage);
                var enfant = new GameObject(nom, typeof(MeshFilter), typeof(MeshRenderer));
                enfant.transform.SetParent(racine.transform, false);
                enfant.GetComponent<MeshFilter>().sharedMesh = maillage;
            }
            ctx.AddObjectToAsset("racine", racine);
            ctx.SetMainObject(racine);
        }

        static Mesh Lire(byte[] d, int p, int l, Objet o)
        {
            int s = o.sommets;
            var positions = new Vector3[s]; var normales = new Vector3[s]; var uv = new Vector2[s]; var couleurs = new Color32[s]; var lumiere = new Vector4[s]; var indices = new int[o.triangles * 3];
            for (int i = 0; i < s; i++)
            {
                positions[i] = V3(d, p + i * 12);
                normales[i] = V3(d, p + s * 12 + i * 12);
                uv[i] = new Vector2(BitConverter.ToSingle(d, p + s * 24 + i * 8), BitConverter.ToSingle(d, p + s * 24 + i * 8 + 4));
                Vector3 c = V3(d, p + s * 32 + i * 12);
                couleurs[i] = new Color(c.x, c.y, c.z, o.lumiere == 0 ? 1f : BitConverter.ToSingle(d, l + i * 20 + 16));
                lumiere[i] = o.lumiere == 0 ? new Vector4(0.5f, 0.5f, 0.5f, 0f) : new Vector4(BitConverter.ToSingle(d, l + i * 20), BitConverter.ToSingle(d, l + i * 20 + 4), BitConverter.ToSingle(d, l + i * 20 + 8), BitConverter.ToSingle(d, l + i * 20 + 12));
            }
            Buffer.BlockCopy(d, p + s * 44, indices, 0, indices.Length * 4);
            var m = new Mesh { indexFormat = s > 65535 ? IndexFormat.UInt32 : IndexFormat.UInt16 };
            m.SetVertices(positions); m.SetNormals(normales); m.SetUVs(0, uv); m.SetUVs(1, lumiere); m.SetColors(couleurs); m.SetTriangles(indices, 0);
            m.RecalculateBounds();
            m.Optimize();
            return m;
        }

        static Vector3 V3(byte[] d, int p) => new Vector3(BitConverter.ToSingle(d, p), BitConverter.ToSingle(d, p + 4), BitConverter.ToSingle(d, p + 8));
    }
}
