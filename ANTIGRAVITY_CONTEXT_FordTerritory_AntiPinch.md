# ANTIGRAVITY HANDOFF — Ford Territory Window Control / Adaptive Anti-Pinch

> **Ngôn ngữ trao đổi:** Tiếng Việt. **Đồng bộ theo source code thực tế ngày:** `28/11/2026` (nhánh `main`, commit `eb58bb4`).  
> **Quan trọng:** Tài liệu này tóm tắt cấu trúc, tham số và logic hiện có trong source code. Các số liệu VOM ở mục 3 là **dữ liệu đo lịch sử từ 07/11/2026**; mọi ngưỡng anti-pinch (`+20 mV`), thời gian hành trình và cơ chế đảo chiều **cần tiếp tục được kiểm chứng an toàn trên đồ gá và cơ cấu kính thật**.

---

## 1. Mục tiêu đồ án và phạm vi code hiện hành

Đề tài: điều khiển kính điện thông minh **ghế phụ Ford Territory**, hiện đã tích hợp đầy đủ các phân hệ vào chung một firmware tại [FordTerritoryWindow.ino](esp32-firmware/FordTerritoryWindow/FordTerritoryWindow.ino) kết hợp server Python tại [server_voice.py](voice-processing-server/server_voice.py):

1. **Nâng/hạ thủ công** (giữ `UP` / `DOWN`) và **AUTO UP / AUTO DOWN** qua công tắc analog 4 nấc (`GPIO1`).
2. **Chống kẹt thích ứng (Adaptive Anti-Pinch)** khi `AUTO UP` và nâng theo bước thời gian (`MODE_TIMED_STEP`), dựa trên cảm biến dòng `ACS712` (`GPIO10`) so với `baseline + ANTI_PINCH_MARGIN_MV`. Trong source hiện tại, `ANTI_PINCH_MARGIN_MV = 20` và `ENABLE_EXPERIMENTAL_REVERSE = true` (tự động đảo chiều hạ kính tối đa `1000 ms`).
3. **Hiệu chuẩn baseline (`CAL`)** lưu NVS Flash (`Preferences` namespace `fordwin`, key `cal_v1`) bằng tổ hợp công tắc (lúc boot hoặc bất kỳ lúc nào trong `NORMAL`) hoặc qua nút trên Web Dashboard.
4. **Hiệu chuẩn thời gian hành trình (`TIMING`)** đo tự động chiều lên/xuống toàn phần (`time_up`, `time_down` lưu NVS) để phục vụ các lệnh mở/đóng `1/2`, `1/3`, `2/3`.
5. **Điều khiển giọng nói tiếng Việt (Click-to-Talk):** Bấm nút `PTT` (`GPIO2`) hoặc nút trên Web → `INMP441` thu 3 giây trên Core 0 → gửi qua Wi-Fi (`WIFI_AP_STA`) sang Flask Server (`172.20.10.2:5000`) → Google STT (`vi-VN`) + NLP (`nlp/matcher.py`) → điều khiển motor trên Core 1.
6. **Phản hồi giọng nói bằng loa (`MAX98357A`):** Phát các đoạn PCM16 nhúng sẵn ("Đã nâng kính", "Đã hạ kính", "Kẹt kính, đã hạ kính"). Hiện đang đặt `SPEAKER_FEEDBACK_VOICE_ONLY = true` (chỉ phát khi điều khiển bằng giọng nói).
7. **Wi-Fi chế độ kép (`WIFI_AP_STA`) & Web Dashboard:** Vừa kết nối Hotspot iPhone (`172.20.10.3`) để gọi Flask Server, vừa duy trì SoftAP dự phòng (`192.168.4.1`) để xem thông số/log và kích hoạt CAL / Timing / Voice / Test loa không cần cắm USB.

---

## 2. Phần cứng và GPIO trong source code (`src/config/config.h`)

| Thiết bị | Chân ESP32-S3 | Chi tiết cấu hình trong firmware |
|---|---|---|
| **ESP32-S3** | N16R8 | 16 MB Flash, 8 MB OPI PSRAM (`psramFound()`); ADC 12-bit (`0..4095`) |
| **Driver motor BTS7960** | `RPWM=GPIO4`, `LPWM=GPIO5`, `R_EN=GPIO6`, `L_EN=GPIO7` | `MOTOR_SPEED_PWM = 180` (~70% PWM), `MOTOR_DIRECTION_DEADTIME_MS = 150` |
| **Hành trình trên / dưới** | `LIMIT_TOP=GPIO8`, `LIMIT_BOTTOM=GPIO9` | `INPUT_PULLUP`, logic NC (`LOW` bình thường, `HIGH` khi chạm/hở mạch); chạm đồng thời 2 limit → khóa motor |
| **Công tắc kính 4 nấc analog** | `SWITCH_ADC_PIN=GPIO1` | `ADC_11db`, trung bình 4 mẫu, debounce `40 ms` |
| **Cảm biến dòng ACS712** | `ACS_ADC_PIN=GPIO10` | `ADC_11db`, trung bình 10 mẫu **qua mạch chia áp**; chiều dòng đã đảo để tải UP tăng thì áp tăng |
| **Micro số I²S INMP441** | `SCK/BCLK=GPIO14`, `WS=GPIO15`, `SD/DIN=GPIO16` | `16 kHz`, 32-bit mono kênh trái (`L/R` nối `GND`) |
| **Nút bấm Voice PTT** | `VOICE_BUTTON_PIN=GPIO2` | `INPUT_PULLUP` nội (1 chân vào `GPIO2`, 1 chân nối `GND`), debounce `50 ms` |
| **Loa I²S MAX98357A** | `BCLK=GPIO17`, `LRC/WS=GPIO18`, `DIN=GPIO21` | `16 kHz`, 16-bit Stereo (nhân đôi mẫu mono sang L/R), `SPEAKER_VOLUME = 0.75f` |

### Ngưỡng đọc công tắc analog (`src/switch/switch_control.cpp`)
- `SW_RELEASED`: `>= 2850 mV` (nominal ~3.13 V)
- `SW_UP` (thủ công): `2250 – 2800 mV` (nominal ~2.52 V)
- `SW_AUTO_UP`: `1400 – 2050 mV` (nominal ~1.70 V)
- `SW_DOWN` (thủ công): `550 – 1150 mV` (nominal ~0.85 V)
- `SW_AUTO_DOWN`: `<= 280 mV` (nominal ~0 V)
- Ngoài các dải trên → `SW_UNKNOWN` (dừng motor an toàn).

### Kiến trúc nguồn & đấu dây tổng quan (Chủ dự án xác nhận ngày 28/11/2026)
- Chi tiết đầy đủ xem tại [HARDWARE_WIRING_REFERENCE.md](HARDWARE_WIRING_REFERENCE.md).
- **Nguồn 12V DC từ bình** → dây dương qua **công tắc chìa khóa**, sau công tắc rẽ 2 nhánh dùng chung **Common GND**:
  1. **Nhánh Logic (`LM2596`):** `+12V sau khóa` → mạch hạ áp `LM2596` cấp nguồn cho `ESP32-S3`, `ACS712`, `BTS7960` (logic) và `MAX98357A` kéo loa `4Ω 3W` (`INMP441` dùng nguồn `3.3V` từ ESP32-S3).
  2. **Nhánh Động lực (`ACS712` → `BTS7960`):** `+12V sau khóa` → nối tiếp qua `ACS712` (`IP+/IP-`) → cấp vào chân nguồn động lực `BTS7960` → xuất ra motor kính. Nhờ đặt trước cầu H, dòng qua ACS712 giữ nguyên 1 chiều cho cả nâng/hạ kính.

### Điểm phần cứng chi tiết còn bỏ ngỏ (chưa ghi giá trị linh kiện thụ động)
- Điện áp chỉnh thực tế của `LM2596` (~5V), cầu chì/E-stop nhánh 12V, và sơ đồ cách ly/diode khi cắm USB song song với nguồn ngoài.
- Giá trị điện trở cụ thể trong cầu chia áp của công tắc 4 nấc (`GPIO1`) và của `ACS712` (`GPIO10`).
- Model `ACS712` (`5A`/`20A`/`30A`).
- Cấu hình chân `GAIN`, `SD` trên module `MAX98357A`.

---

## 3. Số liệu VOM lịch sử (đo ngày 07/11/2026)

> Dữ liệu bên dưới được giữ lại để đối chiếu lịch sử đo bằng VOM trước đây; **không tự đồng nhất số đo VOM ngoài chia áp với giá trị `analogReadMilliVolts(GPIO10)`**.

### 3.1. Trước khi đảo chiều dòng qua ACS712 (không còn dùng)
- Motor dừng: `1,67 V` | Nâng/hạ bình thường: `1,57–1,58 V` | Bị cản khi AUTO UP: `1,53–1,55 V`.

### 3.2. Sau khi đảo chiều cặp dây dòng `IP+/IP−` (áp tăng theo tải — hướng đang dùng)
- Motor dừng: `~1,67 V`
- AUTO UP lúc khởi động: `1,93–1,94 V`
- AUTO UP chạy ổn định: `1,87–1,89 V`
- Bị cản/kẹt trong thử nghiệm AUTO UP: `1,97–1,98 V`

> Lưu ý: Từ mức ổn định ~1,88 V lên mức kẹt ~1,975 V chênh ~95 mV (đo bằng VOM). Trong code hiện tại `ANTI_PINCH_MARGIN_MV` đang đặt là **`20 mV`** (nhạy hơn nhiều so với +90 mV trước đây), nên cần theo dõi log `[ACS]` thực tế để tránh kẹt giả (false trigger) do gợn PWM hoặc ma sát gioăng kính.

---

## 4. Tổ chức source code hiện tại (đã tách module)

Thay cho các file đơn lẻ trước đây (`sketch_oct19b.ino`, `FordWindow_Calibration_Stage2.ino`, `FordWindow_CAL_Normal_WiFi.ino`), firmware hiện nằm hoàn toàn trong thư mục `esp32-firmware/FordTerritoryWindow/`:

- [FordTerritoryWindow.ino](esp32-firmware/FordTerritoryWindow/FordTerritoryWindow.ino): Khởi tạo (`setup()`), `loop()` điều phối PTT/Voice, đọc công tắc, `handleTimingMeasure()` / `handleCal()` / `NORMAL`, lệnh debug Serial (`R`, `P`, `S`, `D`, `A`), polling `latestAcsMv` mỗi `50 ms` và `handleWebClient()`.
- `src/config/`:
  - [config.h](esp32-firmware/FordTerritoryWindow/src/config/config.h): Chân GPIO, hằng số thời gian/ngưỡng, thông tin Wi-Fi, PWM, Voice & Speaker.
  - [types.h](esp32-firmware/FordTerritoryWindow/src/config/types.h): `MotorState`, `SwitchMode`, `RunMode`, `CalPhase`, `MeasurePhase`, `CalGestureState`, `VoiceCommandReq`, `CalibrationRecord`.
- `src/motor/` ([motor_control.h](esp32-firmware/FordTerritoryWindow/src/motor/motor_control.h) / [.cpp](esp32-firmware/FordTerritoryWindow/src/motor/motor_control.cpp)): `motorInit()`, `motorStop()`, `motorRun(up, requestedMode, voiceDriven)`, `motorRunTimed(up, durationMs, voiceDriven)`, `monitorLimits()`, `monitorRunTimeout()`.
- `src/switch/` ([switch_control.cpp](esp32-firmware/FordTerritoryWindow/src/switch/switch_control.cpp)): `switchInit()`, `readSwitchMode()`, `handleSwitchModeChange()`.
- `src/anti_pinch/` ([anti_pinch.cpp](esp32-firmware/FordTerritoryWindow/src/anti_pinch/anti_pinch.cpp)): `antiPinchInit()`, `readAcsVoltageMv()`, `monitorAntiPinch()`, `monitorAntiPinchReverse()`.
- `src/calibration/` ([calibration.cpp](esp32-firmware/FordTerritoryWindow/src/calibration/calibration.cpp)): `checkBootCal()`, `trackCalGesture()`, `startCal()`, `handleCal()`, `computeAndSaveCal()`, `exitCal()`, `abortCal()`.
- `src/timing/` ([timing_calibration.cpp](esp32-firmware/FordTerritoryWindow/src/timing/timing_calibration.cpp)): `startMeasureUp()`, `startMeasureDown()`, `abortMeasure()`, `handleTimingMeasure()`.
- `src/storage/` ([nvs_storage.cpp](esp32-firmware/FordTerritoryWindow/src/storage/nvs_storage.cpp)): Đọc/ghi `cal_v1`, `time_up`, `time_down` trong NVS `"fordwin"`.
- `src/voice/` ([voice_control.cpp](esp32-firmware/FordTerritoryWindow/src/voice/voice_control.cpp)): `VoiceTaskCore0` (Core 0, stack `10240`), `monitorVoiceButton()`, `checkVoicePendingReq()`, `testVoiceServerPing()`.
- `src/speaker/` ([speaker_control.cpp](esp32-firmware/FordTerritoryWindow/src/speaker/speaker_control.cpp), [audio_data.cpp](esp32-firmware/FordTerritoryWindow/src/speaker/audio_data.cpp)): `SpeakerTask` (stack `6144`, `tskNO_AFFINITY`), `speakerPlay()`, `speakerStop()`, `notifyWindowMotionCompleted()`, `notifyWindowAntiPinch()`.
- `src/web/` ([web_server.cpp](esp32-firmware/FordTerritoryWindow/src/web/web_server.cpp)): `startWiFi()`, `checkWiFiStatus()`, `handleWebClient()`, HTML dashboard & toàn bộ REST endpoints.
- `src/logger/` ([logger.cpp](esp32-firmware/FordTerritoryWindow/src/logger/logger.cpp)): Ring buffer `90` dòng x `148` ký tự có `portMUX_TYPE` đồng bộ giữa 2 Core.

---

## 5. Tham số & hành vi chi tiết trong firmware hiện tại

### 5.1. Thông số đang áp dụng (`src/config/config.h`)

```cpp
const unsigned long SWITCH_DEBOUNCE_MS = 40;
const unsigned long MAX_RUN_MS = 8000;
const unsigned long ANTI_PINCH_REVERSE_MS = 1000;
const unsigned long MOTOR_DIRECTION_DEADTIME_MS = 150;
const unsigned long ACS_IGNORE_START_MS = 350;
const unsigned long ACS_STALL_CONFIRM_MS = 150;
const unsigned long DEBUG_INTERVAL_MS = 250;

const int ANTI_PINCH_MARGIN_MV = 20;
const bool ENABLE_EXPERIMENTAL_REVERSE = true;

const unsigned long CAL_BOOT_HOLD_MS = 2000;
const unsigned long CAL_BOOT_NEXT_MS = 3000;
const unsigned long CAL_SAMPLE_INTERVAL_MS = 40;
const unsigned long CAL_IGNORE_SAMPLE_START_MS = 550;
const unsigned long CAL_HARD_TIMEOUT_MS = 8000;

const int CAL_MIN_SAMPLES = 20;
const int CAL_MAX_SAMPLES = 210;
const int CAL_MIN_SIGNAL_ABOVE_IDLE_MV = 40;
const int CAL_MAX_P10_P90_SPREAD_MV = 250;
const int CAL_TOP_STALL_ABOVE_IDLE_MV = 550;
const unsigned long CAL_TOP_STALL_CONFIRM_MS = 150;

const uint8_t MOTOR_SPEED_PWM = 180;
const unsigned long FULL_TRAVEL_TIME_UP_MS = 5200;
const unsigned long FULL_TRAVEL_TIME_DOWN_MS = 4800;

const uint32_t VOICE_SAMPLE_RATE = 16000;
const size_t VOICE_RECORD_SECONDS = 3;          // 48,000 samples = 96,000 bytes
const int VOICE_MIC_GAIN = 2;
const int VOICE_MIN_SPEECH_PEAK = 180;

const bool SPEAKER_FEEDBACK_VOICE_ONLY = true;
const float SPEAKER_VOLUME = 0.75f;
```

### 5.2. Chế độ NORMAL & Chống kẹt (`switch_control.cpp`, `anti_pinch.cpp`)
- Nếu đang ở `MODE_ANTI_PINCH_REVERSE` mà người dùng bấm công tắc khác `SW_RELEASED` → `motorStop()` ngay để ưu tiên an toàn.
- `AUTO UP` (từ công tắc) và các lệnh nâng giọng nói (`AUTO_UP`, `UP_HALF`, `UP_THIRD`, `UP_TWO_THIRDS`) **đều bị khóa** nếu `!baselineValid`.
- `monitorAntiPinch()` chạy khi `motorState == MOVING_UP`, `currentRunMode` là `MODE_AUTO` hoặc `MODE_TIMED_STEP`, và `baselineValid == true`.
- Sau `ACS_IGNORE_START_MS` (`350 ms`), nếu `acsMv >= savedCal.baselineMv + 20` duy trì đủ `150 ms`:
  1. `motorStop()` ngay và ghi log `[CHONG KET] ... (UNVALIDATED)`.
  2. Nếu `ENABLE_EXPERIMENTAL_REVERSE && !bottomReached()`: chạy `motorRun(false, MODE_ANTI_PINCH_REVERSE, wasVoice)` để hạ kính trong `1000 ms` (hoặc đến khi chạm `BOTTOM`).
  3. Chỉ phát loa `"Kẹt kính, đã hạ kính"` qua `notifyWindowAntiPinch(wasVoice)` **sau khi motor đã dừng hẳn** để tránh sụt áp nguồn khi khởi động đảo chiều.

### 5.3. Quy trình CAL Baseline (`calibration.cpp`)
- **Cách kích hoạt:**
  1. Giữ tổ hợp `AUTO DOWN 2s -> RELEASE (trong 3s) -> AUTO UP 2s` **khi boot** (`checkBootCal()`) hoặc **bất kỳ lúc nào trong `NORMAL`** (`trackCalGesture()`).
  2. Bấm nút **`BẮT ĐẦU HIỆU CHUẨN (CAL MODE)`** trên Web Dashboard (`POST /api/cal/start`, có thể hủy bằng `POST /api/cal/abort`).
- **Các bước máy trạng thái `handleCal()`:**
  1. `CAL_GO_DOWN`: Khi công tắc nhả (`SW_RELEASED`), tự hạ xuống `BOTTOM` (dừng khi `bottomReached()`, khi người dùng bấm `UP`, hoặc hết `8000 ms`).
  2. `CAL_WAIT_UP`: Chờ người dùng bấm/giữ `UP` hoặc `AUTO UP` (nhấn `DOWN` sẽ hủy CAL). Đọc `calIdleMv`, bắt đầu nâng `MODE_CAL_UP`.
  3. `CAL_COLLECT_UP`: Sau `550 ms` đầu, lấy mẫu `ACS712` mỗi `40 ms` (tối đa `210` mẫu). Kết thúc và gọi `computeAndSaveCal()` khi:
     - Chạm `LIMIT_TOP` (`topReached()`), hoặc
     - Người dùng thả nút về `SW_RELEASED` khi đã đủ `>= 20` mẫu (nếu chưa đủ `20` mẫu thì hủy), hoặc
     - Phát hiện chạm đỉnh cơ học qua dòng (`sample - calIdleMv >= 550 mV` trong `150 ms`) khi đã đủ `>= 20` mẫu, hoặc
     - Đạt timeout `8000 ms` khi đã đủ `>= 20` mẫu.
  4. `computeAndSaveCal()`: Bỏ 5 mẫu cuối nếu `calSampleCount >= 25`, sắp xếp `usable` mẫu, cắt 10% hai đầu (`trim = usable / 10`), tính trung bình làm `baseline`. Kiểm tra `baseline > calIdleMv + 40`, `p90 - p10 <= 250`, `100 <= baseline` và `baseline + margin < 3200` → lưu NVS `"fordwin"` / `"cal_v1"` và thoát về `NORMAL` (`requireReleaseForNormal = true`). Nếu lỗi, **giữ nguyên baseline cũ**.

### 5.4. Quy trình đo thời gian hành trình (`timing_calibration.cpp`)
- Kích hoạt từ Web Dashboard (`/api/timing/measure_up`, `/api/timing/measure_down`, hủy bằng `/api/timing/abort`; không chạy được khi đang ở `calMode`).
- Nếu kính chưa ở biên xuất phát, tự chạy về biên đối diện (`BOTTOM` để đo `UP`, `TOP` để đo `DOWN`), nghỉ `500 ms` rồi chạy toàn hành trình đến công tắc giới hạn đối diện, lưu `time_up` / `time_down` vào NVS (`loadTravelTimes()` chấp nhận `1500..12000 ms`).

---

## 6. Wi-Fi, Web Dashboard và Voice/Speaker Integration

### 6.1. Cấu hình Wi-Fi & API trên ESP32 (`src/web/web_server.cpp`)
- Chế độ `WIFI_AP_STA`:
  - **SoftAP:** SSID `FORD-WINDOW-DEBUG`, IP `http://192.168.4.1` (mật khẩu cấu hình trong `src/config/config.h` — không sao chép mật khẩu ra tài liệu).
  - **STA (Hotspot iPhone):** Kết nối tới `STA_SSID` trong `config.h`, IP tĩnh `172.20.10.3` (subnet `255.255.255.240`, gateway/DNS `172.20.10.1`). *(Lưu ý: comment cũ trong `FordTerritoryWindow.ino` và `web_server.h` vẫn ghi `172.20.10.50`, nhưng code chạy thực tế trong `config.h`, `web_server.cpp` và `server_voice.py` dùng `172.20.10.3`.)*
- `handleWebClient()` chạy ở **mỗi vòng `loop()`** (kể cả khi motor đang chạy). Frontend tự điều chỉnh chu kỳ gọi `/api/status`: `250 ms` khi đang chạy/CAL/đo thời gian, `1000 ms` khi nghỉ.
- **Endpoints hiện có:**
  - `GET /`, `GET /api/status` (kèm 20 dòng log mới nhất), `GET /api/logs` (tối đa 90 dòng).
  - `POST /api/voice/record`: Kích hoạt Core 0 thu âm 3 giây.
  - `/api/cal/start`, `/api/cal/abort`: Bật/hủy CAL từ trình duyệt.
  - `POST /api/timing/measure_up`, `POST /api/timing/measure_down`, `POST /api/timing/abort`.
  - `POST /api/speaker/test?type=up|down|pinch`: Phát thử âm thanh ra `MAX98357A`.

### 6.2. Luồng Giọng nói & Loa (`voice_control.cpp`, `speaker_control.cpp`, `voice-processing-server/`)
- **Kích hoạt thu âm:** Nút PTT vật lý `GPIO2` (gọi `speakerStop()` trước để tránh nhiễu mic và sụt nguồn), nút trên Web Dashboard, hoặc ký tự `R`/`r` qua Serial.
- **Xử lý trên Core 0 (`VoiceTaskCore0`):** Cấp phát `96,000 bytes` (`ps_malloc` trên PSRAM, fallback `malloc`), thu 3s `16 kHz`, dịch bit `>> 16 * 2`, lọc DC-blocker (`dcAlpha = 0.985`), bỏ 200 mẫu đầu, kiểm tra `peak >= 180`, gửi `POST http://172.20.10.2:5000/recognize` rồi `free()` ngay.
- **Xử lý trên Python Flask Server (`voice-processing-server/`):**
  - Kiểm tra `len >= 8000 bytes`, lưu `last_voice.wav`, bỏ qua nếu `peak < 45`, tự động tăng gain kỹ thuật số khi `300 < peak < 12000` (tối đa `3.5x`), đệm `400 ms` khoảng lặng cuối, gọi Google STT (`vi-VN`, timeout `10s`).
  - `nlp/matcher.py` + `nlp/normalizer.py` + `nlp/profiles.py` trả về 1 trong 8 lệnh (`AUTO_UP`, `AUTO_DOWN`, `UP_HALF`, `UP_THIRD`, `UP_TWO_THIRDS`, `DOWN_HALF`, `DOWN_THIRD`, `DOWN_TWO_THIRDS`) hoặc `UNKNOWN`.
  - **Lưu ý về lệnh `STOP`:** `VOICE_REQ_STOP` có trong enum `types.h`, nhưng `matcher.py` hiện đưa các từ khóa dừng (`"dừng"`, `"ngừng"`, `"ngưng"`, `"stop"`, `"thôi"`, `"đứng lại"`) vào `IGNORE_KEYWORDS` (trả về `UNKNOWN`) và `checkVoicePendingReq()` không xử lý `VOICE_REQ_STOP`.
- **Phản hồi loa (`speaker_control.cpp`):** Dùng mảng `AUDIO_UP_DATA`, `AUDIO_DOWN_DATA`, `AUDIO_PINCH_DATA`, `AUDIO_BEEP_DATA` được sinh bởi [generate_audio.py](voice-processing-server/generate_audio.py). Với `SPEAKER_FEEDBACK_VOICE_ONLY = true`, loa chỉ phát thông báo hoàn tất/chống kẹt cho các chuyển động có cờ `isVoiceDriven = true`.

---

## 7. Những điểm cần lưu ý / ưu tiên kiểm tra tiếp theo

1. **Kiểm chứng ngưỡng anti-pinch (`+20 mV`) & đảo chiều (`true`):** Đây là hai thay đổi rủi ro cao nhất so với giai đoạn đầu (`+90 mV`, `reverse = false`). Cần đo log `[ACS]` thực tế trên cơ cấu kính xe để đánh giá biên độ nhiễu PWM/gợn dòng và thử nghiệm lực kẹp bằng đồ gá an toàn (tuyệt đối không dùng tay/cơ thể).
2. **Kiểm tra phân biệt `voiceDriven` trên hành trình nút bấm & web:** Xác nhận lại thao tác bằng tay (`SW_AUTO_UP` / `SW_UP`) không bị bật nhầm âm thanh khi `SPEAKER_FEEDBACK_VOICE_ONLY = true`, và mọi đường đi của `motorRun()` / `motorRunTimed()` giữ nguyên ưu tiên công tắc hành trình & công tắc vật lý hủy đảo chiều.
3. **Biên dịch & kiểm thử thật:** Xác nhận build sạch bằng Arduino IDE / `arduino-cli` cho board ESP32-S3 N16R8 (PSRAM enabled, `ESP_I2S.h` thuộc Arduino-ESP32 Core 3.x), và kiểm tra độ ổn định nguồn 5V/3.3V khi BTS7960, ACS712, INMP441 và MAX98357A hoạt động cùng hệ thống.
4. **Hoàn thiện thông số phần cứng còn thiếu:** Ghi bổ sung sơ đồ nguồn 12V→5V, giá trị điện trở chia áp ở `GPIO1` và `GPIO10`, model ACS712 (5A/20A/30A) và vị trí mắc nối tiếp để phục vụ sơ đồ nguyên lý tổng thể cho đồ án.
5. **Bảo mật repo:** Trước khi đẩy code công khai hoặc nộp đồ án, nên tách `STA_SSID` / `STA_PASSWORD` / `AP_PASSWORD` khỏi `config.h` (hoặc thay bằng cấu hình mẫu) và cân nhắc bỏ theo dõi `last_voice.wav` khỏi Git.
