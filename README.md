# 손끝학교 | 온디바이스 AI 기반 한글 점자 학습 키트

손끝학교는 음성으로 글자를 듣고 손끝으로 여섯 점을 만져 보며 한글 점자를 익히는 교육 키트입니다. 점의 위치부터 연습한 뒤 직접 고른 글을 카메라로 찍어 한 칸씩 읽을 수 있습니다.

[설치와 실행](#설치와-실행) · [배선도](docs/배선도.md) · [조립 방법](docs/기구.md) · [실험 결과와 보정 기록](progress.md)

## 세 가지 사용 방법

| 화면 | 사용 방법 |
|---|---|
| 점자 학습 | 단원을 고르고 음성 안내에 맞춰 올라온 점을 만져 봅니다. ‘이전’, ‘듣기’, ‘다음’으로 반복합니다. |
| 퀴즈 | 단원을 고른 뒤 문제를 듣고 손끝으로 점을 확인합니다. 정답을 말하면 피드백을 들을 수 있습니다. |
| 독서 | ‘카메라 촬영’을 누르거나 ‘촬영’이라고 말합니다. ‘문장 입력’으로 직접 쓴 글도 읽을 수 있습니다. 점자를 한 칸씩 따라간 뒤 문장 전체를 다시 듣습니다. |

**여러 문장 읽기** — 한 문장을 점자로 출력하고 문장 전체를 읽은 뒤 기다립니다. 음성 독서에서는 안내를 듣고 “계속”이라고 말하세요. 화면의 재생 버튼이나 2번 버튼 길게 누르기로도 이어갈 수 있습니다. 마지막 문장 낭독과 핀 내림이 모두 끝나면 “독서를 마쳤습니다.”라고 안내합니다.

독서 중에는 1번으로 촬영하고 2번과 3번으로 다음 칸과 이전 칸을 탐색합니다. 다음 버튼을 1초 이상 누르면 자동 읽기를 켜거나 끕니다. 시작 속도는 한 칸에 1.6초입니다.

**4번은 음성 안내 버튼입니다.** 노트북에서 손끝학교 웹을 열고 음성을 활성화하세요. 짧게 누르면 현재 글자와 올라온 점을 읽습니다. 퀴즈에서는 문제와 보기를 다시 들려줍니다. 1초 이상 누르면 현재 모드의 사용법을 안내합니다. 자동 읽기는 안내 중 멈추며 2번을 길게 눌러 이어갈 수 있습니다.

## AI와 점자 출력은 어떻게 연결되나요?

1. **촬영** — Raspberry Pi 4B에 연결한 Camera Module 3가 2304×1296 사진을 찍습니다.
2. **글줄 분리** — 발표 모드에서는 기울기를 바로잡고 가로 방향으로 글자가 모인 구간을 찾아 줄별로 자릅니다. 줄을 찾지 못하면 전체 이미지로 인식을 시도합니다.
3. **한글 인식** — 라즈베리파이에서 RapidOCR와 ONNX Runtime으로 사전 학습된 [PP-OCRv5 한국어 모바일 인식 모델](https://github.com/PaddlePaddle/PaddleOCR/blob/main/configs/rec/PP-OCRv5/multi_language/korean_PP-OCRv5_mobile_rec.yml)을 실행합니다. CNN으로 글자 특징을 추출하고 SVTR로 문맥을 반영한 뒤 CTC로 문자열을 얻습니다. 신뢰도가 0.8 미만인 줄은 `(판독불가)`로 표시합니다.
4. **점자 변환** — 한글을 초성·중성·종성으로 나누고 약자·약어 등 점자 규칙을 적용합니다. 직접 입력한 문장은 촬영과 OCR을 건너뜁니다.
5. **촉각과 음성** — PCA9685가 서보 6개를 제어해 한 칸을 표현합니다. 노트북 브라우저가 음성 안내와 명령 인식을 담당합니다.

AI는 촬영한 글을 읽는 데 쓰입니다. 별도 모델 학습이나 GPT 호출은 없습니다. 최초 모델 다운로드에는 인터넷이 필요합니다. 이후 OCR은 기기에서 처리하며 브라우저 음성 기능은 환경에 따라 인터넷이 필요할 수 있습니다.

## 설치와 실행

### 이미 설치한 장치

라즈베리파이에서 서비스 상태를 확인합니다. `active`이면 바로 아래의 노트북 연결 단계로 이동합니다.

~~~bash
cd ~/sonkkeut-school
systemctl is-active braille-reader
systemctl is-enabled braille-reader
~~~

중지한 서비스를 다시 켤 때는 `sudo systemctl start braille-reader`를 실행합니다. 실행 모드는 마지막으로 등록한 설정을 따릅니다.

### 노트북 연결

1. VS Code의 Remote SSH로 라즈베리파이에 접속합니다.
2. **포트(PORTS)** 탭에서 `8765`를 전달합니다. 전달된 주소가 `localhost:8765`인지 확인합니다.
3. 노트북 Chrome에서 [손끝학교 열기](http://localhost:8765/). 음성 기능을 켜고 마이크 접근을 허용합니다. 다른 로컬 포트가 배정되었다면 그 포트로 접속합니다.

SSH 연결을 유지합니다. 장치가 자동으로 시작되어도 노트북에서 웹을 열려면 포트 전달이 필요합니다.

### 처음 설치하는 장치

시험 환경은 Raspberry Pi OS Bookworm 64비트와 Python 3.11입니다. 카메라, 버튼 4개, PCA9685, 서보 6개, 서보용 별도 5V 전원과 점자 셀을 준비합니다. [배선도](docs/배선도.md)를 참고하세요.

~~~bash
git clone https://github.com/fgsltw/ocr-braille-device.git ~/sonkkeut-school
cd ~/sonkkeut-school
bash scripts/install_pi.sh
sudo install -m 0644 scripts/braille-reader.service /etc/systemd/system/braille-reader.service
sudo systemctl daemon-reload
bash scripts/start_school.sh mock
~~~

기본 서비스 파일 설치는 신규 설치 시 한 번만 합니다. `start_school.sh`는 일반 사용자로 실행합니다. 현재 계정과 경로를 등록하고 웹 음성 기능과 발표용 OCR을 켠 뒤 자동 시작과 웹 응답을 확인합니다.

- **mock**은 점자 출력만 모의 실행합니다. 카메라와 버튼은 실제 장치를 사용합니다. 인자를 생략해도 이 모드로 전환됩니다.
- **servo**는 실제 핀을 움직입니다. 아래 점검과 장치별 각도 보정을 마친 뒤 `bash scripts/start_school.sh servo`를 실행합니다.

### 부품 점검과 보정

서비스와 수동 프로그램이 동시에 장치를 사용하지 않도록 먼저 `sudo systemctl stop braille-reader`를 실행합니다.

| 대상 | 명령 | 확인 사항 |
|---|---|---|
| 제어 보드 | `sudo i2cdetect -y 1` | 주소 `40` 응답 |
| 카메라 | `rpicam-hello -t 2000` | 카메라 초기화 |
| 버튼 | `.venv/bin/python -m scripts.button_test` | 네 버튼 입력 |
| 점자 셀 | `.venv/bin/python -m braille_reader.servo_test` | 1~6번 개별 움직임과 전체 동작 |
| 문장 | `.venv/bin/python -m braille_reader.servo_test --text 가나다` | ⠫ ⠉ ⠊ 순서 |

[config.py](braille_reader/config.py)의 각도는 현재 조립품 기준입니다. 다른 장치는 링크와 핀의 이동 범위를 먼저 확인하세요. 점검을 마치면 수동 프로그램을 종료하고 `sudo systemctl start braille-reader`로 복귀합니다.

### 연결이나 촬영이 멈출 때

~~~bash
sudo journalctl -u braille-reader -n 30 --no-pager
curl -fsS -H 'X-Panel: 1' http://127.0.0.1:8765/state
~~~

- `No I2C device at address: 0x40`이 뜨면 제어 보드의 전원과 배선을 확인합니다. 서보가 없으면 `mock`을 사용합니다.
- 라즈베리파이에서 상태 응답은 오는데 웹이 끊기면 SSH 포트 전달과 브라우저 주소를 확인합니다.
- 촬영 후에는 로그의 촬영 저장, OCR, 점자 출력을 순서대로 확인합니다. `captures/last.jpg`와 `captures/last_processed.png`에는 마지막 문서가 남으므로 공유할 때 주의하세요.

## 부품 없이 PC에서 먼저 해보기

```bash
pip install -r requirements-dev.txt
python -m pytest                       # 점자 변환 테스트
python -m braille_reader --mock        # "가나다"를 터미널 점자 셀로 출력
python -m braille_reader --mock --text "안녕하세요"
python -m braille_reader --mock --text "그리고 안녕"   # 약어 + 약자
python -m braille_reader --mock --text "3시에 만나요!"  # 숫자 + 문장부호
python -m braille_reader --mock --no-abbrev   # 약자·약어 없이 풀어 쓰기
```

### 사진으로 해보기 (카메라 대신 휴대폰 사진)

```bash
pip install rapidocr onnxruntime        # OCR 엔진 (PP-OCRv5 한국어 모델은 처음 실행 때 자동으로 내려받음, 약 13MB)
python -m braille_reader --mock --image samples/sample_shadow.jpg
python -m braille_reader --mock --image doc.jpg      # 휴대폰으로 찍은 문서
```

`c`(촬영)를 누르면 인식한 줄마다 신뢰도와 걸린 시간, 변환된 점자가 나온다. Windows에서 설치 중 "파일 이름이 너무 깁니다" 오류가 나면 저장소를 `C:\braille`처럼 짧은 경로에 두고 다시 설치한다.

`--mock`에서는 키보드로 조작한다: `c`=촬영, `n`=다음, `p`=이전, `r`=처음부터, `s`=다시 출력, `a`=자동 읽기 켜기/끄기, `q`=종료 (입력 후 Enter).

**자동 읽기**: 버튼 2를 1초 이상 누르면(키보드 `a`) 셀이 일정 간격으로 넘어간다. 자동 읽기 중에는 버튼 2/3(`n`/`p`)이 빠르게/느리게(셀당 2.4~0.56초, 5단계)로 바뀌고, 독서에서는 마지막 칸을 설정된 시간만큼 유지한 뒤 여섯 점을 모두 내린다. 수동 이동과 한 칸짜리 문서에도 적용된다. 마지막 칸을 다시 만져 보려면 4번을 짧게 누른다. 간격은 `config.py`의 `AUTO_READ_INTERVALS_SEC`에서 바꾼다.

## 3D 프린트 부품 (점자 셀·카메라 스탠드)

업체 주문용 파일은 [hardware/order/](hardware/order/) (5개, 모두 수량 1 — 작은 부품은 런너로 묶음), 낱개 STL은 [hardware/stl/](hardware/stl/). 주문 설정은 [주문 목록](docs/기구.md#출력-목록-최종-주문-2026-11-25), 조립은 **[조립 순서](docs/기구.md#조립-순서)**, 카메라 거치대는 [직접 만들기](docs/기구.md#카메라-거치대--직접-만들기-현재-방식)를 따른다.

## 코드와 자료

- [카메라 입력](braille_reader/sources.py) → [기울기 보정](braille_reader/deskew.py) → [글줄 분리](braille_reader/line_reader.py) → [OCR](braille_reader/ocr.py)
- [점자 변환](braille_reader/braille.py) → [칸 이동](braille_reader/navigator.py) → [서보 출력](braille_reader/display.py)
- [웹 화면](braille_reader/voice.html) · [웹 통신](braille_reader/voice.py) · [버튼](braille_reader/controls.py) · [실행 루프](braille_reader/app.py)
- [초기 기획안](docs/기획안.md) · [초기 조작 흐름](docs/와이어프레임.md) · [음성 패널 참고](docs/음성.md)

## 현재 한계

한 번에 한 칸을 출력합니다. 영어와 일부 특수기호는 건너뛸 수 있습니다. 발표 모드는 줄 간격이 분명한 인쇄체에 맞췄습니다. 손글자, 표, 여러 단으로 나뉜 문서는 별도 검증이 필요합니다.
