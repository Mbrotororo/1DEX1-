#!/usr/bin/env bash
# Вставки для ролика «Какой сервер лучше»: короткие монтажи из готового фильма
# «Война серверов» (свой же материал канала). Сам фильм и вставки в репозиторий
# не кладём — public/video2/ в .gitignore.
#
#   scripts/v2-inserts.sh /путь/к/HolyWorld_vs_FunTime_full.mp4
#
# Каждая вставка — несколько кусков фильма подряд (начало:конец в секундах), без звука.
# Вставка длиннее, чем нужно по сценарию: ролик берёт столько, сколько длится фраза.
set -euo pipefail
FILM="${1:?укажи путь к фильму}"
OUT="$(dirname "$0")/../public/video2/inserts"
mkdir -p "$OUT"

cut_insert() {
	local name="$1"
	shift
	local filter="" n=0
	for seg in "$@"; do
		local a="${seg%%:*}" b="${seg##*:}"
		filter+="[0:v]trim=start=${a}:end=${b},setpts=PTS-STARTPTS[v${n}];"
		n=$((n + 1))
	done
	local ins=""
	for ((i = 0; i < n; i++)); do ins+="[v${i}]"; done
	filter+="${ins}concat=n=${n}:v=1:a=0,fps=30,format=yuv420p[out]"
	ffmpeg -loglevel error -y -i "$FILM" -filter_complex "$filter" -map "[out]" -an -c:v libx264 -crf 16 -preset medium -g 15 "$OUT/${name}.mp4"
	echo "$name: $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT/${name}.mp4") с"
}

# анархия: две армии сходятся, дуэли на мечах и трезубцах
cut_insert anarchy 263.7:266.2 270.9:273.2 276.2:278.0 288.3:290.0 284.3:286.2
# спавн HolyWorld: ледяные буквы, площадь сверху, ПК
cut_insert hwSpawn 1042.9:1047.5 1047.7:1052.9 1069.7:1071.8
# разлом: трещина в небе, из неё летят бойцы FunTime
cut_insert rift 193.4:196.6 204.4:208.6 209.8:212.2
# осада: бой двух армий на площади
cut_insert siege 1205.8:1209.8 1212.8:1216.0 1223.8:1228.2
