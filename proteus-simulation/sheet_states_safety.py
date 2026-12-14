"""
Sheet 3 Generator: Proteus 8 Simulation States 4 & 5
(Adaptive Anti-Pinch Stall + 1s Reverse & Limit Switches / Safety Fault Locks).
"""

from proteus_svg_lib import (
    PALETTE,
    draw_ammeter,
    draw_logic_probe,
    draw_motor_widget,
    draw_oscilloscope,
    draw_panel_box,
    draw_title_block,
    draw_virtual_terminal,
    draw_voltmeter,
    sheet_banner,
    svg_footer,
    svg_header,
    txt,
)


def _draw_limit_card(
    x: float,
    y: float,
    w: float,
    h: float,
    title: str,
    badge: str,
    badge_col: str,
    g8_state: tuple[str, str],
    g9_state: tuple[str, str],
    g1_state: str,
    motor_state: str,
    bullets: list[str],
) -> str:
    """Draw a compact safety/limit state card."""
    parts = [draw_panel_box(x, y, w, h, title, badge, badge_col, badge_col, badge_w=134)]
    parts.append(draw_logic_probe(x + 14, y + 52, "GPIO8 LIM_TOP", g8_state[0], g8_state[1], 184))
    parts.append(draw_logic_probe(x + 210, y + 52, "GPIO9 LIM_BOT", g9_state[0], g9_state[1], 184))

    parts.append(f'<rect x="{x + 14}" y="{y + 88}" width="{w - 28}" height="34" rx="4" fill="#fffdf0" stroke="#d4c788"/>')
    parts.append(txt(x + 24, y + 109, f"ADC GPIO1: {g1_state}", size=10.5, fill="#000080", weight="700"))

    parts.append(draw_motor_widget(x + 85, y + 136, 240, 140, "M1", motor_state, "M+ = 0V | M- = 0V", "I = 0.00 A", "RPWM=0 | LPWM=0"))

    by = y + 300
    for line in bullets:
        parts.append(txt(x + 14, by, line, size=10.2, fill="#0f172a", weight="600"))
        by += 20
    return "\n  ".join(parts)


def build_states_safety_sheet() -> str:
    """Return complete SVG string for Sheet 3 (Anti-Pinch & Safety Limits)."""
    out: list[str] = [svg_header("Ford Territory Smart Window - States 4 & 5 (Anti-Pinch & Limits)")]
    out.append(sheet_banner(
        60, 52, 2480,
        "TRẠNG THÁI MÔ PHỎNG PROTEUS 8: CHỐNG KẸT (ANTI-PINCH + ĐẢO CHIỀU 1s) & GIỚI HẠN HÀNH TRÌNH / BẢO VỆ LỖI",
        "Đồng bộ với anti_pinch.cpp, motor_control.cpp, config.h — Ngưỡng BASE + 20 mV (150 ms), bỏ qua 350 ms khởi động, deadtime 150 ms, đảo 1000 ms",
        "SHEET 3: ANTI-PINCH & SAFETY",
        "#dc2626",
    ))

    # ==================== TOP-LEFT: PANEL 4A STALL DETECTION ====================
    p1x, p1y, p1w, p1h = 60, 128, 1220, 446
    out.append(draw_panel_box(
        p1x, p1y, p1w, p1h,
        "TRẠNG THÁI 4A — PHÁT HIỆN VẬT CẢN / KẸT KÍNH (STALL DETECTION)",
        "ACS >= BASE + 20mV (150ms)", "#dc2626", "#dc2626",
    ))
    # Condition block
    out.append(f'''<g>
    <rect x="{p1x + 20}" y="{p1y + 58}" width="375" height="205" fill="{PALETTE['comp_fill']}" stroke="{PALETTE['comp_stroke']}" stroke-width="2"/>
    {txt(p1x + 28, p1y + 52, "ĐIỀU KIỆN KÍCH HOẠT (monitorAntiPinch)", size=11, fill="#000080", weight="800")}
    {txt(p1x + 32, p1y + 82, "1. motorState == MOVING_UP", size=10.8, fill="#0f172a", weight="700")}
    {txt(p1x + 32, p1y + 104, "2. currentRunMode ∈ {MODE_AUTO, MODE_TIMED_STEP}", size=10.8, fill="#0f172a", weight="700")}
    {txt(p1x + 32, p1y + 126, "3. baselineValid == true (đã lưu NVS 'cal_v1')", size=10.8, fill="#15803d", weight="700")}
    {txt(p1x + 32, p1y + 148, "4. t - motorStartMs ≥ 350 ms (ACS_IGNORE_START_MS)", size=10.8, fill="#0f172a", weight="700")}
    <line x1="{p1x + 32}" y1="{p1y + 162}" x2="{p1x + 382}" y2="{p1y + 162}" stroke="#d4c788"/>
    {txt(p1x + 32, p1y + 184, "5. acsMv (10-sample avg) ≥ savedCal.baselineMv + 20", size=10.8, fill="#dc2626", weight="800")}
    {txt(p1x + 32, p1y + 206, "6. Duy trì liên tục ≥ 150 ms (ACS_STALL_CONFIRM_MS)", size=10.8, fill="#dc2626", weight="800")}
    {txt(p1x + 32, p1y + 230, "→ Kích hoạt motorStop() ngay lập tức!", size=10.8, fill="#991b1b", weight="800")}
    {txt(p1x + 32, p1y + 250, "   Ghi log: [CHONG KET] ... (UNVALIDATED)", size=10, fill="#64748b", weight="600")}
  </g>''')

    # ACS712 + Divider + Meters
    out.append(f'''<g>
    <rect x="{p1x + 425}" y="{p1y + 58}" width="320" height="165" fill="{PALETTE['comp_fill']}" stroke="{PALETTE['comp_stroke']}" stroke-width="2"/>
    {txt(p1x + 433, p1y + 52, "U3  ACS712 + CHIA ÁP R1=10Ω / R2=20Ω", size=11, fill="#000080", weight="800")}
    {txt(p1x + 438, p1y + 84, "• Vật cản ép kính → dòng motor tăng vọt", size=10.5, fill="#dc2626", weight="700")}
    {txt(p1x + 438, p1y + 104, "• Dòng IP+/IP- (đảo chiều) → VIOUT tăng", size=10.5, fill="#0f172a")}
    {txt(p1x + 438, p1y + 124, "• Chia áp 2/3 về GPIO10 (ADC_11db, 10 mẫu):", size=10.5, fill="#0f172a")}
    {txt(p1x + 448, p1y + 146, "Idle: ~1670 mV | UP bình thường: ~1880 mV", size=10.2, fill="#334155", weight="600")}
    {txt(p1x + 448, p1y + 166, "Ngưỡng thử: BASE + 20 mV (= 1900 mV)", size=10.5, fill="#d97706", weight="800")}
    {txt(p1x + 448, p1y + 186, "Khi kẹt thực: ≥ 1970 mV (vượt ngưỡng!)", size=10.5, fill="#dc2626", weight="800")}
    {txt(p1x + 438, p1y + 208, "• Lưu ý: Luôn cần thử trên đồ gá an toàn", size=10, fill="#64748b")}
  </g>''')
    out.append(draw_ammeter(p1x + 425, p1y + 236, "AM_STALL", "Dòng khi kẹt vật cản", "6.80 A (Tăng)", "#dc2626", w=152, h=64))
    out.append(draw_voltmeter(p1x + 593, p1y + 236, "VM_GPIO10", "ACS_ADC ≥ BASE+20", "1.97 V (≥1.90V)", "#dc2626", w=152, h=64))

    # Motor & Probes right side of Panel 4A
    out.append(draw_motor_widget(p1x + 775, p1y + 58, 224, 175, "M1", "STOP", "V: NGẮT TỨC THÌ", "I: 6.80 → 0A", "RPWM=0 | LPWM=0"))
    out.append(draw_logic_probe(p1x + 1015, p1y + 62, "STALL DET", "1", "HIGH", 185))
    out.append(draw_logic_probe(p1x + 1015, p1y + 96, "RPWM (G4)", "0", "LOW", 185))
    out.append(draw_logic_probe(p1x + 1015, p1y + 130, "R_EN/L_EN", "0", "LOW", 185))
    out.append(draw_logic_probe(p1x + 1015, p1y + 164, "BASE_VALID", "1", "HIGH", 185))
    out.append(draw_logic_probe(p1x + 1015, p1y + 198, "EXP_REV", "1", "HIGH", 185))

    # Bottom strip inside Panel 4A
    out.append(f'''<rect x="{p1x + 20}" y="{p1y + 318}" width="1180" height="112" rx="5" fill="#fef2f2" stroke="#fca5a5" stroke-width="1.6"/>
    {txt(p1x + 34, p1y + 342, "THỨ TỰ XỬ LÝ TẠI THỜI ĐIỂM PHÁT HIỆN KẸT (anti_pinch.cpp dòng 62-83):", size=11.5, fill="#991b1b", weight="800")}
    {txt(p1x + 34, p1y + 365, "1) Lưu cờ wasVoice = isVoiceDriven; rồi gọi motorStop() → Ngắt RPWM=0, LPWM=0, R_EN=0, L_EN=0 (xóa isVoiceDriven).", size=10.8, fill="#0f172a")}
    {txt(p1x + 34, p1y + 387, "2) KHÔNG phát loa lúc này! Tránh sụt áp nguồn 5V/12V khi cầu H BTS7960 chuẩn bị đảo chiều motor.", size=10.8, fill="#0f172a", weight="700")}
    {txt(p1x + 34, p1y + 409, "3) Kiểm tra ENABLE_EXPERIMENTAL_REVERSE == true && !bottomReached() → Chuyển sang Trạng thái 4B (Đảo chiều 1s).", size=10.8, fill="#0f172a")}''')

    # ==================== TOP-RIGHT: PANEL 4B 1s REVERSE & POST-STOP SPEAKER ====================
    p2x, p2y, p2w, p2h = 1320, 128, 1220, 446
    out.append(draw_panel_box(
        p2x, p2y, p2w, p2h,
        "TRẠNG THÁI 4B — ĐẢO CHIỀU HẠ KÍNH 1000ms & PHÁT LOA SAU KHI DỪNG (MODE_ANTI_PINCH_REVERSE)",
        "REVERSE DOWN (1000ms)", "#0284c7", "#0284c7",
    ))
    # 3 step flow cards inside Panel 4B
    steps_4b = [
        ("BƯỚC 1: DEADTIME 150ms", "#fffbeb", "#d97706", [
            "• motorRun() gọi motorStop()",
            "• delay(150 ms) trước khi đảo",
            "• RPWM=0, LPWM=0, EN=0",
            "• Bảo vệ ngắn mạch cầu H",
        ]),
        ("BƯỚC 2: HẠ KÍNH 1000ms", "#eff6ff", "#1d4ed8", [
            "• LPWM=180 (~70.6%), RPWM=0",
            "• R_EN=HIGH, L_EN=HIGH",
            "• Motor quay ↺ DOWN tối đa 1s",
            "• Dừng sớm nếu chạm BOTTOM",
            "• Hủy nếu bấm công tắc tay",
        ]),
        ("BƯỚC 3: DỪNG HẲN → LOA", "#f0fdf4", "#15803d", [
            "• Hết 1000ms → motorStop()",
            "• Nguồn 5V/12V ổn định 100%",
            "• notifyWindowAntiPinch(wasVoice)",
            "• Nếu voiceDriven=true → Loa",
            "  MAX98357A: \"Kẹt kính, đã hạ\"",
        ]),
    ]
    sx = p2x + 20
    for stitle, sbg, sbd, slines in steps_4b:
        out.append(f'<rect x="{sx}" y="{p2y + 58}" width="242" height="236" rx="5" fill="{sbg}" stroke="{sbd}" stroke-width="1.8"/>')
        out.append(f'<rect x="{sx}" y="{p2y + 58}" width="242" height="26" rx="4" fill="{sbd}"/>')
        out.append(txt(sx + 10, p2y + 76, stitle, size=10.5, fill="#ffffff", weight="800"))
        ly = p2y + 104
        for sl in slines:
            out.append(txt(sx + 10, ly, sl, size=10, fill="#0f172a", weight="600"))
            ly += 24
        sx += 256

    out.append(draw_motor_widget(p2x + 792, p2y + 58, 218, 175, "M1", "DOWN", "M-: +8.47V (REV)", "I_REV: ~2.9 A", "LPWM=180 (1s)"))
    out.append(draw_logic_probe(p2x + 1022, p2y + 62, "RPWM (G4)", "0", "LOW", 180))
    out.append(draw_logic_probe(p2x + 1022, p2y + 96, "LPWM (G5)", "PWM", "PWM", 180))
    out.append(draw_logic_probe(p2x + 1022, p2y + 130, "R_EN/L_EN", "1/1", "HIGH", 180))
    out.append(draw_logic_probe(p2x + 1022, p2y + 164, "MODE_REV", "1", "HIGH", 180))
    out.append(draw_logic_probe(p2x + 1022, p2y + 198, "SPK (POST)", "ON", "PWM", 180))

    # Bottom strip inside Panel 4B: Priority Interrupt Rule
    out.append(f'''<rect x="{p2x + 20}" y="{p2y + 318}" width="1180" height="112" rx="5" fill="#eff6ff" stroke="#93c5fd" stroke-width="1.6"/>
    {txt(p2x + 34, p2y + 342, "ƯU TIÊN NGẮT KHẨN CẤP KHI ĐANG ĐẢO CHIỀU (switch_control.cpp dòng 55-63):", size=11.5, fill="#1e3a8a", weight="800")}
    {txt(p2x + 34, p2y + 365, "• Nếu đang ở MODE_ANTI_PINCH_REVERSE mà người dùng gạt công tắc (mode != SW_RELEASED) → motorStop() ngay lập tức!", size=10.8, fill="#0f172a", weight="700")}
    {txt(p2x + 34, p2y + 387, "• Nếu chạm LIMIT_BOTTOM trong lúc đảo chiều 1s → ngắt motor ngay và phát cảnh báo loa (nếu isVoiceDriven).", size=10.8, fill="#0f172a")}
    {txt(p2x + 34, p2y + 409, "• Với SPEAKER_FEEDBACK_VOICE_ONLY = true: thao tác nút tay chỉ chạy đảo chiều 1s, không phát loa.", size=10.8, fill="#475569")}''')

    # ==================== MIDDLE: FULL-WIDTH OSCILLOSCOPE ====================
    dso_traces = [
        {
            "label": "CH A: GPIO10 ACS_ADC (mV)",
            "color": "#e879f9",
            "scale": "Idle 1.67V | Base 1.88V | Thr 1.90V | Stall 1.97V",
            "points": [
                (0.00, 0.16), (0.06, 0.16), (0.09, 0.72), (0.14, 0.44), (0.34, 0.45),
                (0.36, 0.86), (0.42, 0.88), (0.43, 0.18), (0.49, 0.18),
                (0.52, 0.56), (0.57, 0.40), (0.88, 0.39), (0.89, 0.16), (1.00, 0.16),
            ],
        },
        {
            "label": "CH B: GPIO4 RPWM (Nâng UP)",
            "color": "#facc15",
            "scale": "PWM 180/255 (~70.6%)",
            "points": [
                (0.00, 0.08), (0.06, 0.08), (0.06, 0.86), (0.09, 0.86), (0.09, 0.08),
                (0.11, 0.08), (0.11, 0.86), (0.14, 0.86), (0.14, 0.08),
                (0.16, 0.08), (0.16, 0.86), (0.19, 0.86), (0.19, 0.08),
                (0.21, 0.08), (0.21, 0.86), (0.24, 0.86), (0.24, 0.08),
                (0.26, 0.08), (0.26, 0.86), (0.29, 0.86), (0.29, 0.08),
                (0.31, 0.08), (0.31, 0.86), (0.34, 0.86), (0.34, 0.08),
                (0.36, 0.08), (0.36, 0.86), (0.42, 0.86), (0.42, 0.08), (1.00, 0.08),
            ],
        },
        {
            "label": "CH C: GPIO5 LPWM (Đảo DOWN 1s)",
            "color": "#22d3ee",
            "scale": "PWM 180/255 (1000ms)",
            "points": [
                (0.00, 0.08), (0.49, 0.08),
                (0.49, 0.86), (0.52, 0.86), (0.52, 0.08),
                (0.55, 0.08), (0.55, 0.86), (0.58, 0.86), (0.58, 0.08),
                (0.61, 0.08), (0.61, 0.86), (0.64, 0.86), (0.64, 0.08),
                (0.67, 0.08), (0.67, 0.86), (0.70, 0.86), (0.70, 0.08),
                (0.73, 0.08), (0.73, 0.86), (0.76, 0.86), (0.76, 0.08),
                (0.79, 0.08), (0.79, 0.86), (0.82, 0.86), (0.82, 0.08),
                (0.85, 0.08), (0.85, 0.86), (0.88, 0.86), (0.88, 0.08), (1.00, 0.08),
            ],
        },
        {
            "label": "CH D: GPIO21 SPK_DIN (MAX98357A)",
            "color": "#4ade80",
            "scale": "Voice-Only Post-Stop",
            "points": [
                (0.00, 0.5), (0.90, 0.5), (0.905, 0.9), (0.91, 0.15), (0.915, 0.88),
                (0.92, 0.12), (0.925, 0.9), (0.93, 0.18), (0.935, 0.86), (0.94, 0.15),
                (0.945, 0.85), (0.95, 0.2), (0.955, 0.82), (0.96, 0.25), (0.965, 0.5), (1.00, 0.5),
            ],
        },
    ]
    out.append(draw_oscilloscope(
        60, 588, 2480, 434,
        "OSC_PINCH — DIỄN BIẾN TÍN HIỆU MÔ PHỎNG CHU TRÌNH CHỐNG KẸT & ĐẢO CHIỀU 1 GIÂY",
        dso_traces,
        markers=[
            (0.06, "t=0ms: START UP", "#facc15"),
            (0.14, "t=350ms: END INRUSH", "#94a3b8"),
            (0.36, "OBSTACLE (≥BASE+20mV)", "#f87171"),
            (0.42, "+150ms CONFIRM -> STOP", "#ef4444"),
            (0.49, "+150ms DEADTIME -> REV 1s", "#22d3ee"),
            (0.88, "1000ms STOP", "#e2e8f0", "end"),
            (0.90, "SPEAKER AUDIO", "#4ade80", "start"),
        ],
        footer_note="Chú giải: Pha 0..350ms bỏ qua dòng khởi động (Inrush) • Ngưỡng kẹt = Baseline + 20mV duy trì 150ms • Deadtime 150ms • Đảo chiều hạ kính 1000ms • Loa chỉ phát sau khi motor dừng hẳn",
    ))

    # ==================== BOTTOM ROW: LIMIT CARDS + VIRTUAL TERMINAL ====================
    out.append(_draw_limit_card(
        60, 1038, 410, 460,
        "5A — LIMIT_TOP (ĐỈNH)", "TOP REACHED", "#15803d",
        ("1 (HỞ)", "HIGH"), ("0 (NC)", "LOW"), "RELEASED / AUTO_UP", "STOP",
        [
            "• Bình thường NC nối GND → GPIO8 = LOW.",
            "• Kính chạm đỉnh → công tắc mở → HIGH.",
            "• monitorLimits() gọi motorStop() tức thì.",
            "• Khóa chiều UP (UP blocked), chỉ cho DOWN.",
            "• Ghi log thời gian chạy UP thực tế (ms).",
        ],
    ))
    out.append(_draw_limit_card(
        490, 1038, 410, 460,
        "5B — LIMIT_BOTTOM (ĐÁY)", "BOTTOM REACHED", "#1d4ed8",
        ("0 (NC)", "LOW"), ("1 (HỞ)", "HIGH"), "RELEASED / AUTO_DN", "STOP",
        [
            "• Bình thường NC nối GND → GPIO9 = LOW.",
            "• Kính chạm đáy → công tắc mở → HIGH.",
            "• Ngắt motor ngay (kể cả khi đang đảo 1s).",
            "• Khóa chiều DOWN (DOWN blocked), chỉ cho UP.",
            "• Phát loa nếu lệnh gốc là Voice-Driven.",
        ],
    ))
    out.append(_draw_limit_card(
        920, 1038, 410, 460,
        "5C — XUNG ĐỘT LIMIT", "MOTOR LOCKED!", "#b91c1c",
        ("1 (HỞ)", "HIGH"), ("1 (HỞ)", "HIGH"), "ANY (BỊ KHÓA)", "STOP",
        [
            "• limitsConflict() = topReached() && bottomReached().",
            "• Xảy ra nếu đứt dây/kẹt cả 2 công tắc NC.",
            "• motorRun() từ chối chạy cả UP lẫn DOWN.",
            "• Đang chạy mà phát sinh → motorStop() ngay.",
            "• Đặt lại currentRunMode = MODE_MANUAL.",
        ],
    ))
    out.append(_draw_limit_card(
        1350, 1038, 410, 460,
        "5D — TIMEOUT / UNKNOWN", "SAFE STOP", "#d97706",
        ("0 (NC)", "LOW"), ("0 (NC)", "LOW"), "OUT OF RANGE (e.g. 1.3V)", "STOP",
        [
            "• MAX_RUN_MS = 8000 ms: chạy quá 8s tự ngắt.",
            "• Phòng ngừa hỏng công tắc hành trình.",
            "• SW_UNKNOWN: điện áp GPIO1 ngoài 5 dải.",
            "• Ví dụ 1.25V / 2.15V / chập chờn → dừng ngay.",
            "• Ngăn kẹt cháy cuộn motor hoặc sập ắc quy.",
        ],
    ))

    # VTERM2 on bottom right
    vterm2 = [
        ("#fbbf24", "[32s] [ACS] UP=1882mV | BASE=1880mV | THR=1900mV"),
        ("#f87171", "[33s] [ACS] UP=1975mV | BASE=1880mV | THR=1900mV"),
        ("#f87171", "[33s] [CHONG KET] Phat hien ket khi AUTO UP! ACS>=BASE+20mV trong 150ms. (UNVALIDATED)"),
        ("#38bdf8", "[33s] [CHONG KET] HA KINH TRONG TOI DA 1 GIAY."),
        ("#38bdf8", "[33s] [CHONG KET] Bat dau ha kinh toi da 1s."),
        ("#4ade80", "[34s] [CHONG KET] Da ha kinh 1s sau khi ket - DUNG MOTOR."),
        ("#c084fc", "[34s] [SPEAKER] Phat canh bao: \"Ket kinh, da ha kinh\""),
        ("#94a3b8", "--- Cac su kien bao ve hanh trinh & an toan khac ---"),
        ("#4ade80", "[40s] [LIMIT] CHAM DINH TOP! Thoi gian chay UP: 5180 ms (5.18s)"),
        ("#f87171", "[45s] [SAFE] LOI: Ca hai cong tac hanh trinh cung kich hoat! Motor locked."),
        ("#fbbf24", "[54s] [SAFE] CANH BAO: Motor chay qua thoi gian cho phep (MAX_RUN_MS)."),
        ("#fbbf24", "[56s] [SWITCH] Canh bao: Dien ap cong tac khong hop le. DUNG MOTOR."),
    ]
    out.append(draw_virtual_terminal(
        1780, 1038, 760, 460,
        "VTERM2 — VIRTUAL TERMINAL (CHỐNG KẸT & AN TOÀN)",
        vterm2,
    ))

    # Bottom Summary & Title Block
    out.append(f'''<g>
    <rect x="64" y="1520" width="1845" height="148" fill="#ffffff" stroke="#1e293b" stroke-width="1.8"/>
    <rect x="64" y="1520" width="1845" height="24" fill="#1e293b"/>
    {txt(76, 1537, "THỨ TỰ ƯU TIÊN BẢO VỆ AN TOÀN TRÊN CORE 1 & CÁC HẰNG SỐ THỬ NGHIỆM (CONFIG.H)", size=11.8, fill="#ffffff", weight="800")}
    <g font-size="11" fill="#0f172a">
      <text x="76" y="1564"><tspan font-weight="800" fill="#b91c1c">ƯU TIÊN 1 — Xung đột hành trình</tspan>: limitsConflict() (GPIO8=1 &amp; GPIO9=1) → Khóa cứng motor ngay</text>
      <text x="76" y="1584"><tspan font-weight="800" fill="#15803d">ƯU TIÊN 2 — Công tắc hành trình NC</tspan>: LIMIT_TOP (GPIO8=1) ngắt UP; LIMIT_BOTTOM (GPIO9=1) ngắt DOWN</text>
      <text x="76" y="1604"><tspan font-weight="800" fill="#1d4ed8">ƯU TIÊN 3 — Can thiệp công tắc tay &amp; Timeout</tspan>: Bấm công tắc hủy MODE_ANTI_PINCH_REVERSE; quá 8000 ms ngắt</text>
      <text x="76" y="1624"><tspan font-weight="800" fill="#d97706">ƯU TIÊN 4 — Chống kẹt thích ứng (UNVALIDATED)</tspan>: ACS_IGNORE_START_MS=350ms, MARGIN=+20mV, CONFIRM=150ms</text>
      <text x="76" y="1644"><tspan font-weight="800" fill="#0284c7">ƯU TIÊN 5 — Đảo chiều &amp; Tối ưu nguồn loa</tspan>: ENABLE_EXPERIMENTAL_REVERSE=true (1000ms) → Dừng hẳn → Phát loa</text>
      <text x="76" y="1662"><tspan font-weight="800" fill="#64748b">LƯU Ý AN TOÀN</tspan>: Thử nghiệm chống kẹt trên đồ gá / vật cản kiểm chuẩn; không dùng bộ phận cơ thể người.</text>

      <line x1="1040" y1="1544" x2="1040" y2="1668" stroke="#cbd5e1"/>
      <text x="1056" y="1564"><tspan font-weight="800" fill="#000080">Số liệu VOM tham chiếu (07/11/2026)</tspan>:</text>
      <text x="1056" y="1584">• Motor dừng (Idle): ~1.67 V | Khởi động UP: 1.93 – 1.94 V</text>
      <text x="1056" y="1604">• AUTO UP chạy ổn định: 1.87 – 1.89 V</text>
      <text x="1056" y="1624">• Bị cản / kẹt kính khi AUTO UP: 1.97 – 1.98 V (chênh ~95 mV)</text>
      <text x="1056" y="1644">• Cấu hình firmware hiện tại: ANTI_PINCH_MARGIN_MV = 20 mV (nhạy cao)</text>
      <text x="1056" y="1662">• Cầu chia áp ACS712 → GPIO10: R1 = 10Ω, R2 = 20Ω (tỉ lệ 2/3)</text>
    </g>
  </g>''')

    out.append(draw_title_block(
        "STATES 4 & 5 — ANTI-PINCH & SAFETY PROTECTION",
        "FT-WIN-PROT-SIM-03",
        "3 OF 5",
    ))
    out.append(svg_footer())
    return "\n".join(out)
