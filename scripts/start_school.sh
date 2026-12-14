#!/usr/bin/env bash
# Run from the Pi checkout as the owner of the existing braille-reader service.
set -euo pipefail
cd "$(dirname "$0")/.."
case ${1:-mock} in
    mock) display=" --mock-display" ;;
    servo) display="" ;;
    *) echo "사용법: bash scripts/start_school.sh [mock|servo]" >&2; exit 2 ;;
esac
[[ "$PWD" =~ ^/[a-zA-Z0-9_./-]+$ ]] || exit 2
unit=braille-reader.service
dir=/etc/systemd/system/$unit.d
.venv/bin/python -c 'from braille_reader import voice, deskew, line_reader; import picamera2, rapidocr'
test -s braille_reader/voice.html
systemctl cat "$unit" >/dev/null
if ! systemctl is-active --quiet "$unit" && curl --noproxy '*' -s --max-time 2 http://127.0.0.1:8765/ >/dev/null; then
    echo "8765 포트 사용 중. 수동 실행 터미널에서 Ctrl+C를 누른 후 다시 실행하세요."
    exit 1
fi
sudo mkdir -p "$dir"
sudo tee "$dir/zz-school-start.conf" >/dev/null <<EOF
[Service]
User=$(id -un)
WorkingDirectory=$PWD
ExecStart=
ExecStart=$PWD/.venv/bin/python -u -m braille_reader$display
Environment=BRAILLE_VOICE=1 BRAILLE_PRESENTATION=1
KillSignal=SIGINT
Restart=on-failure
RestartSec=3
EOF
sudo systemctl daemon-reload
sudo systemctl enable "$unit"
sudo systemctl restart "$unit"
for i in {1..30}; do
    if systemctl is-active --quiet "$unit" && systemctl is-enabled --quiet "$unit" &&
       curl --noproxy '*' --max-time 2 -fs -H 'X-Panel: 1' http://127.0.0.1:8765/state | grep -q '"seq"'; then
        echo "손끝학교 자동 실행 등록 및 웹 응답 확인 완료 (발표용 OCR, ${1:-mock})"
        exit 0
    fi
    sleep 1
done
echo "웹 응답 확인 실패. sudo journalctl -u braille-reader -n 25 --no-pager 로 확인하세요."
exit 1
