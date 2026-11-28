# Project Context for Antigravity — Ford Territory Smart Power Window

> Synchronized against the checked-out source code on `2026-11-28` (branch `main`, commit `eb58bb4`). Always treat the actual source files as the primary source of truth, and distinguish **implemented in firmware/server** from **bench-validated on vehicle hardware**.
>
> Language preference: communicate with the project owner in **Vietnamese**; use conventional English names in source code, comments, and technical documentation when appropriate.

---

## 1. Project Identity and Goal

- **Project type:** Final-year graduation project in Automotive Engineering Technology.
- **GitHub remote:** `https://github.com/dienakdz/ford-territory-smart-window-control.git` (`origin/main`).
- **Scope:** Prototype smart electric **front passenger window** control for **Ford Territory**.
- **Implemented capabilities in current source tree:**
  1. **Manual & AUTO UP/DOWN control** via 4-mode analog physical switch (`GPIO1`).
  2. **Adaptive anti-pinch protection** during `AUTO UP` and timed-step `UP` movements using `ACS712` current sensing (`GPIO10`) against an NVS-stored baseline + experimental 1-second reversal (`ENABLE_EXPERIMENTAL_REVERSE = true`, `ANTI_PINCH_MARGIN_MV = 20`).
  3. **Baseline calibration (`CAL`)** via boot/runtime switch gesture (`AUTO DOWN 2s -> RELEASE -> AUTO UP 2s`) or Web Dashboard, saved to ESP32 NVS Flash (`Preferences` namespace `fordwin`, key `cal_v1`).
  4. **Travel-time calibration (`TIMING`)** measuring full UP and DOWN durations and storing them in NVS (`time_up`, `time_down`) for fractional positioning (`1/2`, `1/3`, `2/3`).
  5. **Vietnamese Push-to-Talk (Click-to-Talk) voice control** via `INMP441` I2S mic (`GPIO14/15/16`) + `PTT` button (`GPIO2`) / Web button -> `WIFI_AP_STA` -> Laptop Flask server -> Google STT (`vi-VN`) + 2-layer Vietnamese NLP matcher (`nlp/normalizer.py`, `nlp/matcher.py`, `nlp/profiles.py`).
  6. **Spoken Vietnamese audio feedback** via `MAX98357A` I2S amplifier (`GPIO17/18/21`) + embedded PCM16 clips (`audio_data.cpp`), currently configured with `SPEAKER_FEEDBACK_VOICE_ONLY = true`.
  7. **Dual-mode Wi-Fi & realtime Web Dashboard** (`WIFI_AP_STA`: SoftAP `FORD-WINDOW-DEBUG` at `http://192.168.4.1` + iPhone Hotspot STA static IP `http://172.20.10.3`).
- **Safety principle:** Voice control and Web triggers pass through the same `motorRun()` / `motorRunTimed()` safety checks (limit switches, deadtime, `baselineValid` gate for UP, max run timeout, and anti-pinch monitoring).

---

## 2. Actual Repository Tree

```text
ford-territory-smart-window-control/
├── ANTIGRAVITY_PROJECT_CONTEXT.md
├── ANTIGRAVITY_CONTEXT_FordTerritory_AntiPinch.md
├── README.md
├── esp32-firmware/
│   ├── HUONG_DAN_FordWindow_WiFi_AP_Debug.txt      # Legacy AP-diagnostic doc (historical)
│   └── FordTerritoryWindow/
│       ├── FordTerritoryWindow.ino                 # Main setup() / loop() orchestration
│       └── src/
│           ├── config/
│           │   ├── config.h                        # GPIO pins, thresholds, Wi-Fi, timing, voice/speaker config
│           │   └── types.h                         # Enums (MotorState, SwitchMode, RunMode, CalPhase, MeasurePhase, VoiceCommandReq) & CalibrationRecord
│           ├── motor/
│           │   ├── motor_control.h / .cpp          # BTS7960 PWM/EN control, deadtime, limits, timed steps
│           ├── switch/
│           │   ├── switch_control.h / .cpp         # 4-mode analog switch ADC decoding & mode handler
│           ├── anti_pinch/
│           │   ├── anti_pinch.h / .cpp             # ACS712 ADC sampling, stall detection, 1s reversal
│           ├── calibration/
│           │   ├── calibration.h / .cpp            # Boot/runtime CAL gesture & baseline learning state machine
│           ├── timing/
│           │   ├── timing_calibration.h / .cpp     # Automated full-travel UP/DOWN duration measurement
│           ├── storage/
│           │   ├── nvs_storage.h / .cpp            # Preferences ("fordwin") persistence for cal_v1, time_up, time_down
│           ├── voice/
│           │   ├── voice_control.h / .cpp          # Core 0 FreeRTOS task, INMP441 I2S capture, PTT button, Flask HTTP client
│           ├── speaker/
│           │   ├── speaker_control.h / .cpp        # FreeRTOS task, MAX98357A stereo I2S output & callbacks
│           │   └── audio_data.h / .cpp             # Embedded 16kHz mono PCM16 audio arrays (PROGMEM)
│           ├── web/
│           │   ├── web_server.h / .cpp             # WIFI_AP_STA, WebServer port 80, HTML dashboard & JSON/POST APIs
│           └── logger/
│               └── logger.h / .cpp                 # Thread-safe ring buffer (90 x 148 chars) + Serial output
└── voice-processing-server/
    ├── config.py                                   # Flask host/port, audio specs, Google STT & NLP threshold
    ├── server_voice.py                             # Flask app: GET /ping, POST /recognize
    ├── generate_audio.py                           # Utility generating src/speaker/audio_data.{h,cpp} via Google TTS + miniaudio
    ├── last_voice.wav                              # Diagnostic mono 16kHz WAV saved on /recognize
    ├── audio/
    │   ├── __init__.py
    │   └── recognizer.py                           # Peak/RMS metrics, WAV dump, digital AGC, 400ms padding, Google STT
    ├── nlp/
    │   ├── __init__.py
    │   ├── normalizer.py                           # Vietnamese NFC normalization & STT homophone/fraction fixes
    │   ├── profiles.py                             # COMMAND_PROFILES for 8 window commands
    │   └── matcher.py                              # Word-boundary direction locking + difflib fallback
    └── network/
        ├── __init__.py
        └── utils.py                                # Laptop IP detection against 172.20.10.1
```

> Note: Earlier sketch names mentioned in historical chats (`ESP32_VOICE_LAN.ino`, `chongket.ino`, `01_test_micro_INMP441.ino`, `main.py`, `requirements.txt`) are **not** present in this repository.

---

## 3. Hardware Inventory & Verified GPIO Mapping (`src/config/config.h`)

| Subsystem / Part | ESP32-S3 GPIO | Verified Firmware Configuration |
|---|---|---|
| **ESP32-S3 N16R8** | MCU | 16 MB Flash, 8 MB OPI PSRAM (`psramFound()` checked at boot); 12-bit ADC (`analogReadResolution(12)`) |
| **BTS7960 Motor Driver** | `GPIO4` (`RPWM`), `GPIO5` (`LPWM`), `GPIO6` (`REN`), `GPIO7` (`LEN`) | `MOTOR_SPEED_PWM = 180` (~70% duty); `MOTOR_DIRECTION_DEADTIME_MS = 150`; `MAX_RUN_MS = 8000` |
| **Upper / Lower Limit Switches** | `GPIO8` (`LIMIT_TOP`), `GPIO9` (`LIMIT_BOTTOM`) | `INPUT_PULLUP`, NC logic assumed (`LOW` normal closed, `HIGH` when reached/open) |
| **4-Mode Analog Window Switch** | `GPIO1` (`SWITCH_ADC_PIN`) | `ADC_11db`, 4-sample average, `40 ms` debounce (`SW_RELEASED >=2850 mV`, `SW_UP 2250..2800`, `SW_AUTO_UP 1400..2050`, `SW_DOWN 550..1150`, `SW_AUTO_DOWN <=280`) |
| **ACS712 Current Sensor** | `GPIO10` (`ACS_ADC_PIN`) | `ADC_11db`, 10-sample average via voltage divider; wired so UP load increases ADC voltage |
| **INMP441 Digital I2S Mic** | `GPIO14` (`BCLK/SCK`), `GPIO15` (`WS`), `GPIO16` (`DIN/SD`) | `I2S_MODE_STD`, `16 kHz`, 32-bit mono left slot (`L/R` pin tied to `GND`) |
| **Voice PTT Button** | `GPIO2` (`VOICE_BUTTON_PIN`) | `INPUT_PULLUP`, active `LOW` (switch between `GPIO2` and `GND`), `50 ms` debounce |
| **MAX98357A I2S Amp + Speaker** | `GPIO17` (`BCLK`), `GPIO18` (`LRC/WS`), `GPIO21` (`DIN`) | `I2S_MODE_STD`, `16 kHz`, 16-bit stereo slot (mono duplicated to L/R); `SPEAKER_VOLUME = 0.75f` |

### Power & Wiring Overview (Confirmed by Owner, 2026-11-28)
- See [HARDWARE_WIRING_REFERENCE.md](HARDWARE_WIRING_REFERENCE.md) for the full power tree and pinout reference.
- **12 V DC battery** -> positive lead goes through an **ignition key switch** (`+12V Switched`), then splits into two branches sharing a **common GND**:
  1. **Logic branch:** `+12V Switched` -> **LM2596 buck converter** (~5 V output) -> powers `ESP32-S3`, `ACS712`, `BTS7960` logic, and `MAX98357A` driving the `4-ohm 3-W` speaker (`INMP441` uses 3.3 V from `ESP32-S3`).
  2. **Power/motor branch:** `+12V Switched` -> in series through `ACS712` (`IP+`/`IP-`) -> `BTS7960` power input (`B+`/`B-`) -> `M+`/`M-` to the window motor. Because `ACS712` sits ahead of the H-bridge, measured current flows in one direction regardless of motor UP/DOWN polarity.

### Hardware details NOT defined in source code (verify values on physical circuit)
- Exact voltage output setting of `LM2596` (~5 V), fuse/E-stop rating on the 12 V line, and USB-vs-external 5 V isolation/OR-ing diode on the ESP32-S3 board.
- Exact resistor divider values for `GPIO1` (4-mode switch) and `GPIO10` (`ACS712 OUT`).
- Exact `ACS712` current rating (`5A` / `20A` / `30A`).
- `MAX98357A` `GAIN` and `SD` pin strapping.

---

## 4. Dual-Core Runtime & Voice-to-Motor Architecture

```text
Trigger: Physical PTT (GPIO2) / Web POST /api/voice/record / Serial 'R'
  -> speakerStop() (if PTT pressed)
  -> Core 0: VoiceTaskCore0 (stack 10240)
      -> allocates 96,000 B (ps_malloc on PSRAM, fallback malloc)
      -> captures 3s from INMP441 (16 kHz, >>16 * VOICE_MIC_GAIN=2, DC-blocker alpha=0.985, skip first 200 samples)
      -> local peak gate: skip if peak < VOICE_MIN_SPEECH_PEAK (180)
      -> HTTP POST http://172.20.10.2:5000/recognize (Content-Type: application/octet-stream)
      -> frees 96 KB buffer immediately
  -> Laptop Python Flask server (voice-processing-server/server_voice.py, 0.0.0.0:5000)
      -> checks len >= 8000 B, logs peak/RMS, writes last_voice.wav
      -> skips if peak < 45
      -> digital AGC boost if 300 < peak < 12000 (up to 3.5x) + 400 ms zero-padding
      -> Google SpeechRecognition (vi-VN, timeout 10s, requires internet)
      -> NLP normalizer + 2-layer matcher (word-boundary direction lock + fuzzy threshold 0.72)
      -> HTTP response body: "<COMMAND>:<display_text>"
  -> Core 0 parses command -> sets volatile voicePendingReq
  -> Core 1: loop() -> checkVoicePendingReq()
      -> checks baselineValid for all UP commands
      -> executes motorRun(up, MODE_AUTO, true) or motorRunTimed(up, durationMs, true)
      -> monitorLimits() / monitorRunTimeout() / monitorAntiPinch() / monitorAntiPinchReverse()
      -> notifyWindowMotionCompleted() / notifyWindowAntiPinch() -> MAX98357A audio playback
```

### Supported Voice Commands vs. `VoiceCommandReq` Enum
- **Returned by `nlp/matcher.py` and handled in `voice_control.cpp`:**
  - `AUTO_UP` (or `UP`), `AUTO_DOWN` (or `DOWN`)
  - `UP_HALF`, `UP_THIRD`, `UP_TWO_THIRDS`
  - `DOWN_HALF`, `DOWN_THIRD`, `DOWN_TWO_THIRDS`
  - `UNKNOWN` (no motor action)
- **Important mismatch in codebase:** `VOICE_REQ_STOP` is defined in `src/config/types.h`, **but** `nlp/matcher.py` intentionally maps `IGNORE_KEYWORDS` (`"dừng"`, `"ngừng"`, `"ngưng"`, `"stop"`, `"thôi"`, `"đứng lại"`) to `UNKNOWN`, and `checkVoicePendingReq()` has no `VOICE_REQ_STOP` branch. Therefore voice `STOP` is **not** currently active; physical switch or limit/anti-pinch handles stopping.

---

## 5. Network Topology & HTTP Endpoints

- **ESP32 Wi-Fi Mode:** `WIFI_AP_STA`
  - **SoftAP (fallback/local):** SSID `FORD-WINDOW-DEBUG`, IP `192.168.4.1` (credentials in `src/config/config.h`).
  - **STA (iPhone Hotspot LAN):** Connects to `STA_SSID` configured in `config.h`, static IP `172.20.10.3`, subnet `255.255.255.240` (`/28`), gateway/DNS `172.20.10.1`. *(Note: stale comments in `FordTerritoryWindow.ino` and `web_server.h` still mention `172.20.10.50`, while active code in `config.h`, `web_server.cpp`, and `server_voice.py` uses `172.20.10.3`.)*
- **Laptop Flask Server (`config.py`):** `http://0.0.0.0:5000` (expected by ESP32 at `FLASK_SERVER_BASE = "http://172.20.10.2:5000"`).
  - `GET /ping` -> `"PONG"`
  - `POST /recognize` -> `COMMAND[:transcription]`
- **ESP32 Web Server (`src/web/web_server.cpp`, port `80`):**
  - `GET /` -> Embedded HTML Dashboard (adaptive polling: `250 ms` when moving/CAL/timing, `1000 ms` idle)
  - `GET /api/status` -> JSON telemetry + last 20 log lines
  - `GET /api/logs` -> JSON full ring buffer (up to 90 lines)
  - `POST /api/voice/record` -> triggers `triggerVoiceListen()`
  - `/api/cal/start`, `/api/cal/abort` -> starts/aborts baseline calibration
  - `POST /api/timing/measure_up`, `/api/timing/measure_down`, `/api/timing/abort` -> starts/aborts travel-time calibration
  - `POST /api/speaker/test?type=up|down|pinch` -> tests `MAX98357A` clips

- **ESP32 Serial Debug Commands (`115200` baud in `FordTerritoryWindow.ino`):**
  - `R`/`r`: trigger 3s voice recording
  - `P`/`p`: ping Flask `/ping`
  - `S`/`s`, `D`/`d`, `A`/`a`: test speaker clips (`SOUND_UP_DONE`, `SOUND_DOWN_DONE`, `SOUND_ANTI_PINCH`)

---

## 6. Anti-Pinch, Calibration & Timing Parameters (`src/config/config.h`)

- `ANTI_PINCH_MARGIN_MV = 20` (threshold = `savedCal.baselineMv + 20`)
- `ENABLE_EXPERIMENTAL_REVERSE = true`, `ANTI_PINCH_REVERSE_MS = 1000`
- `ACS_IGNORE_START_MS = 350`, `ACS_STALL_CONFIRM_MS = 150`
- `CAL_BOOT_HOLD_MS = 2000`, `CAL_BOOT_NEXT_MS = 3000`
- `CAL_SAMPLE_INTERVAL_MS = 40`, `CAL_IGNORE_SAMPLE_START_MS = 550`, `CAL_HARD_TIMEOUT_MS = 8000`
- `CAL_MIN_SAMPLES = 20`, `CAL_MAX_SAMPLES = 210`
- `CAL_MIN_SIGNAL_ABOVE_IDLE_MV = 40`, `CAL_MAX_P10_P90_SPREAD_MV = 250`
- `CAL_TOP_STALL_ABOVE_IDLE_MV = 550`, `CAL_TOP_STALL_CONFIRM_MS = 150`
- `FULL_TRAVEL_TIME_UP_MS = 5200`, `FULL_TRAVEL_TIME_DOWN_MS = 4800` (overridden by NVS `time_up`/`time_down` once measured)
- `SPEAKER_FEEDBACK_VOICE_ONLY = true`, `SPEAKER_VOLUME = 0.75f`

---

## 7. Current Engineering & Hygiene Notes

1. **Anti-pinch validation status:** Firmware logs still tag detections `(UNVALIDATED)`. `ANTI_PINCH_MARGIN_MV = 20` and `ENABLE_EXPERIMENTAL_REVERSE = true` are active in code, so physical bench testing with force/fixture protection (never body parts) is required before treating anti-pinch as safety-validated.
2. **Hardcoded Wi-Fi credentials & tracked WAV:** `src/config/config.h` contains plain-text `STA_SSID`, `STA_PASSWORD`, and `AP_PASSWORD`; `voice-processing-server/last_voice.wav` is tracked in git. Avoid leaking private credentials in public commits or summaries.
3. **Recent motor/voice/speaker integration (`eb58bb4`):** `anti_pinch.cpp`, `config.h`, `motor_control.{h,cpp}`, `speaker_control.{h,cpp}`, and `voice_control.cpp` pass `isVoiceDriven` explicitly via `motorRun(..., voiceDriven)` / `motorRunTimed(..., voiceDriven)`, centralize feedback in `notifyWindowMotionCompleted()` / `notifyWindowAntiPinch()`, and enable `SPEAKER_FEEDBACK_VOICE_ONLY = true`.
4. **No automated test suite in repo yet:** Neither `esp32-firmware/` nor `voice-processing-server/` currently includes automated unit tests or hardware-in-the-loop stubs; hardware tests must be verified directly with the owner's approval.
