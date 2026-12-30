using System.Collections.Generic;
using System.Text.RegularExpressions;
using UnityEngine;

namespace Halewater
{
    /// <summary>Répliques de bousculade enregistrées, par habitant : texte puis nom du son.</summary>
    static class Heurts
    {
        static readonly Dictionary<string, string> Metiers = new Dictionary<string, string>
        {
            ["maraichere"] = "agnes", ["passeur"] = "oswin", ["lavandiere"] = "nell", ["garde"] = "hugh", ["clerc"] = "silas", ["curiste"] = "aveline",
            ["baigneuse"] = "linnet", ["tavernier"] = "gideon", ["novice"] = "rowan", ["apprenti"] = "kit", ["crieur"] = "amos",
        };

        public static Dictionary<string, Dictionary<string, string>> Lire()
        {
            var r = new Dictionary<string, Dictionary<string, string>>();
            foreach (Match b in Regex.Matches(Resources.Load<TextAsset>("Sons/bousculades/index").text, "\"(\\w+)\"\\s*:\\s*\\{([^}]*)\\}"))
            {
                if (!Metiers.TryGetValue(b.Groups[1].Value, out string id)) continue;
                var mots = r[id] = new Dictionary<string, string>();
                foreach (Match l in Regex.Matches(b.Groups[2].Value, "\"([^\"]+)\"\\s*:\\s*\"([^\"]+)\\.mp3\"")) mots[l.Groups[1].Value] = l.Groups[2].Value;
            }
            return r;
        }
    }
}
