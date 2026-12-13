#!/usr/bin/env bash
# Crea su GitHub le issue C4, C5, C6 e C8 (C1, C2, C3 e C7 sono risolte; e l'epic di tracciamento) da issues/conformita-norma/.
# Richiede la GitHub CLI autenticata:  gh auth login
# Uso (dalla radice del repository):    bash scripts/crea_issue_conformita.sh
set -euo pipefail
cd "$(dirname "$0")/../issues/conformita-norma"

gh label create "conformità-norma" --color 0E8A16 --description "Allineamento alla UNI/PdR 125:2022" 2>/dev/null || true
gh label create "decisione" --color D93F0B --description "Serve una decisione prima di procedere" 2>/dev/null || true

elenco=""
for n in C4 C5 C6 C8; do
  titolo="$(head -n 1 "$n.md" | sed 's/^# //')"
  url="$(tail -n +3 "$n.md" | gh issue create --title "$titolo" --body-file - --label "conformità-norma" --label "decisione")"
  echo "$url  <-  $titolo"
  elenco="${elenco}- [ ] ${url}"$'\n'
done

titolo="$(head -n 1 00-epic.md | sed 's/^# //')"
corpo="$(tail -n +3 00-epic.md)"
printf '%s\n' "${corpo//\{\{ELENCO\}\}/$elenco}" | gh issue create --title "$titolo" --body-file - --label "conformità-norma"
