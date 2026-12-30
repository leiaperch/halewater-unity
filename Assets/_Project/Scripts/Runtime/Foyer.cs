using UnityEngine;

namespace Halewater
{
    /// <summary>Objets de la maison, tous présents dans la scène : ceux que le joueur a sortis se voient, et le courrier tant qu'il en reste à lire.</summary>
    public sealed class Foyer : MonoBehaviour
    {
        [Tooltip("Un groupe par objet, nommé comme lui dans recit.json")] [SerializeField] GameObject[] _objets;
        [Tooltip("Lettres au sol, près de la porte")] [SerializeField] GameObject[] _plis;

        public void Preparer(GameObject[] objets, GameObject[] plis) => (_objets, _plis) = (objets, plis);

        void Start() => Montrer();

        public void Montrer()
        {
            foreach (GameObject o in _objets) o.SetActive(Carnet.Expose(o.name));
            foreach (GameObject o in _plis) o.SetActive(Recit.Lu.Arrive != null);
        }
    }
}
