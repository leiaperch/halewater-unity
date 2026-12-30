using System;
using System.IO;
using System.Text;
using UnityEditor.AssetImporters;
using UnityEngine;
using UnityEngine.Rendering;

namespace Halewater.Edition
{
    /// <summary>Lit un .vper produit par Source/personnages : os, maillage soudé, clés du visage et clips.</summary>
    [ScriptedImporter(1, "vper")]
    public sealed class ImportVper : ScriptedImporter
    {
        [Serializable] internal sealed class Entete
        {
            public string nom;
            public int sommets, tete, cou, indices, dPos, dNor, dUv, dCoul, dOs, dPoids, dTri, dReposP, dReposQ;
            public float taille;
            public string[] os; public int[] parents;
            public Matiere[] matieres; public Accessoire[] accessoires; public float[] coups;
            public Cle[] cles; public Clip[] clips;
        }
        [Serializable] internal sealed class Matiere { public string role, couleur, masque, normale; public int debut, nombre; public float rugosite, metal; }
        [Serializable] internal sealed class Accessoire { public int os; public string nom; public float[] p, q; }
        [Serializable] internal sealed class Cle { public string nom; public int n, debut, dPos, dNor; }
        [Serializable] internal sealed class Clip { public string nom; public float duree, avance; public int images, dHanche, dRot; }

        internal static Entete LireEntete(string chemin)
        {
            using var f = new BinaryReader(File.OpenRead(chemin));
            return JsonUtility.FromJson<Entete>(Encoding.UTF8.GetString(f.ReadBytes(f.ReadInt32())));
        }

        public override void OnImportAsset(AssetImportContext ctx)
        {
            byte[] d = File.ReadAllBytes(ctx.assetPath);
            int n = BitConverter.ToInt32(d, 0), b = 4 + n;
            var e = JsonUtility.FromJson<Entete>(Encoding.UTF8.GetString(d, 4, n));
            Vector3[] V3(int debut, int nombre) { var r = new Vector3[nombre]; for (int i = 0; i < nombre; i++) r[i] = new Vector3(F(debut + i * 12), F(debut + i * 12 + 4), F(debut + i * 12 + 8)); return r; }
            float F(int p) => BitConverter.ToSingle(d, b + p);

            var racine = new GameObject(e.nom);
            int no = e.os.Length, s = e.sommets;
            var os = new Transform[no]; var liaisons = new Matrix4x4[no];
            Vector3[] rp = V3(e.dReposP, no);
            for (int i = 0; i < no; i++)
            {
                os[i] = new GameObject(e.os[i]).transform;
                os[i].SetParent(e.parents[i] < 0 ? racine.transform : os[e.parents[i]], false);
                os[i].SetPositionAndRotation(rp[i], new Quaternion(F(e.dReposQ + i * 16), F(e.dReposQ + i * 16 + 4), F(e.dReposQ + i * 16 + 8), F(e.dReposQ + i * 16 + 12)));
                liaisons[i] = os[i].worldToLocalMatrix;
            }

            var m = new Mesh { name = e.nom, indexFormat = s > 65535 ? IndexFormat.UInt32 : IndexFormat.UInt16 };
            var uv = new Vector2[s]; var couleurs = new Color32[s]; var poids = new BoneWeight[s]; var tri = new int[e.indices];
            for (int i = 0; i < s; i++)
            {
                uv[i] = new Vector2(F(e.dUv + i * 8), F(e.dUv + i * 8 + 4));
                int c = b + e.dCoul + i * 4, j = b + e.dOs + i * 4, w = e.dPoids + i * 16;
                                float visage = 0f; for (int q = 0; q < 4; q++) if (d[j + q] == e.tete || d[j + q] == e.cou) visage += F(w + q * 4);
                couleurs[i] = new Color32(d[c], d[c + 1], d[c + 2], (byte)(255f * (1f - Mathf.Clamp01(visage))));
                poids[i] = new BoneWeight { boneIndex0 = d[j], boneIndex1 = d[j + 1], boneIndex2 = d[j + 2], boneIndex3 = d[j + 3], weight0 = F(w), weight1 = F(w + 4), weight2 = F(w + 8), weight3 = F(w + 12) };
            }
            Buffer.BlockCopy(d, b + e.dTri, tri, 0, tri.Length * 4);
            m.vertices = V3(e.dPos, s); m.normals = V3(e.dNor, s); m.uv = uv; m.SetUVs(2, V3(e.dPos, s)); m.colors32 = couleurs; m.boneWeights = poids; m.bindposes = liaisons;
            m.subMeshCount = e.matieres.Length;
            for (int k = 0; k < e.matieres.Length; k++) m.SetTriangles(tri, e.matieres[k].debut, e.matieres[k].nombre, k);
            foreach (Cle c in e.cles)
            {
                var dp = new Vector3[s]; var dn = new Vector3[s]; Vector3[] p = V3(c.dPos, c.n), q = V3(c.dNor, c.n);
                for (int i = 0; i < c.n; i++) { int k = BitConverter.ToInt32(d, b + c.debut + i * 4); dp[k] = p[i]; dn[k] = q[i]; }
                m.AddBlendShapeFrame(c.nom, 100f, dp, dn, null);
            }
            m.RecalculateBounds();
            ctx.AddObjectToAsset("maillage", m);

            var mv = ScriptableObject.CreateInstance<Mouvements>();
            (mv.name, mv.tete, mv.cou, mv.taille, mv.coups) = (e.nom + " mouvements", e.tete, e.cou, e.taille, e.coups);
            mv.clips = Array.ConvertAll(e.clips, c =>
            {
                var r = new short[c.images * no * 4];
                Buffer.BlockCopy(d, b + c.dRot, r, 0, r.Length * 2);
                return new Mouvements.Clip { nom = c.nom, duree = c.duree, avance = c.avance, images = c.images, hanches = V3(c.dHanche, c.images), rotations = r };
            });
            ctx.AddObjectToAsset("mouvements", mv);

            var corps = new GameObject("Corps", typeof(SkinnedMeshRenderer));
            corps.transform.SetParent(racine.transform, false);
            var peau = corps.GetComponent<SkinnedMeshRenderer>();
            (peau.sharedMesh, peau.bones, peau.rootBone, peau.quality) = (m, os, racine.transform, SkinQuality.Bone4);
            peau.localBounds = new Bounds(new Vector3(0f, e.taille * 0.5f, 0f), new Vector3(1.9f, e.taille + 0.5f, 1.9f));
            foreach (Accessoire a in e.accessoires)
            {
                var o = new GameObject(a.nom).transform;
                o.SetParent(os[a.os], false);
                o.localPosition = new Vector3(a.p[0], a.p[1], a.p[2]);
                o.localRotation = new Quaternion(a.q[0], a.q[1], a.q[2], a.q[3]);
            }
            var acteur = racine.AddComponent<Personnage>();
            acteur.Lier(mv, os, peau);
            ctx.AddObjectToAsset("racine", racine);
            ctx.SetMainObject(racine);
        }
    }
}
