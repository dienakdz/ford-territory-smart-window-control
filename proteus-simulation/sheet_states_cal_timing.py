"""
Sheet 4 Generator: Proteus 8 Simulation States 6 & 7
(Baseline Calibration CAL MODE & Travel-Time Calibration / Timed Fractional Steps).
"""

from proteus_svg_lib import (
    PALETTE,
    draw_logic_probe,
    draw_oscilloscope,
    draw_panel_box,
    draw_title_block,
    draw_virtual_terminal,
    sheet_banner,
    svg_footer,
    svg_header,
    txt,
)


def build_states_cal_timing_sheet() -> str:
    """Return complete SVG string for Sheet 4 (Calibration & Timing)."""
    out: list[str] = [svg_header("Ford Territory Smart Window - States 6 & 7 (CAL & Timing)")]
    out.append(sheet_banner(
        60, 52, 2480,
        "TRẠNG THÁI MÔ PHỎNG PROTEUS 8: HIỆU CHUẨN BASELINE (CAL MODE) & ĐO THỜI GIAN HÀNH TRÌNH (TIMING)",
        "Đồng bộ với calibration.cpp, timing_calibration.cpp, nvs_storage.cpp, config.h — Lưu trữ bền vững vào NVS Flash namespace 'fordwin'",
        "SHEET 4: CAL & TIMING",
        "#d97706",
    ))

    # ==================== LEFT COLUMN: STATE 6 CAL BASELINE ====================
    lx, ly, lw, lh = 60, 128, 1220, 1368
    out.append(draw_panel_box(
        lx, ly, lw, lh,
        "TRẠNG THÁI 6 — HIỆU CHUẨN DÒNG NỀN CHỐNG KẸT (CAL BASELINE — calibration.cpp)",
        "NVS: 'fordwin' / 'cal_v1'", "#d97706", "#d97706",
    ))

    # Trigger options
    out.append(f'''<g>
    <rect x="{lx + 20}" y="{ly + 50}" width="575" height="106" rx="5" fill="#fffbeb" stroke="#f59e0b" stroke-width="1.8"/>
    {txt(lx + 32, ly + 72, "CÁCH 1 — TỔ HỢP CÔNG TẮC (Boot / Runtime Gesture):", size=11, fill="#92400e", weight="800")}
    {txt(lx + 32, ly + 94, "1. Giữ AUTO DOWN (≤280mV) ≥ 2000ms  (GESTURE_AUTO_DOWN_HOLDING)", size=10.2, fill="#0f172a", weight="600")}
    {txt(lx + 32, ly + 114, "2. Thả về RELEASED (≥2850mV) trong ≤ 3000ms (WAIT_RELEASE_1)", size=10.2, fill="#0f172a", weight="600")}
    {txt(lx + 32, ly + 134, "3. Giữ AUTO UP (1400–2050mV) ≥ 2000ms → KÍCH HOẠT CAL!", size=10.2, fill="#b45309", weight="800")}

    <rect x="{lx + 610}" y="{ly + 50}" width="590" height="106" rx="5" fill="#fef3c7" stroke="#d97706" stroke-width="1.8"/>
    {txt(lx + 622, ly + 72, "CÁCH 2 — WEB DASHBOARD (Không cần USB / Tổ hợp):", size=11, fill="#92400e", weight="800")}
    {txt(lx + 622, ly + 94, "• Bấm nút [⚙️ BẮT ĐẦU HIỆU CHUẨN] → POST /api/cal/start", size=10.2, fill="#0f172a", weight="600")}
    {txt(lx + 622, ly + 114, "• Bấm nút [❌ HỦY CAL] → POST /api/cal/abort (Giữ baseline cũ!)", size=10.2, fill="#0f172a", weight="600")}
    {txt(lx + 622, ly + 134, "• Khóa an toàn: Chỉ khi CAL thành công mới mở khóa AUTO UP & Voice UP", size=10.2, fill="#15803d", weight="700")}
  </g>''')

    # 4 CAL State Phase Boxes
    cal_phases = [
        ("1. CAL_GO_DOWN", "#dbeafe", "#1d4ed8", [
            "• Thả công tắc về RELEASED",
            "• motorRun(false, MODE_CAL_DOWN)",
            "• LPWM=180 tự hạ tới LIMIT_BOTTOM",
            "• Dừng nếu chạm BOTTOM, bấm UP,",
            "  hoặc hết timeout 8000 ms",
        ]),
        ("2. CAL_WAIT_UP", "#fef3c7", "#d97706", [
            "• Kính đang ở đáy BOTTOM",
            "• Chờ người dùng giữ UP / AUTO_UP",
            "• Nếu bấm DOWN → abortCal()",
            "• Đọc dòng nghỉ: calIdleMv",
            "  (ví dụ ~1670 mV lúc motor dừng)",
        ]),
        ("3. CAL_COLLECT_UP", "#dcfce7", "#15803d", [
            "• motorRun(true, MODE_CAL_UP)",
            "• Bỏ qua 550ms khởi động đầu",
            "• Lấy mẫu GPIO10 mỗi 40ms (20..210)",
            "• Dừng: LIMIT_TOP | Thả (≥20 mẫu)",
            "  | Stall ≥idle+550mV (150ms) | 8s",
        ]),
        ("4. computeAndSaveCal()", "#f3e8ff", "#7e22ce", [
            "• Bỏ 5 mẫu cuối (nếu n ≥ 25)",
            "• Sort & cắt 10% 2 đầu (p10..p90)",
            "• Check: base > idle+40mV",
            "• Check: p90-p10 ≤ 250mV, <3200mV",
            "• Lưu NVS 'cal_v1' + requireRelease",
        ]),
    ]
    cx = lx + 20
    for idx, (ptitle, pbg, pbd, plines) in enumerate(cal_phases):
        out.append(f'<rect x="{cx}" y="{ly + 174}" width="282" height="196" rx="5" fill="{pbg}" stroke="{pbd}" stroke-width="1.8"/>')
        out.append(f'<rect x="{cx}" y="{ly + 174}" width="282" height="28" rx="4" fill="{pbd}"/>')
        out.append(txt(cx + 10, ly + 193, ptitle, size=10.8, fill="#ffffff", weight="800"))
        py_line = ly + 224
        for pl in plines:
            out.append(txt(cx + 10, py_line, pl, size=9.8, fill="#0f172a", weight="600"))
            py_line += 26
        if idx < 3:
            out.append(f'<line x1="{cx + 282}" y1="{ly + 272}" x2="{cx + 298}" y2="{ly + 272}" stroke="{pbd}" stroke-width="2.5" marker-end="url(#arr-sig)"/>')
        cx += 298

    # OSC_CAL graph
    cal_traces = [
        {
            "label": "CH A: GPIO10 ACS712 mV (CAL_COLLECT_UP)",
            "color": "#facc15",
            "scale": "Idle 1670mV | Base 1880mV | TopStall ≥2220mV",
            "points": [
                (0.00, 0.14), (0.06, 0.14), (0.10, 0.62), (0.18, 0.39), (0.30, 0.42),
                (0.42, 0.40), (0.54, 0.43), (0.66, 0.41), (0.76, 0.43), (0.81, 0.90),
                (0.87, 0.92), (0.89, 0.14), (1.00, 0.14),
            ],
        },
        {
            "label": "CH B: Cửa sổ lấy mẫu 40ms (p10..p90 Trimmed Mean)",
            "color": "#4ade80",
            "scale": "n=20..210 mẫu | Cắt 10% biên | Bỏ 5 mẫu cuối",
            "points": [
                (0.00, 0.10), (0.18, 0.10), (0.18, 0.85), (0.76, 0.85), (0.76, 0.10), (1.00, 0.10),
            ],
        },
    ]
    out.append(draw_oscilloscope(
        lx + 20, ly + 388, 1180, 316,
        "OSC_CAL — ĐỒ THỊ HỌC BASELINE & LỌC NHIỄU p10..p90 TRONG PROTEUS",
        cal_traces,
        markers=[
            (0.06, "UP START", "#facc15"),
            (0.18, "550ms IGNORE END", "#94a3b8"),
            (0.76, "DROP 5", "#38bdf8", "end"),
            (0.81, "STALL +550mV", "#f87171", "start"),
            (0.89, "SAVE NVS", "#4ade80", "start"),
        ],
        footer_note="Điều kiện đạt: baseline > calIdleMv + 40mV | (p90 - p10) ≤ 250mV | 100 ≤ baseline & baseline+20 < 3200mV",
    ))

    # NVS CalibrationRecord Box
    out.append(f'''<g>
    <rect x="{lx + 20}" y="{ly + 720}" width="1180" height="196" rx="5" fill="{PALETTE['comp_fill']}" stroke="{PALETTE['comp_stroke']}" stroke-width="2"/>
    <rect x="{lx + 20}" y="{ly + 720}" width="1180" height="28" rx="4" fill="#800000"/>
    {txt(lx + 34, ly + 739, "CẤU TRÚC LƯU TRỮ NVS FLASH (nvs_storage.cpp — Namespace: \"fordwin\", Key: \"cal_v1\")", size=11, fill="#ffffff", weight="800")}
    {txt(lx + 34, ly + 770, "struct CalibrationRecord {", size=10.8, fill="#000080", weight="800")}
    {txt(lx + 54, ly + 792, "uint32_t magic = 0x464F5244 ('FORD');   uint32_t version = 1;           uint32_t idleMv = 1670;", size=10.5, fill="#0f172a", weight="600")}
    {txt(lx + 54, ly + 814, "uint32_t baselineMv = 1880;             uint32_t marginMvAtSave = 20;   uint32_t p10Mv / p90Mv;", size=10.5, fill="#0f172a", weight="600")}
    {txt(lx + 54, ly + 836, "uint32_t samples = 95;                  uint32_t checksum = FNV-1a(bytes[0..offsetof(checksum)]);", size=10.5, fill="#0f172a", weight="600")}
    {txt(lx + 34, ly + 858, "} // Khi thoát CAL: requireReleaseForNormal = true (bắt buộc thả công tắc về SW_RELEASED trước khi điều khiển NORMAL)", size=10.5, fill="#b45309", weight="700")}
    {txt(lx + 34, ly + 882, "Nếu CAL thất bại (ít mẫu / nhiễu >250mV / gần idle ≤40mV / bấm DOWN hủy): abortCal() → GIỮ NGUYÊN baseline cũ trong NVS!", size=10.5, fill="#dc2626", weight="700")}
    {txt(lx + 34, ly + 902, "Probes: calMode=1 | requireRelease=1 → sau thả nút trở về NORMAL ready.", size=10.2, fill="#15803d", weight="700")}
  </g>''')

    # Virtual Terminal CAL
    out.append(draw_virtual_terminal(
        lx + 20, ly + 932, 1180, 416,
        "VTERM_CAL — VIRTUAL TERMINAL (QUÁ TRÌNH HIỆU CHUẨN BASELINE)",
        [
            ("#fbbf24", "[60s] [CAL] Buoc 1/3 OK: Da giu AUTO DOWN 2s. Hay THA nut trong 3s."),
            ("#fbbf24", "[61s] [CAL] Buoc 2/3 OK: Da tha nut. Hay giu AUTO UP 2s."),
            ("#4ade80", "[63s] [CAL] KICH HOAT THANH CONG! Tha nut de kinh tu ha xuong BOTTOM."),
            ("#38bdf8", "[64s] [CAL] Auto DOWN in progress. Cho kinh ha toi BOTTOM."),
            ("#38bdf8", "[68s] [CAL] BOTTOM reached. An va giu UP de nang len TOP hoc baseline."),
            ("#e2e8f0", "[70s] [CAL] UP capture START. idle=1670mV | Chay len den TOP."),
            ("#94a3b8", "[71s] [CAL] collected 25 samples | latest 1882mV"),
            ("#94a3b8", "[73s] [CAL] collected 75 samples | latest 1878mV"),
            ("#4ade80", "[74s] [CAL] TOP reached (Cong tac hanh trinh). Compute & auto SAVE."),
            ("#4ade80", "[74s] [CAL] DATA: idle=1670 BASE=1880mV | p10=1868 p90=1894 | n=95"),
            ("#4ade80", "[74s] [CAL] SAVED: BASE=1880mV + MARGIN=20mV => THRESHOLD=1900mV"),
            ("#fbbf24", "[74s] [CAL] EXIT -> NORMAL | SAVED | Tha nut truoc khi dung NORMAL."),
        ],
    ))

    # ==================== RIGHT COLUMN: STATE 7 TIMING & TIMED STEPS ====================
    rx, ry, rw, rh = 1320, 128, 1220, 1368
    out.append(draw_panel_box(
        rx, ry, rw, rh,
        "TRẠNG THÁI 7 — ĐO THỜI GIAN HÀNH TRÌNH (TIMING) & BƯỚC TỶ LỆ (1/2, 1/3, 2/3)",
        "NVS: time_up / time_down", "#0891b2", "#0891b2",
    ))

    # Timing trigger & constraints
    out.append(f'''<g>
    <rect x="{rx + 20}" y="{ry + 50}" width="1180" height="84" rx="5" fill="#ecfeff" stroke="#06b6d4" stroke-width="1.8"/>
    {txt(rx + 34, ry + 73, "KÍCH HOẠT TỪ WEB DASHBOARD (timing_calibration.cpp — Bị khóa nếu đang trong calMode):", size=11, fill="#155e75", weight="800")}
    {txt(rx + 34, ry + 95, "• POST /api/timing/measure_up (startMeasureUp)   |   POST /api/timing/measure_down (startMeasureDown)   |   POST /api/timing/abort", size=10.5, fill="#0f172a", weight="700")}
    {txt(rx + 34, ry + 117, "• Khoảng hợp lệ lưu/đọc NVS: save Accepts 1000..15000ms | loadTravelTimes() chấp nhận 1500..12000ms (Mặc định: UP=5200ms, DOWN=4800ms)", size=10.3, fill="#0e7490", weight="600")}
  </g>''')

    # Measure UP & DOWN state machine strips
    out.append(f'''<g>
    <rect x="{rx + 20}" y="{ry + 148}" width="580" height="175" rx="5" fill="#f0fdf4" stroke="#16a34a" stroke-width="1.8"/>
    <rect x="{rx + 20}" y="{ry + 148}" width="580" height="26" rx="4" fill="#16a34a"/>
    {txt(rx + 32, ry + 166, "QUY TRÌNH ĐO CHIỀU NÂNG (measure_up)", size=11, fill="#ffffff", weight="800")}
    {txt(rx + 32, ry + 194, "1. MEASURE_UP_PREP_DOWN: Nếu chưa ở BOTTOM → tự hạ đáy", size=10.2, fill="#0f172a", weight="600")}
    {txt(rx + 32, ry + 218, "2. MEASURE_UP_WAIT_REVERSE: Chạm BOTTOM → nghỉ 500 ms ổn định", size=10.2, fill="#0f172a", weight="600")}
    {txt(rx + 32, ry + 242, "3. MEASURE_UP_RUNNING: RPWM=180 chạy từ BOTTOM → TOP", size=10.2, fill="#0f172a", weight="600")}
    {txt(rx + 32, ry + 266, "4. Chạm LIMIT_TOP → tính elapsed = millis() - measureStartTimeMs", size=10.2, fill="#15803d", weight="700")}
    {txt(rx + 32, ry + 290, "5. saveTravelTimeUp(elapsed) → NVS 'time_up' (vd 5200 ms)", size=10.2, fill="#15803d", weight="700")}
    {txt(rx + 32, ry + 312, "* Timeout MAX_RUN_MS = 8000 ms → abortMeasure()", size=9.8, fill="#dc2626", weight="600")}

    <rect x="{rx + 620}" y="{ry + 148}" width="580" height="175" rx="5" fill="#eff6ff" stroke="#2563eb" stroke-width="1.8"/>
    <rect x="{rx + 620}" y="{ry + 148}" width="580" height="26" rx="4" fill="#2563eb"/>
    {txt(rx + 632, ry + 166, "QUY TRÌNH ĐO CHIỀU HẠ (measure_down)", size=11, fill="#ffffff", weight="800")}
    {txt(rx + 632, ry + 194, "1. MEASURE_DOWN_PREP_UP: Nếu chưa ở TOP → tự nâng đỉnh", size=10.2, fill="#0f172a", weight="600")}
    {txt(rx + 632, ry + 218, "2. MEASURE_DOWN_WAIT_REVERSE: Chạm TOP → nghỉ 500 ms ổn định", size=10.2, fill="#0f172a", weight="600")}
    {txt(rx + 632, ry + 242, "3. MEASURE_DOWN_RUNNING: LPWM=180 chạy từ TOP → BOTTOM", size=10.2, fill="#0f172a", weight="600")}
    {txt(rx + 632, ry + 266, "4. Chạm LIMIT_BOTTOM → tính elapsed = millis() - measureStartTimeMs", size=10.2, fill="#1d4ed8", weight="700")}
    {txt(rx + 632, ry + 290, "5. saveTravelTimeDown(elapsed) → NVS 'time_down' (vd 4800 ms)", size=10.2, fill="#1d4ed8", weight="700")}
    {txt(rx + 632, ry + 312, "* Không cần cảm biến Encoder rời trên trục motor", size=9.8, fill="#475569", weight="600")}
  </g>''')

    # Fractional Steps Table (MODE_TIMED_STEP)
    out.append(f'''<g>
    <rect x="{rx + 20}" y="{ry + 340}" width="1180" height="270" rx="5" fill="#ffffff" stroke="#0891b2" stroke-width="1.8"/>
    <rect x="{rx + 20}" y="{ry + 340}" width="1180" height="28" rx="4" fill="#0891b2"/>
    {txt(rx + 34, ry + 359, "MÔ PHỎNG THỰC THI BƯỚC THỜI GIAN TỶ LỆ (MODE_TIMED_STEP — motorRunTimed())", size=11.2, fill="#ffffff", weight="800")}
    <g font-size="10.8" fill="#0f172a">
      <text x="{rx + 36}" y="{ry + 390}" font-weight="800" fill="#0e7490">Lệnh Giọng Nói / Yêu Cầu</text>
      <text x="{rx + 290}" y="{ry + 390}" font-weight="800" fill="#0e7490">Chiều &amp; Chân PWM</text>
      <text x="{rx + 540}" y="{ry + 390}" font-weight="800" fill="#0e7490">Công Thức Thời Gian</text>
      <text x="{rx + 790}" y="{ry + 390}" font-weight="800" fill="#0e7490">Mặc Định (NVS)</text>
      <text x="{rx + 960}" y="{ry + 390}" font-weight="800" fill="#0e7490">Bảo Vệ Kèm Theo</text>
      <line x1="{rx + 30}" y1="{ry + 398}" x2="{rx + 1185}" y2="{ry + 398}" stroke="#bae6fd"/>

      <text x="{rx + 36}" y="{ry + 422}" font-weight="700">UP_THIRD (Nâng 1/3)</text>
      <text x="{rx + 290}" y="{ry + 422}">UP (RPWM=180, EN=1)</text>
      <text x="{rx + 540}" y="{ry + 422}">timeUp / 3</text>
      <text x="{rx + 790}" y="{ry + 422}" font-weight="700" fill="#15803d">1733 ms (~1.73s)</text>
      <text x="{rx + 960}" y="{ry + 422}" fill="#b45309">Limit TOP + Anti-Pinch</text>

      <text x="{rx + 36}" y="{ry + 448}" font-weight="700">UP_HALF (Nâng 1/2)</text>
      <text x="{rx + 290}" y="{ry + 448}">UP (RPWM=180, EN=1)</text>
      <text x="{rx + 540}" y="{ry + 448}">timeUp / 2</text>
      <text x="{rx + 790}" y="{ry + 448}" font-weight="700" fill="#15803d">2600 ms (~2.60s)</text>
      <text x="{rx + 960}" y="{ry + 448}" fill="#b45309">Limit TOP + Anti-Pinch</text>

      <text x="{rx + 36}" y="{ry + 474}" font-weight="700">UP_TWO_THIRDS (Nâng 2/3)</text>
      <text x="{rx + 290}" y="{ry + 474}">UP (RPWM=180, EN=1)</text>
      <text x="{rx + 540}" y="{ry + 474}">(timeUp × 2) / 3</text>
      <text x="{rx + 790}" y="{ry + 474}" font-weight="700" fill="#15803d">3466 ms (~3.47s)</text>
      <text x="{rx + 960}" y="{ry + 474}" fill="#b45309">Limit TOP + Anti-Pinch</text>

      <line x1="{rx + 30}" y1="{ry + 486}" x2="{rx + 1185}" y2="{ry + 486}" stroke="#e2e8f0"/>

      <text x="{rx + 36}" y="{ry + 508}" font-weight="700">DOWN_THIRD (Hạ 1/3 / Hé)</text>
      <text x="{rx + 290}" y="{ry + 508}">DOWN (LPWM=180, EN=1)</text>
      <text x="{rx + 540}" y="{ry + 508}">timeDown / 3</text>
      <text x="{rx + 790}" y="{ry + 508}" font-weight="700" fill="#1d4ed8">1600 ms (~1.60s)</text>
      <text x="{rx + 960}" y="{ry + 508}" fill="#1d4ed8">Limit BOTTOM</text>

      <text x="{rx + 36}" y="{ry + 534}" font-weight="700">DOWN_HALF (Hạ 1/2)</text>
      <text x="{rx + 290}" y="{ry + 534}">DOWN (LPWM=180, EN=1)</text>
      <text x="{rx + 540}" y="{ry + 534}">timeDown / 2</text>
      <text x="{rx + 790}" y="{ry + 534}" font-weight="700" fill="#1d4ed8">2400 ms (~2.40s)</text>
      <text x="{rx + 960}" y="{ry + 534}" fill="#1d4ed8">Limit BOTTOM</text>

      <text x="{rx + 36}" y="{ry + 560}" font-weight="700">DOWN_TWO_THIRDS (Hạ 2/3)</text>
      <text x="{rx + 290}" y="{ry + 560}">DOWN (LPWM=180, EN=1)</text>
      <text x="{rx + 540}" y="{ry + 560}">(timeDown × 2) / 3</text>
      <text x="{rx + 790}" y="{ry + 560}" font-weight="700" fill="#1d4ed8">3200 ms (~3.20s)</text>
      <text x="{rx + 960}" y="{ry + 560}" fill="#1d4ed8">Limit BOTTOM</text>
    </g>
    {txt(rx + 36, ry + 594, "⚠ Mọi lệnh UP_HALF / UP_THIRD / UP_TWO_THIRDS đều yêu cầu baselineValid == true; tự ngắt khi hết motorTimedTargetMs hoặc chạm TOP.", size=10.3, fill="#b45309", weight="700")}
  </g>''')

    # OSC_TIMING waveform
    timing_traces = [
        {
            "label": "CH A: MEASURE_UP (PREP_DOWN → 500ms WAIT → RUN UP 5200ms)",
            "color": "#22d3ee",
            "scale": "time_up = 5200 ms",
            "points": [
                (0.00, 0.12), (0.06, 0.12), (0.06, 0.65), (0.28, 0.65), (0.28, 0.12),
                (0.36, 0.12), (0.36, 0.88), (0.86, 0.88), (0.86, 0.12), (1.00, 0.12),
            ],
        },
        {
            "label": "CH B: TIMED_STEP (Ví dụ UP_HALF = 2600ms → Auto Stop + Speaker)",
            "color": "#4ade80",
            "scale": "motorTimedTargetMs",
            "points": [
                (0.00, 0.12), (0.12, 0.12), (0.12, 0.85), (0.48, 0.85), (0.48, 0.12),
                (0.52, 0.12), (0.53, 0.55), (0.55, 0.25), (0.57, 0.55), (0.59, 0.12), (1.00, 0.12),
            ],
        },
    ]
    out.append(draw_oscilloscope(
        rx + 20, ry + 626, 1180, 290,
        "OSC_TIMING — GIẢN ĐỒ ĐO HÀNH TRÌNH TOÀN PHẦN & THỰC THI BƯỚC THỜI GIAN",
        timing_traces,
        markers=[
            (0.06, "PREP_DN", "#38bdf8"),
            (0.28, "BOT+500ms", "#94a3b8"),
            (0.36, "TIMER START", "#facc15"),
            (0.86, "LIMIT_TOP SAVE", "#4ade80"),
        ],
        footer_note="Cập nhật Web Dashboard ở chế độ Adaptive Polling 250ms khi đang đo CAL / Timing / Motor chạy (1000ms khi nghỉ)",
    ))

    # Virtual Terminal Timing
    out.append(draw_virtual_terminal(
        rx + 20, ry + 932, 1180, 416,
        "VTERM_TIMING — VIRTUAL TERMINAL (ĐO HÀNH TRÌNH & BƯỚC TỶ LỆ)",
        [
            ("#38bdf8", "[80s] [TIMING] BAT DAU DO THOI GIAN NANG KINH (UP)..."),
            ("#38bdf8", "[80s] [TIMING] Kinh chua o day. Dang tu ha xuong BOTTOM de chuan bi..."),
            ("#fbbf24", "[82s] [TIMING] Da cham day BOTTOM! Nghi 0.5s roi tu dong chay UP..."),
            ("#4ade80", "[83s] [TIMING] BAT DAU BAM GIO: Kinh dang chay UP len dinh TOP..."),
            ("#4ade80", "[88s] [TIMING] DO THANH CONG THOI GIAN NANG: 5210 ms (5.21s). Luu NVS!"),
            ("#94a3b8", "--- Thuc thi buoc ty le sau khi da luu time_up = 5210ms ---"),
            ("#38bdf8", "[95s] [VOICE -> MOTOR] NANG 1/2 KINH (2605ms) kich hoat!"),
            ("#4ade80", "[95s] [MOTOR] NANG KINH (UP) started | MODE_TIMED_STEP"),
            ("#4ade80", "[97s] [TIMED STEP] Hoan tat buoc thoi gian (2605ms). DUNG MOTOR."),
            ("#c084fc", "[97s] [SPEAKER] Hoan tat nang kinh -> Phat tieng: \"Da nang kinh\""),
            ("#e2e8f0", "[102s] [WEB] /api/status -> time_up=5210 | time_down=4800 | BASE=1880mV"),
        ],
    ))

    # Bottom Summary & Title Block
    out.append(f'''<g>
    <rect x="64" y="1520" width="1845" height="148" fill="#ffffff" stroke="#1e293b" stroke-width="1.8"/>
    <rect x="64" y="1520" width="1845" height="24" fill="#1e293b"/>
    {txt(76, 1537, "TỔNG HỢP THAM SỐ HIỆU CHUẨN CAL BASELINE & TIMING CALIBRATION (CONFIG.H)", size=11.8, fill="#ffffff", weight="800")}
    <g font-size="11" fill="#0f172a">
      <text x="76" y="1564"><tspan font-weight="800" fill="#d97706">CAL_BOOT_HOLD_MS</tspan>: 2000 ms | <tspan font-weight="800" fill="#d97706">CAL_BOOT_NEXT_MS</tspan>: 3000 ms</text>
      <text x="76" y="1584"><tspan font-weight="800" fill="#d97706">CAL_IGNORE_SAMPLE_START_MS</tspan>: 550 ms | <tspan font-weight="800" fill="#d97706">CAL_SAMPLE_INTERVAL_MS</tspan>: 40 ms</text>
      <text x="76" y="1604"><tspan font-weight="800" fill="#d97706">CAL_MIN_SAMPLES / MAX</tspan>: 20 .. 210 mẫu (bỏ 5 mẫu cuối, cắt 10% biên p10..p90)</text>
      <text x="76" y="1624"><tspan font-weight="800" fill="#d97706">CAL_MIN_SIGNAL_ABOVE_IDLE_MV</tspan>: 40 mV | <tspan font-weight="800" fill="#d97706">CAL_MAX_P10_P90_SPREAD_MV</tspan>: 250 mV</text>
      <text x="76" y="1644"><tspan font-weight="800" fill="#d97706">CAL_TOP_STALL_ABOVE_IDLE_MV</tspan>: 550 mV (xác nhận 150 ms) | <tspan font-weight="800" fill="#d97706">CAL_HARD_TIMEOUT</tspan>: 8000 ms</text>
      <text x="76" y="1662"><tspan font-weight="800" fill="#dc2626">KHÓA AN TOÀN</tspan>: Nếu !baselineValid → chặn SW_AUTO_UP và toàn bộ lệnh nâng giọng nói.</text>

      <line x1="1010" y1="1544" x2="1010" y2="1668" stroke="#cbd5e1"/>
      <text x="1026" y="1564"><tspan font-weight="800" fill="#0891b2">NVS Keys ('fordwin')</tspan>: cal_v1 (CalibrationRecord), time_up, time_down</text>
      <text x="1026" y="1584"><tspan font-weight="800" fill="#0891b2">Fallback Timing Mặc Định</tspan>: FULL_TRAVEL_TIME_UP_MS=5200ms | DOWN=4800ms</text>
      <text x="1026" y="1604"><tspan font-weight="800" fill="#0891b2">Khoảng Timing Hợp Lệ</tspan>: loadTravelTimes() nhận 1500..12000ms (save 1000..15000ms)</text>
      <text x="1026" y="1624"><tspan font-weight="800" fill="#0891b2">Thời gian nghỉ đảo chiều đo</tspan>: 500 ms tại biên trước khi bấm giờ hành trình chính</text>
      <text x="1026" y="1644"><tspan font-weight="800" fill="#0891b2">Ưu tiên bảo vệ</tspan>: TIMED_STEP vẫn ngắt ngay bởi LIMIT_TOP/BOTTOM &amp; Anti-Pinch (+20mV)</text>
      <text x="1026" y="1662"><tspan font-weight="800" fill="#64748b">Lệch dòng tải thực tế</tspan>: Chạy TIMING sau khi nạp baseline mới để đồng bộ thời gian thực.</text>
    </g>
  </g>''')

    out.append(draw_title_block(
        "STATES 6 & 7 — CAL BASELINE & TIMING STEPS",
        "FT-WIN-PROT-SIM-04",
        "4 OF 5",
    ))
    out.append(svg_footer())
    return "\n".join(out)
