using System;
using System.Collections.Generic;
using UnityEngine;

namespace Halewater
{
    /// <summary>Sol praticable d'une scène, lu dans nav_*.json, avec recherche de chemin.</summary>
    [Serializable]
    public sealed class Grille
    {
        public float x0, z0, pas;
        public int large, haut;
        public string cases;

        /// <summary>Volume où peut se trouver l'œil : la zone de marche, du sol à hauteur de tête.</summary>
        public Bounds Etendue { get { var b = new Bounds(); b.SetMinMax(new Vector3(x0, 0f, z0), new Vector3(x0 + large * pas, 2f, z0 + haut * pas)); return b; } }

        const int Diagonale = 14, Droit = 10, PresDUnMur = 60;
        int[] _cout, _avant;
        readonly SortedSet<(int, int)> _ouverts = new SortedSet<(int, int)>();

        public static Grille Lire(TextAsset t) => JsonUtility.FromJson<Grille>(t.text);

        const int CasesPiece = 6000;
        const float Regard = 1f, Garde = 0.03f;
        static readonly Collider[] Touches = new Collider[16];

        /// <summary>Retire d'une pièce les cases où le corps du joueur heurte un meuble.</summary>
        public void Assainir(CharacterController corps)
        {
            if (large * haut > CasesPiece) return;
            char[] c = cases.ToCharArray();
            float r = corps.radius + Garde;
            for (int k = 0; k < c.Length; k++)
            {
                if (c[k] != '1') continue;
                Vector3 p = Place(k) + Vector3.up * Regard;
                if (!Physics.Raycast(p, Vector3.down, out RaycastHit sol, 3f, ~(1 << Couches.Joueur), QueryTriggerInteraction.Ignore)) continue;
                Vector3 bas = sol.point + Vector3.up * (corps.stepOffset + r), tete = sol.point + Vector3.up * (corps.height - r);
                int n = Physics.OverlapCapsuleNonAlloc(bas, tete, r, Touches, ~(1 << Couches.Joueur | 1 << Couches.Sol), QueryTriggerInteraction.Ignore);
                for (int i = 0; i < n; i++) if (Touches[i] is MeshCollider || Touches[i] is BoxCollider) c[k] = '0';
            }
            cases = new string(c);
        }

        bool Libre(int i, int j) => i >= 0 && j >= 0 && i < large && j < haut && cases[j * large + i] == '1';
        Vector3 Place(int k) => new Vector3(x0 + k % large * pas, 0f, z0 + k / large * pas);

        /// <summary>Case libre la plus proche d'un point.</summary>
        public Vector3 Proche(Vector3 p) => Place(Case(p));

        public float Ecart(Vector3 p) { Vector3 q = Proche(p); return new Vector2(q.x - p.x, q.z - p.z).magnitude; }

        int Case(Vector3 p)
        {
            int i = Mathf.RoundToInt((p.x - x0) / pas), j = Mathf.RoundToInt((p.z - z0) / pas), mieux = 0;
            float d = float.MaxValue;
            for (int r = 0; r < Mathf.Max(large, haut) && r * pas < d; r++)
                for (int a = -r; a <= r; a++)
                    for (int b = -r; b <= r; b += Mathf.Abs(a) == r ? 1 : Mathf.Max(1, 2 * r))
                        if (Libre(i + a, j + b) && Mathf.Sqrt(a * a + b * b) * pas is float e && e < d) { d = e; mieux = (j + b) * large + i + a; }
            return mieux;
        }

        bool Droite(int a, int b)
        {
            Vector3 p = Place(a), q = Place(b);
            int n = Mathf.CeilToInt((q - p).magnitude / (pas * 0.4f));
            for (int k = 1; k < n; k++)
            {
                Vector3 m = Vector3.Lerp(p, q, k / (float)n);
                if (!Libre(Mathf.RoundToInt((m.x - x0) / pas), Mathf.RoundToInt((m.z - z0) / pas))) return false;
            }
            return true;
        }

        /// <summary>Remplit la liste des points à suivre ; faux si le but n'est pas joignable.</summary>
        public bool Chemin(Vector3 depart, Vector3 arrivee, List<Vector3> points)
        {
            points.Clear();
            int n = large * haut, a = Case(depart), b = Case(arrivee);
            _cout ??= new int[n]; _avant ??= new int[n];
            Array.Fill(_cout, int.MaxValue);
            _ouverts.Clear(); _cout[a] = 0; _avant[a] = -1; _ouverts.Add((0, a));
            while (_ouverts.Count > 0)
            {
                (int _, int k) = _ouverts.Min; _ouverts.Remove(_ouverts.Min);
                if (k == b) break;
                int i = k % large, j = k / large;
                for (int v = -1; v <= 1; v++)
                    for (int u = -1; u <= 1; u++)
                    {
                        if ((u == 0 && v == 0) || !Libre(i + u, j + v) || !Libre(i + u, j) || !Libre(i, j + v)) continue;
                        int m = (j + v) * large + i + u, c = _cout[k] + (u != 0 && v != 0 ? Diagonale : Droit) + (Libre(i + 2 * u, j + 2 * v) ? 0 : PresDUnMur);
                        if (c >= _cout[m]) continue;
                        _ouverts.Remove((_cout[m] == int.MaxValue ? 0 : _cout[m] + Vol(m, b), m));
                        _cout[m] = c; _avant[m] = k; _ouverts.Add((c + Vol(m, b), m));
                    }
            }
            if (_cout[b] == int.MaxValue) return false;
            var suite = new List<int>();
            for (int k = b; k >= 0; k = _avant[k]) suite.Add(k);
            suite.Reverse();
            for (int k = 0; k < suite.Count - 1;)
            {
                int l = Mathf.Min(suite.Count - 1, k + 40);
                while (l > k + 1 && !Droite(suite[k], suite[l])) l--;
                points.Add(Place(suite[l])); k = l;
            }
            return true;
        }

        int Vol(int m, int b) => (int)(new Vector2(m % large - b % large, m / large - b / large).magnitude * Droit);
    }
}
