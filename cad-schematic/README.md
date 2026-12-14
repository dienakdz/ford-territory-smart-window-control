# Bản vẽ AutoCAD chuẩn IEC 60617 / TCVN — Kính điện thông minh Ford Territory

Thư mục này chứa bộ bản vẽ kỹ thuật thiết kế theo **chuẩn AutoCAD Electrical (ký hiệu IEC 60617, khung tên & lề bản vẽ TCVN / ISO 5457 khổ A3 `420 × 297 mm`, tỷ lệ NTS, xuất in đơn sắc `monochrome.ctb` phân cấp độ dày nét)**.

## Danh sách file trong thư mục

- **`ford-territory-schematic.dwg`**: File bản vẽ AutoCAD gốc (định dạng `AutoCAD 2018 DWG`, đã mở, zoom extents và lưu qua **AutoCAD 2022**), giữ nguyên phân lớp màu kỹ thuật trên nền AutoCAD Model Space.
- **`ford-territory-schematic.dxf`**: File trao đổi chuẩn `DXF R2010 (AC1024)` với font Unicode tiếng Việt (`Arial`).
- **`ford-territory-schematic.pdf`**: Bản xuất in kỹ thuật đơn sắc (`monochrome.ctb`, `DWG To PDF.pc3`, `ISO full bleed A3 420x297mm`) trực tiếp từ AutoCAD 2022.
- **`ford-territory-schematic-preview.png`**: Ảnh xem trước độ phân giải cao (`3640 × 2573`) xuất từ PDF của AutoCAD.
- **`generate_dxf.py`**: Script Python (`ezdxf`) sinh lại bản vẽ `.dxf` theo chuẩn Layer, `BLOCK` IEC 60617 (`-F1`, `-G1`, `-S1`, `-R1`/`-R2`, `-S3..S5`, `-X1`/`-X2`, `-M1`, `-H1`) và tọa độ A3.

## Bổ sung kỹ thuật (REV 2.0)

- **Bảo vệ nguồn tổng (`-F1`)**: Cầu chì bảo vệ đặt nối tiếp ngay phía trước công tắc chìa khóa `-S1` trên đường `+12V_BAT` (chưa ấn định trị số Ampe cụ thể).
- **Cầu chia áp đo dòng (`-R1`, `-R2`)**: Thông số ghi nhận `R1 = 10Ω`, `R2 = 20Ω` trên đường `ACS712 VIOUT → GPIO10` (tỉ lệ `2/3`, cần kiểm tra dòng tải ngõ ra `ACS712`).

## Tổ chức Layer chuẩn AutoCAD trong bản vẽ

| Layer | Màu CAD (Model Space) | Linetype | Lineweight (In `monochrome.ctb`) | Chức năng |
|---|---|---|---|---|
| `BORDER` | `7` (Trắng/Đen) | `CONTINUOUS` | `0.70 mm` | Khung bản vẽ TCVN (lề trái `20 mm`, lề `5 mm`), khung tên & bảng thiết bị |
| `GRID_TICK` | `8` (Xám) | `CONTINUOUS` | `0.15 mm` | Lưới tọa độ `1..8 / A..F`, đường chia ô nội bộ |
| `ENCLOSURE` | `4` (Cyan) | `DASHDOT_CAD` | `0.25 mm` | Đường bao nét chấm gạch khối mạch điều khiển trung tâm |
| `WIRES_PWR` | `1` (Đỏ) | `CONTINUOUS` | `0.50 mm` | Dây động lực `+12V_BAT`, `+12V_SW`, `+12V_MOT`, `M+/M-` motor |
| `WIRES_REG` | `2` (Vàng) | `CONTINUOUS` | `0.30 mm` | Đường nguồn ổn áp `+5V_DC` (`LM2596`) và `+3V3_DC` (`ESP32`) |
| `WIRES_GND` | `7` (Trắng/Đen) | `CONTINUOUS` | `0.40 mm` | Đường mass chung `0V / GND` & ký hiệu tiếp địa/0V IEC |
| `WIRES_CTRL` | `3` (Xanh lá) | `CONTINUOUS` | `0.20 mm` | Dây tín hiệu điều khiển, ADC, PWM, I²S và ngõ loa |
| `WIRES_NET` | `5` (Xanh dương) | `DASHED_CAD` | `0.18 mm` | Đường bao giao tiếp không dây `WIFI_AP_STA` & liên kết cơ khí công tắc |
| `SYMS` | `7` (Trắng/Đen) | `CONTINUOUS` | `0.35 mm` | Ký hiệu `BLOCK` linh kiện chuẩn IEC 60617 & cầu đấu `-X1`, `-X2` |
| `TAGS` | `4` (Cyan) | `CONTINUOUS` | `0.25 mm` | Mã hiệu thiết bị (`-F1`, `-G1`, `-S1..S5`, `-T1`, `-B1..B2`, `-A1..A3`, `-M1`, `-H1`) & chân |
| `WIRE_NO` | `6` (Magenta) | `CONTINUOUS` | `0.18 mm` | Số dây đánh mã chuẩn (`W00`..`W24`) |
| `DESC` | `7` (Trắng/Đen) | `CONTINUOUS` | `0.18 mm` | Bảng kê thiết bị IEC, ghi chú kỹ thuật & thông tin khung tên |
