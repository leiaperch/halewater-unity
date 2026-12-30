using System;
using UnityEngine;

namespace Halewater
{
    /// <summary>Clips d'un personnage, rangés en rotations locales de seize bits et dépliés au premier usage.</summary>
    public sealed class Mouvements : ScriptableObject
    {
        [Serializable]
        public sealed class Clip
        {
            public string nom;
            public float duree, avance;
            public int images;
            public Vector3[] hanches;
            [HideInInspector] public short[] rotations;
            [NonSerialized] public Quaternion[] poses;
            [NonSerialized] int _milieu = -1;

            /// <summary>Image où le poids est le mieux réparti entre les deux jambes.</summary>
            public int Milieu
            {
                get
                {
                    if (_milieu >= 0) return _milieu;
                    float moyenne = 0f, proche = float.MaxValue;
                    foreach (Vector3 h in hanches) moyenne += h.x / hanches.Length;
                    for (int i = 0; i < hanches.Length; i++) { float d = Mathf.Abs(hanches[i].x - moyenne); if (d < proche) (proche, _milieu) = (d, i); }
                    return _milieu;
                }
            }

            public void Deplier()
            {
                if (poses != null) return;
                poses = new Quaternion[rotations.Length / 4];
                const float k = 1f / 32767f;
                for (int i = 0; i < poses.Length; i++) poses[i] = new Quaternion(rotations[i * 4] * k, rotations[i * 4 + 1] * k, rotations[i * 4 + 2] * k, rotations[i * 4 + 3] * k);
            }
        }

        public Clip[] clips;
        public float[] coups;
        public int tete, cou;
        public float taille;

        public Clip Trouver(string nom) => Array.Find(clips, c => c.nom == nom);
    }
}
