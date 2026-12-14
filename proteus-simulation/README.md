# Bộ Sơ Đồ Mô Phỏng Proteus 8 ISIS — Điều Khiển Kính Điện Thông Minh Ford Territory

Thư mục này chứa bộ **5 sheet sơ đồ mô phỏng hệ thống trên Proteus 8 ISIS** được đồng bộ 100% với mã nguồn firmware tại [esp32-firmware/FordTerritoryWindow](../esp32-firmware/FordTerritoryWindow/FordTerritoryWindow.ino), voice server tại [voice-processing-server](../voice-processing-server/server_voice.py) và tài liệu phần cứng [HARDWARE_WIRING_REFERENCE.md](../HARDWARE_WIRING_REFERENCE.md).

---

## 1. Danh sách 5 Sheet sơ đồ mô phỏng

| Sheet | File SVG / PNG | Nội dung chính & Trạng thái mô phỏng |
|---|---|---|
| **Sheet 1** | [`01-master-simulation-schematic.svg`](./01-master-simulation-schematic.svg) / [`.png`](./01-master-simulation-schematic.png) *(đồng bộ tại [`docs/ford-territory-proteus-schematic.svg`](../docs/ford-territory-proteus-schematic.svg))* | **Sơ đồ tổng thể mô phỏng Proteus 8 ISIS (REV 2.1):** Nguồn ắc quy 12V → Cầu chì tổng `F1` → Khóa điện `SW1` → nhánh logic `LM2596` (`~5V`) & nhánh động lực `ACS712` (`R1=10Ω / R2=20Ω` → `GPIO10`) → `BTS7960` → Motor 12V; `ESP32-S3 N16R8`, công tắc 4 nấc `GPIO1`, `LIMIT_TOP/BOTTOM` (`GPIO8, 9`), `PTT` (`GPIO2`), `INMP441` (`GPIO14..16`, `3.3V`), `MAX98357A` (`GPIO17, 18, 21`) + Loa `4Ω 3W`, `WIFI_AP_STA` + Flask `:5000`, kèm đầy đủ thiết bị đo ảo Proteus (`OSC1`, `VTERM1`, `VM1..VM5`, `AM1`, `LOGICPROBE`). |
| **Sheet 2** | [`02-state-idle-manual-auto.svg`](./02-state-idle-manual-auto.svg) / [`.png`](./02-state-idle-manual-auto.png) | **Trạng thái 1, 2 & 3:** Khởi động & Chờ (`BOOT / NORMAL IDLE`), Nâng/Hạ thủ công (`MODE_MANUAL` — `SW_UP` `2250–2800mV`, `SW_DOWN` `550–1150mV`), Tự động 1 chạm (`MODE_AUTO` — `SW_AUTO_UP` `1400–2050mV` khóa nếu `!baselineValid`, `SW_AUTO_DOWN` `≤280mV`), PWM `180/255` (`~70.6%`), bảng chân trị công tắc 4 nấc. |
| **Sheet 3** | [`03-state-antipinch-limits-faults.svg`](./03-state-antipinch-limits-faults.svg) / [`.png`](./03-state-antipinch-limits-faults.png) | **Trạng thái 4 & 5:** Chống kẹt thích ứng (`ANTI-PINCH`: bỏ qua `350ms` khởi động, phát hiện `ACS >= BASE + 20mV` trong `150ms`), đảo chiều hạ kính `1000ms` (`MODE_ANTI_PINCH_REVERSE` với `150ms` deadtime, phát loa sau khi motor dừng hẳn), giản đồ sóng Oscilloscope 4 kênh, cùng các trạng thái bảo vệ `LIMIT_TOP`, `LIMIT_BOTTOM`, `limitsConflict()`, `MAX_RUN_MS = 8000ms`, `SW_UNKNOWN`. |
| **Sheet 4** | [`04-state-calibration-timing.svg`](./04-state-calibration-timing.svg) / [`.png`](./04-state-calibration-timing.png) | **Trạng thái 6 & 7:** Quy trình hiệu chuẩn dòng nền `CAL MODE` (`AUTO DOWN 2s → RELEASE ≤3s → AUTO UP 2s` hoặc Web `/api/cal/start`; 4 pha `CAL_GO_DOWN → CAL_WAIT_UP → CAL_COLLECT_UP → computeAndSaveCal()` lọc `p10..p90` lưu NVS `"fordwin"/"cal_v1"`) và quy trình đo thời gian hành trình `TIMING` (`time_up` / `time_down`, mặc định `5200ms / 4800ms`) phục vụ các bước `1/2`, `1/3`, `2/3` (`MODE_TIMED_STEP`). |
| **Sheet 5** | [`05-state-voice-wifi-speaker.svg`](./05-state-voice-wifi-speaker.svg) / [`.png`](./05-state-voice-wifi-speaker.png) | **Trạng thái 8:** Điều khiển giọng nói Dual-Core (`PTT GPIO2` ngắt loa trước khi thu → `Core 0` cấp `96KB PSRAM` thu `3s @ 16kHz` qua `INMP441 3.3V` + DC-Blocker `0.985` + VAD `≥180` → `WIFI_AP_STA` `172.20.10.3 → .2:5000` Flask AGC + Google STT `vi-VN` + NLP `0.72` cho 8 lệnh → `Core 1` thực thi & phát loa `MAX98357A` `75%` Voice-Only sau khi dừng motor) + Web Dashboard REST API (`:80`). |

---

## 2. Ghi chú kỹ thuật về mô phỏng thực tế trên Proteus 8 Professional

1. **Những khối có thể mô phỏng mạch điện / VSM trực tiếp trong Proteus 8:**
   - Nguồn ắc quy 12V, cầu chì bảo vệ `F1`, công tắc khóa `SW1`, cụm chia áp công tắc 4 nấc (`GPIO1`), công tắc hành trình `NC` (`GPIO8, 9`), nút nhấn `PTT` (`GPIO2`).
   - Cảm biến dòng `ACS712ELCTR-30A-T` (model `ACS712-XXX.MDF`), cầu chia áp `R1 = 10Ω / R2 = 20Ω` (`2/3`), động cơ DC 12V (`MOTOR`), các thiết bị đo ảo (`DC VOLTMETER`, `DC AMMETER`, `OSCILLOSCOPE`, `VIRTUAL TERMINAL`, `LOGICPROBE`).
2. **Những khối mô tả ở mức sơ đồ nguyên lý / mô phỏng hành vi (Behavioral Schematic):**
   - Proteus 8 không tích hợp nhân mô phỏng CPU **ESP32-S3 (Xtensa LX7)**, **Wi-Fi AP+STA**, giao thức **I²S (`INMP441`, `MAX98357A`)**, **LM2596** hay cầu H **BTS7960 43A** (thư viện `ESP32ModuleTEP` ngoài chỉ bọc mô hình `ATMEGA328P / AVR2.DLL`).
   - Vì vậy, bộ 5 sheet trong thư mục này đóng vai trò **bộ sơ đồ mô phỏng hoàn chỉnh trên Proteus 8 ISIS** thể hiện chính xác mức điện áp, trạng thái logic chân, dạng sóng PWM/ACS712/I²S và log UART cho toàn bộ các chế độ làm việc của đồ án.
3. **Tạo lại toàn bộ SVG và PNG:**
   ```powershell
   .\voice-processing-server\.venv\Scripts\python.exe .\proteus-simulation\generate_proteus_sheets.py
   ```
