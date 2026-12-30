using System;
using UnityEngine;
using UnityEngine.InputSystem;

namespace Halewater
{
    /// <summary>Actions clavier, souris et manette. Les touches sont des positions physiques : WASD vaut ZQSD sur un clavier français.</summary>
    public sealed class Commandes : IDisposable
    {
        readonly InputActionMap _carte = new InputActionMap("Jeu");
        readonly InputAction _bouger, _souris, _manche, _courir, _agir, _valider, _pause, _carnet;
        readonly InputAction[] _chiffres = new InputAction[4];

        public Commandes()
        {
            _bouger = _carte.AddAction("Bouger");
            foreach (string[] t in new[] { new[] { "w", "s", "a", "d" }, new[] { "upArrow", "downArrow", "leftArrow", "rightArrow" } })
                _bouger.AddCompositeBinding("2DVector").With("Up", "<Keyboard>/" + t[0]).With("Down", "<Keyboard>/" + t[1]).With("Left", "<Keyboard>/" + t[2]).With("Right", "<Keyboard>/" + t[3]);
            _bouger.AddBinding("<Gamepad>/leftStick").WithProcessor("stickDeadzone");
            _souris = _carte.AddAction("Souris", binding: "<Mouse>/delta");
            _manche = _carte.AddAction("Manche", binding: "<Gamepad>/rightStick", processors: "stickDeadzone");
            _courir = _carte.AddAction("Courir", InputActionType.Button, "<Keyboard>/leftShift");
            _courir.AddBinding("<Gamepad>/leftStickPress");
            _agir = _carte.AddAction("Agir", InputActionType.Button, "<Keyboard>/e");
            _agir.AddBinding("<Mouse>/leftButton");
            _agir.AddBinding("<Gamepad>/buttonSouth");
            _valider = _carte.AddAction("Valider", InputActionType.Button, "<Keyboard>/e");
            _pause = _carte.AddAction("Pause", InputActionType.Button, "<Keyboard>/escape");
            _pause.AddBinding("<Gamepad>/start");
            _pause.AddBinding("<Gamepad>/buttonEast");
            _carnet = _carte.AddAction("Carnet", InputActionType.Button, "<Keyboard>/tab");
            _carnet.AddBinding("<Gamepad>/buttonNorth");
            for (int i = 0; i < _chiffres.Length; i++) { _chiffres[i] = _carte.AddAction("Choix" + i, InputActionType.Button, "<Keyboard>/" + (i + 1)); _chiffres[i].AddBinding("<Keyboard>/numpad" + (i + 1)); }
            _carte.Enable();
        }

        public Vector2 Bouger => _bouger.ReadValue<Vector2>();
        public Vector2 Souris => _souris.ReadValue<Vector2>();
        public Vector2 Manche => _manche.ReadValue<Vector2>();
        public bool Courir => _courir.IsPressed();
        public bool Agir => _agir.WasPressedThisFrame();

        /// <summary>Choix de la réponse sélectionnée ; Entrée, le clic et la manette passent par l'interface.</summary>
        public bool Valider => _valider.WasPressedThisFrame();
        public bool Carnet => _carnet.WasPressedThisFrame();
        /// <summary>Numéro de la réponse tapée, ou -1.</summary>
        public int Chiffre => System.Array.FindIndex(_chiffres, c => c.WasPressedThisFrame());
        public bool Pause => _pause.WasPressedThisFrame();

        public string ToucheAgir => Gamepad.current != null && Gamepad.current.wasUpdatedThisFrame ? "A" : "E";

        public void Dispose() => _carte.Dispose();
    }
}
