#!/usr/bin/env bash
# Cria a pasta de um episódio novo do Extrato a partir de um episódio existente.
#
# Uso: bash novo.sh <novo-tema> <episodio-base> [numero]
#   ex.: bash novo.sh uber-x-carro eletrico-x-combustao 5
#
# Copia post.html e img/ do episódio base, cria extrato.json, roteiro.md (modelo) e .gitignore.
# Não copia scripts: render, eventos, trilha e checagem vêm do motor da skill.
set -euo pipefail

RAIZ="$(git rev-parse --show-toplevel)"
MOTOR="$(cd "$(dirname "$0")" && pwd)"
NOVO="${1:?uso: bash novo.sh <novo-tema> <episodio-base> [numero]}"
BASE="${2:?informe o episódio base (pasta em posts/)}"
DE="$RAIZ/posts/$BASE"
PARA="$RAIZ/posts/$NOVO"

[ -f "$DE/post.html" ] || { echo "não achei $DE/post.html"; exit 1; }
[ -e "$PARA" ] && { echo "$PARA já existe"; exit 1; }

if [ -n "${3:-}" ]; then
  NUM="$3"
else
  NUM=$(( $(cat "$RAIZ"/posts/*/extrato.json 2>/dev/null | grep -o '"numero": *[0-9]*' | grep -o '[0-9]*$' | sort -n | tail -1) + 1 ))
fi

mkdir -p "$PARA"
cp "$DE/post.html" "$PARA/post.html"
[ -d "$DE/img" ] && cp -r "$DE/img" "$PARA/img"
cat > "$PARA/extrato.json" <<EOF
{
  "numero": $NUM,
  "nome": "$NOVO",
  "virada_cena": 0,
  "sfx_gain": 0.5
}
EOF
sed "s/{{N}}/$NUM/g" "$MOTOR/../modelos/roteiro.md" > "$PARA/roteiro.md"
: > "$PARA/teleprompter.txt"
printf 'node_modules/\ntrilha.wav\nstill-*.png\nzonas-cena-*.png\nrascunho*.mp4\n' > "$PARA/.gitignore"

echo "ok: posts/$NOVO (Extrato #$NUM, base: $BASE)"
echo "próximos passos:"
echo "  1. preencher posts/$NOVO/roteiro.md e aprovar"
echo "  2. reescrever as cenas do post.html e o cabeçalho EXTRATO #$NUM"
echo "  3. ajustar virada_cena em extrato.json (índice da cena da virada, começa em 0)"
