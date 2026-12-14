#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/.."
.venv/bin/python -c 'from braille_reader.voice import VoicePanel; import pathlib; assert pathlib.Path("braille_reader/voice.html").is_file()'
dir=/etc/systemd/system/braille-reader.service.d
sudo mkdir -p "$dir"
printf '%s\n' '[Service]' 'Environment=BRAILLE_VOICE=1' | sudo tee "$dir/voice.conf" >/dev/null
sudo systemctl daemon-reload
sudo systemctl restart braille-reader
for i in {1..30}; do
    if curl --noproxy '*' -fsS -H 'X-Panel: 1' http://127.0.0.1:8765/state 2>/dev/null | grep -q '"seq"'; then
        echo '음성 패널 준비 완료'
        exit 0
    fi
    sleep 1
done
echo '음성 패널 시작 실패. sudo journalctl -u braille-reader -n 20 --no-pager 로 확인하세요.'
exit 1
