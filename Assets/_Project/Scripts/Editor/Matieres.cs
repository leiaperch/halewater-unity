using System;
using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEngine;

namespace Halewater.Edition
{
    /// <summary>Crée ou met à jour les matériaux à partir de matieres.json, partagé avec la cuisson de la lumière.</summary>
    public static class Matieres
    {
        const string Dossier = "Assets/_Project/Art/Matieres/", Textures = "Assets/_Project/Art/Textures/";

        [Serializable] sealed class Liste { public Recette[] matieres; }
        [Serializable] sealed class Recette { public string nom, photo; public float[] a, b; public float gris, contraste, relief, rug, metal, lisere, eau, crue, mousse, macro, vent, suie, face, franc, grain, fil, maille; }

        public static Dictionary<string, Material> Toutes()
        {
            var r = new Dictionary<string, Material>();
            foreach (Recette q in JsonUtility.FromJson<Liste>(File.ReadAllText("Assets/_Project/Art/Decor/matieres.json")).matieres)
            {
                Material m = r[q.nom] = Prendre(q.nom, "Halewater/Decor");
                m.SetTexture("_BaseMap", Photo(q.photo, "diff"));
                m.SetTexture("_Normale", Photo(q.photo, "nor_gl"));
                m.SetTexture("_Masque", Photo(q.photo, "arm"));
                m.SetVector("_Teinte", new Vector4(q.a[0], q.a[1], q.a[2], 1f));
                m.SetVector("_Teinte2", new Vector4(q.b[0], q.b[1], q.b[2], 1f));
                foreach ((string n, float v) in new[] { ("_Gris", q.gris), ("_Contraste", q.contraste), ("_Relief", q.relief), ("_Rugosite", q.rug), ("_Metal", q.metal), ("_Lisere", q.lisere), ("_Eau", q.eau), ("_Crue", q.crue), ("_Mousse", q.mousse), ("_Macro", q.macro), ("_Vent", q.vent), ("_Suie", q.suie), ("_Face", q.face), ("_Franc", q.franc), ("_Grain", q.grain), ("_Fil", q.fil), ("_Maille", q.maille) }) m.SetFloat(n, v);
            }
            r["vitre"] = Prendre("vitre", "Halewater/Vitre");
            r["flaque"] = Prendre("flaque", "Halewater/Flaque");
            r["eau seau"] = Prendre("eau seau", "Halewater/Flaque");
            r["eau seau"].SetFloat("_Fond", 0.3f);
            r["eau thermale"] = Prendre("eau thermale", "Halewater/Flaque");
            r["eau thermale"].SetVector("_Trouble", new Vector4(0.07f, 0.23f, 0.2f, 1f));
            r["eau thermale"].SetFloat("_Fond", 1.5f);
            r["eau thermale"].SetFloat("_Ride", 0.03f);
            r["filet"] = Prendre("filet", "Halewater/Filet");
            r["lueur"] = Prendre("lueur", "Halewater/Lueur");
            r["lueur"].SetVector("_Couleur", new Vector4(1f, 0.5f, 0.18f, 5f));
            r["braise"] = Prendre("braise", "Halewater/Braise");
            r["braise"].SetTexture("_BaseMap", Photo("dark_rock_02", "diff"));
            r["verre"] = Prendre("verre", "Halewater/Verre");
            foreach (Material m in r.Values) EditorUtility.SetDirty(m);
            return r;
        }

        public static Material Prendre(string nom, string shader)
        {
            var m = AssetDatabase.LoadAssetAtPath<Material>(Dossier + nom + ".mat");
            Shader s = Shader.Find(shader);
            if (s == null) throw new InvalidOperationException("Shader absent : " + shader);
            if (m == null) AssetDatabase.CreateAsset(m = new Material(s), Dossier + nom + ".mat");
            m.shader = s;
            return m;
        }

        static Texture Photo(string id, string canal) => AssetDatabase.LoadAssetAtPath<Texture>(Textures + id + "/" + id + "_" + canal + "_2k.jpg") ?? throw new FileNotFoundException(id + " " + canal);
    }
}
