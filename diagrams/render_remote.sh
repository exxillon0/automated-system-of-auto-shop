#!/usr/bin/env bash
# Рендер .puml без локального plantuml: kroki.io -> SVG -> PDF (rsvg-convert),
# далее тот же отчёт о читаемости, что в render.sh.
set -euo pipefail
src="${1:?исходник}"; frac="${2:-1.0}"; font="${3:-}"
TEXTWIDTH_PT=467.7; TEXTHEIGHT_PT=708.0
dir="$(dirname "$src")"; base="$(basename "$src")"; name="${base%.*}"; out="$dir/$name.pdf"
svg="$(python3 - "$src" <<'EOF'
import sys, zlib, base64, urllib.request
data = open(sys.argv[1],'rb').read()
enc = base64.urlsafe_b64encode(zlib.compress(data, 9)).decode()
url = f"https://kroki.io/plantuml/svg/{enc}"
req = urllib.request.Request(url, headers={'User-Agent': 'curl/8.0'})
svg = urllib.request.urlopen(req, timeout=60).read().decode()
open(sys.argv[1][:-5]+'.svg','w').write(svg)
EOF
)"
rsvg-convert -f pdf "$dir/$name.svg" -o "$out"
[ -s "$out" ] || { echo "PDF не создан" >&2; exit 1; }
read -r w h < <(pdfinfo "$out" | awk '/Page size/ {print $3, $5}')
echo "файл:    $out"
echo "размер:  ${w} x ${h} пт"
echo "шрифты:"; pdffonts "$out" | tail -n +3 | awk '{print "  " $1}' | sort -u
python3 - "$w" "$h" "$frac" "$font" "$TEXTWIDTH_PT" "$TEXTHEIGHT_PT" <<'EOF'
import sys
w, h, frac, font, tw = [float(x) for x in sys.argv[1:6]]
th = 708.0
scale = min(frac * tw / w, th / h)
limit = "по ширине" if frac * tw / w <= th / h else "по высоте страницы"
print(f"масштаб на странице: {scale:.2f} ({limit})")
if scale > 1.05:
    print("  рисунок будет растянут: уменьшите width в \\includegraphics")
if font:
    onpage = float(font) * 0.75 * scale
    verdict = "читаемо" if onpage >= 9 else ("на грани" if onpage >= 7 else "МЕЛКО")
    print(f"кегль на странице: {onpage:.1f} пт ({verdict}; цель не ниже 9 пт)")
EOF
