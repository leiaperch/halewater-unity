using System;
using System.Collections.Generic;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Experimental.Rendering;
using UnityEngine.Rendering;

namespace Halewater.Edition
{
    /// <summary>Relève, pour chaque zone où le joueur peut se tenir, le décor visible tout autour de l'œil.</summary>
    public static class Releves
    {
        const float Zone = 2f, PasDehors = 0.4f, PasDedans = 0.2f, PasForge = 0.1f, Marge = 1f, Loin = 1.2f, Oeil = 1.6f, Proche = 0.05f, Portee = 2000f;
        const int Cote = 1024, ZonesPetite = 42;
        const string Racine = "Visibilite";
        static readonly string[] Decors = { "rue", "loin", "objets", "sol" };
        static readonly Vector3[] Faces = { Vector3.forward, Vector3.back, Vector3.left, Vector3.right, Vector3.up, Vector3.down };

        public static void Tout()
        {
            string voulues = Environment.GetEnvironmentVariable("HAL_SCENES");
            foreach (string f in System.IO.Directory.GetFiles("Assets/_Project/Scenes", "*.unity"))
            {
                string nom = System.IO.Path.GetFileNameWithoutExtension(f);
                if (!string.IsNullOrEmpty(voulues) && !voulues.Split(',').Contains(nom)) continue;
                var scene = EditorSceneManager.OpenScene(f);
                Physics.SyncTransforms();
                if (Relever(nom)) EditorSceneManager.SaveScene(scene);
            }
        }

        static bool Relever(string nom)
        {
            var lieu = UnityEngine.Object.FindFirstObjectByType<Lieu>();
            var joueur = UnityEngine.Object.FindFirstObjectByType<Joueur>();
            if (lieu == null || joueur == null) return false;
            GameObject ancien = GameObject.Find(Racine);
            if (ancien != null) UnityEngine.Object.DestroyImmediate(ancien);
            MeshRenderer[] objets = UnityEngine.Object.FindObjectsByType<MeshRenderer>(FindObjectsSortMode.InstanceID)
                .Where(r => (Decors.Contains(r.transform.root.name) || r.transform.root.name == nom.ToLowerInvariant()) && r.enabled && r.shadowCastingMode != ShadowCastingMode.ShadowsOnly && r.sharedMaterial != null && r.sharedMaterial.shader.name == "Halewater/Decor").ToArray();
            Grille g = lieu.Sol;
            Bounds b = g.Etendue;
            var coin = new Vector2(b.min.x - Loin, b.min.z - Loin);
            int large = Mathf.CeilToInt((b.size.x + 2f * Loin) / Zone), haut = Mathf.CeilToInt((b.size.z + 2f * Loin) / Zone), octets = (objets.Length + 7) / 8;
            var relevees = new bool[large * haut];
            var vus = new byte[large * haut * octets];
            using var releve = new Releve(objets);
            CharacterController corps = joueur.GetComponent<CharacterController>();
            int points = 0;
            float pas = nom == "Rue" ? PasDehors : nom == "Forge" ? PasForge : PasDedans, marge = large * haut <= ZonesPetite ? Mathf.Max(large, haut) * Zone : Marge;
            for (float x = coin.x; x < coin.x + large * Zone; x += pas)
                for (float z = coin.y; z < coin.y + haut * Zone; z += pas)
                {
                    if (!Tenable(g, corps, new Vector3(x, 0f, z), out Vector3 oeil)) continue;
                    byte[] vu = releve.Voir(oeil);
                    points++;
                    for (int j = 0; j < haut; j++)
                        for (int i = 0; i < large; i++)
                        {
                            Vector2 bas = coin + new Vector2(i, j) * Zone;
                            if (x < bas.x - marge || x > bas.x + Zone + marge || z < bas.y - marge || z > bas.y + Zone + marge) continue;
                            if (x >= bas.x && x < bas.x + Zone && z >= bas.y && z < bas.y + Zone) relevees[j * large + i] = true;
                            for (int k = 0; k < octets; k++) vus[(j * large + i) * octets + k] |= vu[k];
                        }
                }
            new GameObject(Racine).AddComponent<Visibilite>().Preparer(joueur.Yeux, objets, coin, Zone, large, haut, relevees, vus);
            long[] poids = objets.Select(r => (long)r.GetComponent<MeshFilter>().sharedMesh.GetIndexCount(0) / 3).ToArray();
            var restes = new List<(long, int)>();
            for (int q = 0; q < relevees.Length; q++)
            {
                if (!relevees[q]) continue;
                int[] la = Enumerable.Range(0, objets.Length).Where(k => (vus[q * octets + (k >> 3)] & 1 << (k & 7)) != 0).ToArray();
                restes.Add((la.Sum(k => poids[k]), la.Length));
            }
            restes.Sort();
            Debug.Log("[Halewater] Relevé " + nom + " : " + points + " points, " + restes.Count + " zones, " + objets.Length + " objets et " + poids.Sum() / 1000 + " k triangles en tout ; dessinés par zone : " + restes[0].Item1 / 1000 + " / " + restes[restes.Count / 2].Item1 / 1000 + " / " + restes[^1].Item1 / 1000 + " k triangles, " + restes[restes.Count / 2].Item2 + " objets au milieu");
            return true;
        }

        /// <summary>Tire des places au hasard hors des points relevés et signale tout objet visible que le tri aurait caché.</summary>
        public static void Verifier()
        {
            const int essais = 120;
            string voulues = Environment.GetEnvironmentVariable("HAL_SCENES");
            foreach (string f in System.IO.Directory.GetFiles("Assets/_Project/Scenes", "*.unity"))
            {
                if (!string.IsNullOrEmpty(voulues) && !voulues.Split(',').Contains(System.IO.Path.GetFileNameWithoutExtension(f))) continue;
                EditorSceneManager.OpenScene(f);
                Physics.SyncTransforms();
                var tri = UnityEngine.Object.FindFirstObjectByType<Visibilite>();
                if (tri == null) continue;
                Grille g = UnityEngine.Object.FindFirstObjectByType<Lieu>().Sol;
                CharacterController corps = UnityEngine.Object.FindFirstObjectByType<Joueur>().GetComponent<CharacterController>();
                using var releve = new Releve(tri.Objets);
                var hasard = new System.Random(7);
                Bounds b = g.Etendue;
                int faits = 0, fautes = 0, pire = 0;
                string ou = "";
                for (int n = 0; n < essais * 40 && faits < essais; n++)
                {
                    var p = new Vector3(Mathf.Lerp(b.min.x, b.max.x, (float)hasard.NextDouble()), 0f, Mathf.Lerp(b.min.z, b.max.z, (float)hasard.NextDouble()));
                    if (!Tenable(g, corps, p, out Vector3 oeil, 1f)) continue;
                    faits++;
                    tri.Trier(oeil);
                    var vu = releve.Compter(oeil);
                    for (int k = 0; k < vu.Length; k++)
                        if (vu[k] > 0 && !tri.Montre(k)) { fautes++; if (vu[k] > 30) Debug.Log("[Halewater] Oubli " + tri.Objets[k].name + " " + vu[k] + " px depuis " + oeil + " à " + g.Ecart(oeil).ToString("0.00") + " m du chemin"); if (vu[k] > pire) (pire, ou) = (vu[k], tri.Objets[k].name + " depuis " + oeil); }
                }
                Debug.Log("[Halewater] Vérification " + System.IO.Path.GetFileNameWithoutExtension(f) + " : " + faits + " places, " + fautes + " oublis, le pire " + pire + " pixels " + ou);
            }
        }

        /// <summary>Vrai si le corps du joueur tient debout à cet endroit, près d'un point de marche.</summary>
        static bool Tenable(Grille g, CharacterController corps, Vector3 p, out Vector3 oeil, float part = 0.8f)
        {
            oeil = p;
            if (g.Ecart(p) > Loin || !Physics.Raycast(p + Vector3.up * 1.3f, Vector3.down, out RaycastHit sol, 3f, 1 << Couches.Sol)) return false;
            oeil = sol.point + Vector3.up * Oeil;
            float r = corps.radius * part;
            return !Physics.CheckCapsule(sol.point + Vector3.up * (corps.stepOffset + r + 0.05f), sol.point + Vector3.up * (corps.height - r), r, ~(1 << Couches.Joueur | 1 << Couches.Sol), QueryTriggerInteraction.Ignore);
        }

        sealed class Releve : IDisposable
        {
            readonly MeshRenderer[] _objets;
            readonly RenderTexture _cible = new RenderTexture(Cote, Cote, GraphicsFormat.R8G8B8A8_UNorm, GraphicsFormat.D32_SFloat);
            readonly Texture2D _image = new Texture2D(Cote, Cote, GraphicsFormat.R8G8B8A8_UNorm, TextureCreationFlags.None);
            readonly Dictionary<int, Material> _matieres = new Dictionary<int, Material>();
            readonly MaterialPropertyBlock[] _numeros;
            readonly CommandBuffer _cmd = new CommandBuffer { name = "Relevé" };

            public Releve(MeshRenderer[] objets)
            {
                _objets = objets;
                _numeros = objets.Select((_, k) =>
                {
                    var n = new MaterialPropertyBlock();
                    n.SetVector("_Numero", new Vector4((k + 1 & 255) / 255f, (k + 1 >> 8) / 255f, 0f, 1f));
                    return n;
                }).ToArray();
            }

            Material Matiere(int face)
            {
                if (_matieres.TryGetValue(face, out Material m)) return m;
                m = new Material(Shader.Find("Hidden/Halewater/Numero"));
                m.SetFloat("_Face", face);
                return _matieres[face] = m;
            }

            public byte[] Voir(Vector3 oeil)
            {
                int[] pixels = Compter(oeil);
                var vu = new byte[(_objets.Length + 7) / 8];
                for (int k = 0; k < pixels.Length; k++) if (pixels[k] > 0) vu[k >> 3] |= (byte)(1 << (k & 7));
                return vu;
            }

            /// <summary>Nombre de pixels où chaque objet se voit, sur les six faces autour de l'œil.</summary>
            public int[] Compter(Vector3 oeil)
            {
                var vu = new int[_objets.Length];
                foreach (Vector3 face in Faces)
                {
                    Quaternion q = Quaternion.LookRotation(face, Mathf.Abs(face.y) > 0.5f ? Vector3.forward : Vector3.up);
                    Matrix4x4 regard = Matrix4x4.Scale(new Vector3(1f, 1f, -1f)) * Matrix4x4.TRS(oeil, q, Vector3.one).inverse, projection = Matrix4x4.Perspective(91f, 1f, Proche, Portee);
                    Plane[] bords = GeometryUtility.CalculateFrustumPlanes(projection * regard);
                    _cmd.Clear();
                    _cmd.SetRenderTarget(_cible);
                    _cmd.ClearRenderTarget(true, true, Color.clear);
                    _cmd.SetViewProjectionMatrices(regard, projection);
                    for (int k = 0; k < _objets.Length; k++)
                        if (GeometryUtility.TestPlanesAABB(bords, _objets[k].bounds))
                            _cmd.DrawMesh(_objets[k].GetComponent<MeshFilter>().sharedMesh, _objets[k].localToWorldMatrix, Matiere((int)_objets[k].sharedMaterial.GetFloat("_Face")), 0, 0, _numeros[k]);
                    Graphics.ExecuteCommandBuffer(_cmd);
                    RenderTexture.active = _cible;
                    _image.ReadPixels(new Rect(0, 0, Cote, Cote), 0, 0, false);
                    RenderTexture.active = null;
                    foreach (Color32 c in _image.GetRawTextureData<Color32>())
                    {
                        int n = c.r | c.g << 8;
                        if (n > 0 && n <= _objets.Length) vu[n - 1]++;
                    }
                }
                return vu;
            }

            public void Dispose()
            {
                _cmd.Release();
                _cible.Release();
                UnityEngine.Object.DestroyImmediate(_cible);
                UnityEngine.Object.DestroyImmediate(_image);
                foreach (Material m in _matieres.Values) UnityEngine.Object.DestroyImmediate(m);
            }
        }
    }
}
