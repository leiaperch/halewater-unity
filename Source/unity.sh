#!/bin/bash
# unity.sh <methode> <journal> [lignes] : lance une methode d'edition sans ouvrir l'editeur, puis resume le journal.
J="$(cd "$(dirname "$0")/.." && pwd -W)"; L="$J/Logs/$2.log"; mkdir -p "$J/Logs"
nice -n 5 "${UNITY:-/c/Program Files/Unity/Hub/Editor/6000.0.85f2/Editor/Unity.exe}" -batchmode -accept-apiupdate -quit -projectPath "$J" -executeMethod "$1" -logFile "$L"
echo "code $?"; grep -E "error CS|^\[Halewater\]|Exception|Shader error|error:|Aborting|No valid Unity" "$L" | sort | uniq -c | sort -rn | cut -c1-330 | head -${3:-40}
