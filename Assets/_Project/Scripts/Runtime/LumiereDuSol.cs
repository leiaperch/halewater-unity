using UnityEngine;

namespace Halewater
{
    /// <summary>Grille de la lumière cuite sur le sol d'une scène, lue par les personnages.</summary>
    [ExecuteAlways]
    public sealed class LumiereDuSol : MonoBehaviour
    {
        static LumiereDuSol _active;
        [SerializeField] Vector2 _origine;
        [SerializeField] float _pas = 0.5f;
        [SerializeField] int _large, _long;
        [SerializeField, HideInInspector] Vector4[] _cuit;
        [SerializeField, HideInInspector] Vector2[] _ciel;

        public void Remplir(Vector2 origine, float pas, int large, int longueur, Vector4[] cuit, Vector2[] ciel) =>
            (_origine, _pas, _large, _long, _cuit, _ciel) = (origine, pas, large, longueur, cuit, ciel);

        void OnEnable() => _active = this;
        void OnDisable() { if (_active == this) _active = null; }

        /// <summary>Lumière du ciel et des flammes, puis part de ciel et ombre du soleil.</summary>
        public static (Vector4, Vector4) Lire(Vector3 p)
        {
            LumiereDuSol a = _active;
            if (a == null || a._cuit == null || a._cuit.Length == 0) return (new Vector4(0.3f, 0.3f, 0.3f, 0.1f), new Vector4(0.5f, 1f, 0f, 0f));
            float x = Mathf.Clamp((p.x - a._origine.x) / a._pas, 0f, a._large - 1.001f), z = Mathf.Clamp((p.z - a._origine.y) / a._pas, 0f, a._long - 1.001f);
            int i = (int)x, j = (int)z, k = j * a._large + i, l = k + a._large;
            Vector4 c = Vector4.Lerp(Vector4.Lerp(a._cuit[k], a._cuit[k + 1], x - i), Vector4.Lerp(a._cuit[l], a._cuit[l + 1], x - i), z - j);
            return (c, Vector2.Lerp(Vector2.Lerp(a._ciel[k], a._ciel[k + 1], x - i), Vector2.Lerp(a._ciel[l], a._ciel[l + 1], x - i), z - j));
        }
    }
}
