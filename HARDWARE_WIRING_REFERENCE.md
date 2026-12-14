# TÀI LIỆU TỔNG QUAN PHẦN CỨNG, SƠ ĐỒ NỐI DÂY & LUỒNG ĐIỆN

> **Mục đích:** Tài liệu tham chiếu nhanh về kiến trúc phần cứng, luồng cấp nguồn 12V/5V/3.3V, sơ đồ kết nối từng chip/module và bảng chân GPIO của đồ án **Điều khiển kính điện thông minh Ford Territory**.  
> **Đồng bộ theo:** Mô tả đấu nối thực tế của chủ dự án (`28/11/2026`) + source code firmware tại [config.h](esp32-firmware/FordTerritoryWindow/src/config/config.h).

---

## 1. Kiến trúc tổng thể & Luồng phân phối nguồn (Power Flow)

Hệ thống dùng nguồn chính **12V DC từ bình ắc quy** (2 dây: `+12V` và `GND`). Dây dương đi qua **công tắc chìa khóa (Key Switch)** trước khi rẽ thành 2 nhánh độc lập — **nhánh Logic/Điều khiển** và **nhánh Động lực Motor** — và dùng chung mass (`Common GND`) toàn mạch:

```text
[ Bình Ắc Quy 12V DC ]
   │
   ├── (-) GND ──────────────────────────────────────────────────────────► MASS CHUNG TOÀN HỆ THỐNG (Common GND)
   │                                                                        (LM2596, ESP32-S3, BTS7960, ACS712,
   │                                                                         INMP441, MAX98357A, Limits, PTT)
   └── (+) +12V ──► [ Cầu chì (-F1) ] ──► [ Công tắc chìa khóa (-S1) ]
                       │
                       ├──► [NHÁNH 1: NGUỒN LOGIC / VI XỬ LÝ]
                       │       └──► [ Module Buck LM2596 ] (12V ──► ~5V DC)
                       │               ├──► ESP32-S3 N16R8 (chân 5V/VIN) ──► [3V3 nội] ──► Micro INMP441 (3.3V)
                       │               ├──► Cảm biến dòng ACS712 (VCC 5V)
                       │               ├──► Driver BTS7960 (VCC mạch logic 5V)
                       │               └──► Amp MAX98357A (VIN 5V) ──► kéo Loa 4Ω 3W
                       │
                       └──► [NHÁNH 2: NGUỒN ĐỘNG LỰC MOTOR 12V]
                               └──► [ ACS712 (cặp chân dòng IP+ / IP-) ] (đo tổng dòng cấp vào cầu H)
                                       └──► [ Driver BTS7960 (chân nguồn B+ / B-) ]
                                               └──► Ngõ ra M+ / M- ──► [ Motor nâng/hạ kính Ford Territory ]
```

### Ý nghĩa thiết kế của mạch nguồn này
1. **Bảo vệ cầu chì & cách ly công tắc chìa khóa:** Cầu chì bảo vệ đặt nối tiếp ngay phía trước công tắc chìa khóa để bảo vệ quá dòng/ngắn mạch cho toàn bộ đường `+12V`. Khi tắt khóa điện, cả mạch động lực (`BTS7960`) lẫn mạch điều khiển (`LM2596` → `ESP32-S3`) đều được ngắt nguồn an toàn, tránh tiêu hao bình ắc quy.
2. **Tách riêng nhánh động lực 12V và nhánh điều khiển qua LM2596:** Motor kính kéo dòng lớn và sụt áp tức thời khi khởi động/kẹt kính; việc cấp nguồn logic qua buck `LM2596` giúp ổn định điện áp cho ESP32-S3, cảm biến và mạch âm thanh.
3. **Vị trí mắc nối tiếp ACS712 trước BTS7960 (`+12V sau khóa -> ACS712 -> BTS7960`):**
   - `ACS712` nằm trên **đường cấp nguồn DC phía trước cầu H `BTS7960`** (không mắc trực tiếp lên 2 dây đảo chiều của motor).
   - Nhờ vậy, dòng điện qua `IP+/IP-` luôn chạy một chiều từ nguồn vào `BTS7960` bất kể motor quay `UP` hay `DOWN`.
   - Theo cấu hình đấu thực tế đã đảo chiều `IP+/IP-`, khi motor nâng kính chịu tải nặng hơn, điện áp ngõ `OUT` của `ACS712` **tăng lên** (đưa qua cầu chia áp `R1 = 10Ω / R2 = 20Ω` về `GPIO10`).

> ⚠️ **Lưu ý bảo vệ nguồn 3.3V & khi nạp code USB:**
> - **INMP441** là micro chạy **3.3V** (lấy từ chân `3V3` của ESP32-S3 hoặc nguồn 3.3V, không cấp 5V trực tiếp từ LM2596).
> - Khi cắm cáp USB laptop để nạp firmware/xem Serial, cần ngắt nguồn ngoài hoặc kiểm tra sơ đồ chống ngược dòng 5V trên board ESP32-S3 trước khi cấp song song cả `LM2596` và cổng USB.

---

## 2. Danh sách Chip / Module chính & Vai trò từng khối

| STT | Linh kiện / Chip | Vai trò trong hệ thống | Nguồn cấp | Giao tiếp với ESP32-S3 |
|---|---|---|---|---|
| 1 | **ESP32-S3 N16R8** | MCU trung tâm (16 MB Flash, 8 MB PSRAM); Core 1 chạy điều khiển motor/switch/anti-pinch/CAL/web, Core 0 chạy thu âm I2S & gửi HTTP sang Laptop | 5V từ `LM2596` (hoặc USB khi nạp) | Trung tâm điều phối toàn bộ hệ thống |
| 2 | **LM2596 (Buck DC-DC)** | Hạ áp từ `+12V` sau khóa xuống nguồn logic (~5V) nuôi khối vi xử lý & các module phụ trợ | Vào: `+12V` sau khóa; Ra: ~5V | Không giao tiếp tín hiệu |
| 3 | **BTS7960 (H-Bridge 43A)** | Mạch cầu H công suất cao đóng cắt & điều xung PWM (duty `180/255` ~70%) đổi chiều motor kính | Động lực `12V` (qua ACS712); Logic `5V` (`LM2596`) | 4 chân Digital/PWM (`GPIO4, 5, 6, 7`) |
| 4 | **ACS712 (Hall Current Sensor)** | Đo cường độ dòng điện chạy vào `BTS7960` để học baseline (`CAL`) và phát hiện kẹt kính (`Anti-Pinch`) | Logic `5V` (`LM2596`); Dòng đo `12V` nối tiếp `IP+/IP-` | 1 chân Analog `OUT` qua cầu chia áp `R1=10Ω / R2=20Ω` → `GPIO10` |
| 5 | **Công tắc kính 4 nấc (zin/analog)** | Đọc 5 trạng thái (`RELEASED`, `UP`, `AUTO UP`, `DOWN`, `AUTO DOWN`) qua thang chia điện áp | Mạch chia áp tham chiếu | 1 chân Analog ADC → `GPIO1` |
| 6 | **Công tắc hành trình TOP & BOTTOM** | Phát hiện kính chạm giới hạn đỉnh/đáy (ưu tiên ngắt motor tuyệt đối) | Pull-up nội `3.3V` trên ESP32-S3 | 2 chân Digital `INPUT_PULLUP` (`GPIO8, 9`) |
| 7 | **INMP441 (I²S MEMS Mic)** | Micro số thu giọng nói tiếng Việt (`16 kHz`, 3 giây/lượt) | `3.3V` (từ ESP32-S3) | 3 chân I²S (`GPIO14, 15, 16`) |
| 8 | **Nút bấm PTT (Push-To-Talk)** | Nút nhấn vật lý kích hoạt thu âm lệnh giọng nói (ngắt loa trước khi thu) | Pull-up nội `3.3V` trên ESP32-S3 | 1 chân Digital `INPUT_PULLUP` (`GPIO2`) |
| 9 | **MAX98357A + Loa 4Ω 3W** | Khuếch đại âm thanh Class-D I²S phát câu thông báo tiếng Việt ("Đã nâng kính", "Đã hạ kính", "Kẹt kính...") | `VIN` `5V` từ `LM2596` | 3 chân I²S (`GPIO17, 18, 21`) |

---

## 3. Bảng đấu dây GPIO chi tiết trên ESP32-S3 ([config.h](esp32-firmware/FordTerritoryWindow/src/config/config.h))

| Chân ESP32-S3 | Macro trong `config.h` | Nối tới chân module | Chế độ / Đặc tả tín hiệu |
|---|---|---|---|
| **GPIO1** | `SWITCH_ADC_PIN` | Tín hiệu công tắc kính 4 nấc | `INPUT`, `ADC_11db`, 12-bit, trung bình 4 mẫu:<br>• `>= 2850 mV`: `SW_RELEASED`<br>• `2250–2800 mV`: `SW_UP`<br>• `1400–2050 mV`: `SW_AUTO_UP`<br>• `550–1150 mV`: `SW_DOWN`<br>• `<= 280 mV`: `SW_AUTO_DOWN`<br>• Khác: `SW_UNKNOWN` (dừng motor) |
| **GPIO2** | `VOICE_BUTTON_PIN` | 1 chân nút nhấn PTT (chân còn lại nối `GND`) | `INPUT_PULLUP`, nhấn = `LOW` (debounce `50 ms`) |
| **GPIO4** | `RPWM_PIN` | `BTS7960` — `RPWM` | `OUTPUT` PWM (`MOTOR_SPEED_PWM = 180` khi nâng `UP`) |
| **GPIO5** | `LPWM_PIN` | `BTS7960` — `LPWM` | `OUTPUT` PWM (`MOTOR_SPEED_PWM = 180` khi hạ `DOWN`) |
| **GPIO6** | `REN_PIN` | `BTS7960` — `R_EN` | `OUTPUT` (`HIGH` khi chạy, `LOW` khi `STOPPED`) |
| **GPIO7** | `LEN_PIN` | `BTS7960` — `L_EN` | `OUTPUT` (`HIGH` khi chạy, `LOW` khi `STOPPED`) |
| **GPIO8** | `LIMIT_TOP` | Công tắc hành trình ĐỈNH (chân còn lại nối `GND`) | `INPUT_PULLUP`, logic NC: `LOW` bình thường, `HIGH` khi chạm/hở mạch |
| **GPIO9** | `LIMIT_BOTTOM` | Công tắc hành trình ĐÁY (chân còn lại nối `GND`) | `INPUT_PULLUP`, logic NC: `LOW` bình thường, `HIGH` khi chạm/hở mạch |
| **GPIO10** | `ACS_ADC_PIN` | `ACS712 OUT` **(qua mạch chia áp)** | `INPUT`, `ADC_11db`, 12-bit, trung bình 10 mẫu |
| **GPIO14** | `PIN_I2S_BCLK` | `INMP441` — `SCK` | I²S Mic Bit Clock (`16 kHz`) |
| **GPIO15** | `PIN_I2S_WS` | `INMP441` — `WS` | I²S Mic Word Select |
| **GPIO16** | `PIN_I2S_DIN` | `INMP441` — `SD` | I²S Mic Data In (`L/R` của `INMP441` nối `GND` = kênh trái Mono) |
| **GPIO17** | `PIN_I2S_SPK_BCLK` | `MAX98357A` — `BCLK` | I²S Speaker Bit Clock (`16 kHz`) |
| **GPIO18** | `PIN_I2S_SPK_LRC` | `MAX98357A` — `LRC` | I²S Speaker Left/Right Clock (`16 kHz` Stereo) |
| **GPIO21** | `PIN_I2S_SPK_DIN` | `MAX98357A` — `DIN` | I²S Speaker Data Out (`SPEAKER_VOLUME = 0.75f`) |

---

## 4. Luồng tín hiệu điều khiển & vận hành khép kín

```text
[1] Công tắc 4 nấc (GPIO1) ──┐
[2] Hành trình TOP/BOT (8,9) ┼──► [ ESP32-S3 Core 1 ] ──► PWM/EN (GPIO4..7) ──► [ BTS7960 ] ──► [ Motor 12V ]
[3] Cảm biến ACS712 (GPIO10) ┘         ▲       │                                      ▲
                                       │       ▼                                      │
[4] PTT (GPIO2) + INMP441 (14..16) ──► [ Core 0 ] ──(Wi-Fi Hotspot 172.20.10.x)──► [ Flask + Google STT ]
                                       │
                                       └──► I²S Audio (GPIO17,18,21) ──► [ MAX98357A ] ──► [ Loa 4Ω 3W ]
```

1. **Vận hành tại chỗ (không cần Wi-Fi/Laptop):** Công tắc 4 nấc (`GPIO1`), 2 công tắc hành trình (`GPIO8, 9`), chống kẹt `ACS712` (`GPIO10` + `baseline` trong NVS) và điều khiển `BTS7960` (`GPIO4..7`) chạy hoàn toàn độc lập trên ESP32-S3 Core 1.
2. **Vận hành giọng nói:** Nhấn nút PTT (`GPIO2`) hoặc nút trên Web Dashboard → Core 0 dừng loa (nếu nhấn PTT), thu âm 3s qua `INMP441` → gửi HTTP POST sang Laptop Flask (`172.20.10.2:5000/recognize`) → Google STT + NLP trả về lệnh (`AUTO_UP`, `AUTO_DOWN`, `UP_HALF`, `UP_THIRD`, `UP_TWO_THIRDS`, `DOWN_HALF`, `DOWN_THIRD`, `DOWN_TWO_THIRDS`) → Core 1 thực thi qua `motorRun()` / `motorRunTimed()`.
3. **Phản hồi loa:** Khi hoàn tất hành trình hoặc đảo chiều chống kẹt từ lệnh giọng nói (`SPEAKER_FEEDBACK_VOICE_ONLY = true`), ESP32 phát âm thanh tiếng Việt qua `MAX98357A` → loa `4Ω 3W` **sau khi motor đã dừng** để tránh sụt áp nguồn.

---

## 5. Các thông số phần cứng phụ trợ cần bổ sung / xác nhận thêm

- **Cầu chia áp `ACS712 OUT -> GPIO10`:** Theo thông số xác nhận là `R1 = 10Ω` (nối tiếp từ `VIOUT`) và `R2 = 20Ω` (kéo `GND`), cho tỉ lệ chia áp `2/3` (`5.0V → 3.33V`). *(Lưu ý kỹ thuật: nên đo kiểm tra dòng tải ngõ ra `ACS712` hoặc xác nhận xem trở thực tế là `10 Ω / 20 Ω` hay `10 kΩ / 20 kΩ`).*
- Giá trị cụ thể cụm điện trở bên trong công tắc kính 4 nấc `-> GPIO1`.
- Mã cảm biến `ACS712` thực tế đang lắp (`5A` / `20A` / `30A`) và điện áp đầu ra đo chính xác của `LM2596` (`5.0V`).
- Trị số dòng danh định (Ampe) của **cầu chì bảo vệ (`-F1`)** đặt tại công tắc chìa khóa trên đường `+12V`.
- Cách nối chân `GAIN` và `SD` trên board `MAX98357A` (hiện mặc định thả nổi), cũng như diode/cách ly nguồn 5V giữa `LM2596` và USB khi nạp code.
