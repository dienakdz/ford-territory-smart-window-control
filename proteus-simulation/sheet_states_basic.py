"""
Sheet 2 Generator: Proteus 8 Simulation States 1, 2 & 3
(Boot/Idle Standby, Manual UP/DOWN, and One-Touch AUTO UP/DOWN).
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


def _draw_switch_ladder(x: float, y: float, active_mode: str, mv_str: str) -> str:
    """Draw 4-mode analog switch ladder with highlighted active tap."""
    taps = [
        ("SW_RELEASED", "≥2850mV (3.13V)", "Nhả tay"),
        ("SW_UP", "2250–2800mV (2.52V)", "UP tay"),
        ("SW_AUTO_UP", "1400–2050mV (1.70V)", "AUTO UP"),
        ("SW_DOWN", "550–1150mV (0.85V)", "DOWN tay"),
        ("SW_AUTO_DOWN", "≤280mV (0.00V)", "AUTO DN"),
    ]
    parts = [
        f'<rect x="{x}" y="{y}" width="265" height="228" fill="{PALETTE["comp_fill"]}" stroke="{PALETTE["comp_stroke"]}" stroke-width="2"/>',
        txt(x + 8, y - 6, "SW2  4MODE_SWITCH (GPIO1)", size=11.5, fill="#000080", weight="800"),
    ]
    ty = y + 14
    for mode, vrange, desc in taps:
        is_act = mode == active_mode
        bg = "#16a34a" if is_act else "#fffdf0"
        fg = "#ffffff" if is_act else "#334155"
        bd = "#14532d" if is_act else "#d4c788"
        parts.append(f'<rect x="{x + 10}" y="{ty}" width="245" height="34" rx="4" fill="{bg}" stroke="{bd}" stroke-width="1.5"/>')
        parts.append(txt(x + 18, ty + 14, f"{'▶ ' if is_act else '  '}{mode} ({desc})", size=10.5, fill=fg, weight="800" if is_act else "600"))
        parts.append(txt(x + 22, ty + 28, vrange, size=9.5, fill="#dcfce7" if is_act else "#64748b", weight="600"))
        ty += 40
    parts.append(draw_voltmeter(x, y + 240, "VM_SW", "GPIO1 SWITCH_ADC", mv_str, PALETTE["sig"], w=142, h=62))
    return "\n  ".join(parts)


def _draw_bridge_diagram(x: float, y: float, mode: str) -> str:
    """Draw BTS7960 internal H-bridge conduction state for STOP, UP, or DOWN."""
    parts = [
        f'<rect x="{x}" y="{y}" width="235" height="190" fill="{PALETTE["comp_fill"]}" stroke="{PALETTE["comp_stroke"]}" stroke-width="2"/>',
        txt(x + 8, y - 6, "U4  BTS7960 H-BRIDGE (43A)", size=11.5, fill="#000080", weight="800"),
        # Power rails inside H-bridge
        f'<line x1="{x + 28}" y1="{y + 28}" x2="{x + 207}" y2="{y + 28}" stroke="#cc0000" stroke-width="2.5"/>',
        txt(x + 117, y + 20, "+12V_MOT (Qua ACS712)", size=9.5, fill="#990000", weight="700", anchor="middle"),
        f'<line x1="{x + 28}" y1="{y + 162}" x2="{x + 207}" y2="{y + 162}" stroke="#111827" stroke-width="2.5"/>',
        txt(x + 117, y + 178, "B- / GND (0V)", size=9.5, fill="#111827", weight="700", anchor="middle"),
    ]
    # Vertical legs
    parts.append(f'<line x1="{x + 56}" y1="{y + 28}" x2="{x + 56}" y2="{y + 162}" stroke="#94a3b8" stroke-width="2"/>')
    parts.append(f'<line x1="{x + 179}" y1="{y + 28}" x2="{x + 179}" y2="{y + 162}" stroke="#94a3b8" stroke-width="2"/>')
    # Cross bridge motor line
    parts.append(f'<line x1="{x + 56}" y1="{y + 95}" x2="{x + 179}" y2="{y + 95}" stroke="#64748b" stroke-width="2" stroke-dasharray="3,2"/>')

    # MOSFET labels Q1..Q4
    q_states = {
        "STOP": (False, False, False, False, "TẤT CẢ NGẮT (HI-Z)"),
        "UP": (True, False, False, True, "Q1 (PWM) + Q4 (ON) → M+ > M-"),
        "DOWN": (False, True, True, False, "Q2 (ON) + Q3 (PWM) → M- > M+"),
    }
    q1, q2, q3, q4, note = q_states[mode]
    nodes = [
        (x + 56, y + 58, "Q1 (HS-A)", q1),
        (x + 56, y + 132, "Q2 (LS-A)", q2),
        (x + 179, y + 58, "Q3 (HS-B)", q3),
        (x + 179, y + 132, "Q4 (LS-B)", q4),
    ]
    for qx, qy, qname, on in nodes:
        fill = "#16a34a" if on else "#e2e8f0"
        tcol = "#ffffff" if on else "#64748b"
        parts.append(f'<rect x="{qx - 34}" y="{qy - 14}" width="68" height="28" rx="4" fill="{fill}" stroke="#334155" stroke-width="1.5"/>')
        parts.append(txt(qx, qy + 4, qname, size=9.5, fill=tcol, weight="800", anchor="middle"))

    # Highlight current direction
    if mode == "UP":
        parts.append(f'<path d="M {x+56} {y+28} L {x+56} {y+95} L {x+179} {y+95} L {x+179} {y+162}" fill="none" stroke="#dc2626" stroke-width="3.2" marker-end="url(#arr-12v)"/>')
    elif mode == "DOWN":
        parts.append(f'<path d="M {x+179} {y+28} L {x+179} {y+95} L {x+56} {y+95} L {x+56} {y+162}" fill="none" stroke="#0284c7" stroke-width="3.2" marker-end="url(#arr-cyan)"/>')

    parts.append(txt(x + 117, y + 113, note, size=9.5, fill="#0f172a", weight="700", anchor="middle"))
    return "\n  ".join(parts)


def _draw_panel_content(
    px: float,
    py: float,
    pw: float,
    ph: float,
    title: str,
    badge: str,
    badge_color: str,
    border_color: str,
    sw_mode: str,
    sw_mv: str,
    bridge_mode: str,
    motor_state: str,
    v_mot: str,
    i_mot: str,
    acs_mv: str,
    pwm_label: str,
    probes: list[tuple[str, str, str]],
    mcu_notes: list[str],
    vterm_lines: list[tuple[str, str]],
    osc_trace_a: list[tuple[float, float]],
    osc_trace_b: list[tuple[float, float]],
    osc_title: str,
) -> str:
    """Render one complete simulation state panel."""
    parts = [draw_panel_box(px, py, pw, ph, title, badge, badge_color, border_color)]

    # Left: Switch ladder + Voltmeter
    parts.append(_draw_switch_ladder(px + 20, py + 64, sw_mode, sw_mv))

    # Top-Center: MCU Decision & Probes
    mx, my = px + 315, py + 64
    parts.append(f'<rect x="{mx}" y="{my}" width="320" height="228" fill="{PALETTE["comp_fill"]}" stroke="{PALETTE["comp_stroke"]}" stroke-width="2"/>')
    parts.append(txt(mx + 10, my - 6, "U1  ESP32-S3 (CORE 1 LOGIC)", size=11.5, fill="#000080", weight="800"))
    ny = my + 22
    for note in mcu_notes:
        parts.append(txt(mx + 10, ny, note, size=9.4, fill="#0f172a", weight="600"))
        ny += 18

    # Probe strip inside MCU box
    pr_y = my + 122
    for idx, (plbl, pst, pmod) in enumerate(probes):
        col = idx % 2
        row = idx // 2
        parts.append(draw_logic_probe(mx + 12 + col * 150, pr_y + row * 32, plbl, pst, pmod, 142))

    # Arrow Switch -> MCU
    parts.append(f'<line x1="{px + 285}" y1="{py + 150}" x2="{mx}" y2="{py + 150}" stroke="{PALETTE["sig_active"]}" stroke-width="2.6" marker-end="url(#arr-act)"/>')
    parts.append(txt(px + 300, py + 141, "GPIO1", size=9.5, fill="#006600", weight="800", anchor="middle"))

    # Center-Right: ACS712 + Ammeter + Voltmeter
    ax = px + 478
    ay = py + 304
    parts.append(draw_ammeter(ax, ay, "AM1", "Dòng qua ACS712", i_mot, w=156, h=62))
    parts.append(draw_voltmeter(px + 180, py + 304, "VM_ACS", "GPIO10 (R1=10/R2=20Ω)", acs_mv, PALETTE["sig"], w=156, h=62))

    # Right: BTS7960 H-Bridge + Motor
    bx = px + 668
    by = py + 64
    parts.append(f'<line x1="{mx + 320}" y1="{py + 150}" x2="{bx}" y2="{py + 150}" stroke="{PALETTE["sig_active"]}" stroke-width="2.6" marker-end="url(#arr-act)"/>')
    parts.append(txt(mx + 336, py + 141, "PWM/EN", size=9.5, fill="#006600", weight="800", anchor="middle"))
    parts.append(_draw_bridge_diagram(bx, by, bridge_mode))
    parts.append(draw_motor_widget(bx + 265, by, 240, 190, "M1", motor_state, v_mot, f"I = {i_mot}", pwm_label))
    parts.append(f'<line x1="{bx + 235}" y1="{by + 95}" x2="{bx + 265}" y2="{by + 95}" stroke="{PALETTE["pwr_12v"]}" stroke-width="3.2" marker-end="url(#arr-12v)"/>')

    # Bottom-Left of panel: Virtual Terminal
    parts.append(draw_virtual_terminal(px + 20, py + 382, 615, ph - 398, "VTERM — UART0 LOG", vterm_lines))

    # Bottom-Right of panel: Mini Oscilloscope
    parts.append(draw_oscilloscope(
        px + 655,
        py + 280,
        pw - 675,
        ph - 296,
        osc_title,
        [
            {"label": "CH A: GPIO4 RPWM", "color": "#facc15", "scale": "0..3.3V", "points": osc_trace_a},
            {"label": "CH B: GPIO5 LPWM", "color": "#22d3ee", "scale": "0..3.3V", "points": osc_trace_b},
        ],
    ))
    return "\n  ".join(parts)


def build_states_basic_sheet() -> str:
    """Return complete SVG string for Sheet 2 (States 1, 2 & 3)."""
    out: list[str] = [svg_header("Ford Territory Smart Window - States 1, 2 & 3")]
    out.append(sheet_banner(
        60, 52, 2480,
        "TRẠNG THÁI MÔ PHỎNG PROTEUS 8: KHỞI ĐỘNG / CHỜ, THỦ CÔNG (MANUAL) & TỰ ĐỘNG 1 CHẠM (AUTO)",
        "Đồng bộ trực tiếp với config.h, switch_control.cpp, motor_control.cpp — Hiển thị mức điện áp ADC, Logic Probes, PWM 180/255 và Virtual Terminal",
        "SHEET 2: IDLE / MANUAL / AUTO",
        "#0369a1",
    ))

    pwm_sq = [
        (0.0, 0.1), (0.05, 0.1), (0.05, 0.85), (0.19, 0.85), (0.19, 0.1),
        (0.25, 0.1), (0.25, 0.85), (0.39, 0.85), (0.39, 0.1),
        (0.45, 0.1), (0.45, 0.85), (0.59, 0.85), (0.59, 0.1),
        (0.65, 0.1), (0.65, 0.85), (0.79, 0.85), (0.79, 0.1),
        (0.85, 0.1), (0.85, 0.85), (0.98, 0.85), (0.98, 0.1), (1.0, 0.1),
    ]
    flat_zero = [(0.0, 0.1), (1.0, 0.1)]

    # Panel 1: BOOT & IDLE
    out.append(_draw_panel_content(
        60, 126, 1220, 672,
        "TRẠNG THÁI 1 — KHỞI ĐỘNG & CHỜ SẴN SÀNG (BOOT & NORMAL IDLE)",
        "MOTOR: STOPPED", "#475569", "#475569",
        "SW_RELEASED", "3.13 V (3130 mV)", "STOP", "STOP", "M+ = 0V | M- = 0V", "0.00 A", "1.67 V (Idle)", "RPWM=0 | LPWM=0",
        [("RPWM (G4)", "0", "LOW"), ("LPWM (G5)", "0", "LOW"), ("R_EN/L_EN", "0", "LOW"), ("LIM TOP/BOT", "0/0", "LOW"), ("PTT (G2)", "1", "HIGH"), ("WIFI AP+STA", "ON", "HIGH")],
        [
            "• motorInit(): RPWM=0, LPWM=0, REN=0, LEN=0 khi bật.",
            "• NVS 'fordwin': cal_v1, time_up=5200, down=4800.",
            "• SW2 nhả → GPIO1 = 3130mV (≥2850mV RELEASED).",
            "• LIMIT TOP/BOT=0 (NC đóng GND), PTT (G2)=1.",
            "• Wi-Fi AP (.4.1) & STA (.10.3) chạy nền; poll 1s.",
        ],
        [
            ("#94a3b8", "[0s] [RESET] POWER_ON | [BOOT] Ford Territory Starting..."),
            ("#4ade80", "[0s] [NVS] Loaded BASE=1880mV | TEST LIMIT=1900mV"),
            ("#4ade80", "[0s] [NVS] Travel: UP=5200ms | DOWN=4800ms"),
            ("#38bdf8", "[1s] [MODE] NORMAL MODE | Ready for Switch / Voice / Web"),
        ],
        flat_zero, flat_zero,
        "OSC — TRẠNG THÁI CHỜ (TẤT CẢ PWM = 0V)",
    ))

    # Panel 2: MANUAL UP
    out.append(_draw_panel_content(
        1320, 126, 1220, 672,
        "TRẠNG THÁI 2A — NÂNG KÍNH THỦ CÔNG (MODE_MANUAL — SW_UP)",
        "MOVING_UP (PWM 180)", "#15803d", "#16a34a",
        "SW_UP", "2.52 V (2520 mV)", "UP", "UP", "M+: +8.47V | M-: 0V", "~3.8 A (sim)", "1.88 V (VOM ref)", "RPWM=180 (~70.6%)",
        [("RPWM (G4)", "PWM", "PWM"), ("LPWM (G5)", "0", "LOW"), ("R_EN/L_EN", "1/1", "HIGH"), ("LIM_TOP (G8)", "0", "LOW"), ("ANTI-PINCH", "OFF", "OFF"), ("DEADTIME", "150", "PWM")],
        [
            "• Giữ UP → GPIO1 = 2250..2800mV (4 mẫu, 40ms).",
            "• Gọi motorRun(true, MODE_MANUAL) nâng kính.",
            "• RPWM = 180/255 (~70.6%), LPWM=0, R_EN=L_EN=1.",
            "• MODE_MANUAL chạy cả khi !baselineValid, no pinch.",
            "• Thả nút về SW_RELEASED (≥2850mV) → dừng ngay!",
        ],
        [
            ("#38bdf8", "[12s] [SWITCH] UP MANUAL | 2520mV"),
            ("#4ade80", "[12s] [MOTOR] NANG KINH (UP) started | PWM=180 | MODE_MANUAL"),
            ("#fbbf24", "[13s] [ACS] Monitoring idle display: 1880mV (Anti-Pinch OFF)"),
            ("#e2e8f0", "[14s] [SWITCH] RELEASED | 3130mV -> motorStop()"),
        ],
        pwm_sq, flat_zero,
        "OSC — NÂNG THỦ CÔNG (CH A: RPWM 70.6% DUTY)",
    ))

    # Panel 3: MANUAL DOWN
    out.append(_draw_panel_content(
        60, 814, 1220, 676,
        "TRẠNG THÁI 2B — HẠ KÍNH THỦ CÔNG (MODE_MANUAL — SW_DOWN)",
        "MOVING_DOWN (PWM 180)", "#1d4ed8", "#2563eb",
        "SW_DOWN", "0.85 V (850 mV)", "DOWN", "DOWN", "M+: 0V | M-: +8.47V", "~2.9 A (sim)", "> 1.67 V (1 chiều)", "LPWM=180 (~70.6%)",
        [("RPWM (G4)", "0", "LOW"), ("LPWM (G5)", "PWM", "PWM"), ("R_EN/L_EN", "1/1", "HIGH"), ("LIM_BOT (G9)", "0", "LOW"), ("ACS DIR", "+1D", "HIGH"), ("DEADTIME", "150", "PWM")],
        [
            "• Giữ DOWN → GPIO1 = 550..1150mV (~0.85V).",
            "• motorRun(false, MODE_MANUAL) + deadtime 150ms.",
            "• LPWM = 180/255 (~70.6%), RPWM=0, R_EN=L_EN=1.",
            "• ACS712 trước cầu H nên dòng qua vẫn 1 chiều.",
            "• Thả về RELEASED hoặc chạm LIMIT_BOT → dừng.",
        ],
        [
            ("#38bdf8", "[18s] [SWITCH] DOWN MANUAL | 850mV"),
            ("#60a5fa", "[18s] [MOTOR] HA KINH (DOWN) started | PWM=180 | MODE_MANUAL"),
            ("#e2e8f0", "[20s] [SWITCH] RELEASED | 3130mV -> motorStop()"),
            ("#94a3b8", "[20s] [SAFE] R_EN=LOW, L_EN=LOW, RPWM=0, LPWM=0"),
        ],
        flat_zero, pwm_sq,
        "OSC — HẠ THỦ CÔNG (CH B: LPWM 70.6% DUTY)",
    ))

    # Panel 4: AUTO UP / AUTO DOWN
    out.append(_draw_panel_content(
        1320, 814, 1220, 676,
        "TRẠNG THÁI 3 — TỰ ĐỘNG 1 CHẠM (MODE_AUTO: SW_AUTO_UP / SW_AUTO_DOWN)",
        "AUTO LATCHED (CHỐT LỆNH)", "#d97706", "#d97706",
        "SW_AUTO_UP", "1.70 V (1700 mV)", "UP", "UP", "M+: +8.47V (AUTO)", "~3.8 A (sim)", "1.88 V (<1.90V)", "RPWM=180 + PINCH",
        [("RPWM (G4)", "PWM", "PWM"), ("LPWM (G5)", "0", "LOW"), ("BASE_VAL", "OK", "HIGH"), ("ANTI-PINCH", "ON", "HIGH"), ("INRUSH IGN", "350", "PWM"), ("MAX_RUN", "8s", "LOW")],
        [
            "• AUTO UP (1400–2050mV): Khóa nếu !baselineValid.",
            "• Hợp lệ → chốt MODE_AUTO dù thả nút (3130mV).",
            "• Sau 350ms, monitorAntiPinch() so BASE + 20mV.",
            "• AUTO DOWN (≤280mV): Chốt hạ tới LIMIT_BOTTOM.",
            "• Dừng khi chạm biên, 8000ms, hoặc kẹt kính.",
        ],
        [
            ("#fbbf24", "[25s] [SWITCH] AUTO UP | 1700mV (baselineValid=true)"),
            ("#4ade80", "[25s] [MOTOR] NANG KINH (UP) started | MODE_AUTO"),
            ("#e2e8f0", "[25s] [SWITCH] RELEASED | 3130mV -> Tiep tuc chay MODE_AUTO"),
            ("#f87171", "[Neu !baselineValid] [SAFE] AUTO UP bi khoa: Hay CAL truoc!"),
        ],
        pwm_sq, flat_zero,
        "OSC — AUTO UP LATCHED + BẬT CHỐNG KẸT SAU 350ms",
    ))

    # Bottom Summary & Title Block
    out.append(f'''<g>
    <rect x="64" y="1520" width="1845" height="148" fill="#ffffff" stroke="#1e293b" stroke-width="1.8"/>
    <rect x="64" y="1520" width="1845" height="24" fill="#1e293b"/>
    {txt(76, 1537, "BẢNG CHÂN TRỊ MÔ PHỎNG CÔNG TẮC 4 NẤC (GPIO1) & ĐIỀU KHIỂN CẦU H BTS7960 (GPIO4..7)", size=11.8, fill="#ffffff", weight="800")}
    <g font-size="11" fill="#0f172a">
      <text x="76" y="1564"><tspan font-weight="800" fill="#1e293b">1. SW_RELEASED</tspan>: ≥ 2850 mV (~3.13V) → Dừng nếu MODE_MANUAL; Giữ chạy nếu MODE_AUTO</text>
      <text x="76" y="1584"><tspan font-weight="800" fill="#15803d">2. SW_UP</tspan>: 2250 – 2800 mV (~2.52V) → RPWM=180, LPWM=0, R_EN=L_EN=1 (Chạy khi giữ)</text>
      <text x="76" y="1604"><tspan font-weight="800" fill="#d97706">3. SW_AUTO_UP</tspan>: 1400 – 2050 mV (~1.70V) → RPWM=180 + Anti-Pinch (Khóa nếu !baselineValid)</text>
      <text x="76" y="1624"><tspan font-weight="800" fill="#1d4ed8">4. SW_DOWN</tspan>: 550 – 1150 mV (~0.85V) → LPWM=180, RPWM=0, R_EN=L_EN=1 (Chạy khi giữ)</text>
      <text x="76" y="1644"><tspan font-weight="800" fill="#0369a1">5. SW_AUTO_DOWN</tspan>: ≤ 280 mV (~0.00V) → LPWM=180, R_EN=L_EN=1 (Chạy tới LIMIT_BOTTOM)</text>
      <text x="76" y="1662"><tspan font-weight="800" fill="#dc2626">6. SW_UNKNOWN</tspan>: Ngoài các dải trên → Ngắt an toàn motorStop() ngay lập tức</text>

      <line x1="1010" y1="1544" x2="1010" y2="1668" stroke="#cbd5e1"/>
      <text x="1026" y="1564"><tspan font-weight="800" fill="#000080">THÔNG SỐ ĐỘNG CƠ &amp; PWM</tspan>: MOTOR_SPEED_PWM = 180 / 255 (~70.6% duty cycle)</text>
      <text x="1026" y="1584"><tspan font-weight="800" fill="#000080">DEADTIME BẢO VỆ CẦU H</tspan>: MOTOR_DIRECTION_DEADTIME_MS = 150 ms trước khi đổi chiều</text>
      <text x="1026" y="1604"><tspan font-weight="800" fill="#000080">CHỐNG DỘI CÔNG TẮC</tspan>: SWITCH_DEBOUNCE_MS = 40 ms (lấy trung bình 4 mẫu ADC_11db)</text>
      <text x="1026" y="1624"><tspan font-weight="800" fill="#000080">GIỚI HẠN AN TOÀN</tspan>: MAX_RUN_MS = 8000 ms (tự ngắt nếu kẹt cơ hoặc đứt dây hành trình)</text>
      <text x="1026" y="1644"><tspan font-weight="800" fill="#b45309">VỊ TRÍ ACS712</tspan>: Mắc trước BTS7960 nên dòng UP &amp; DOWN đều cùng một chiều đo dương</text>
      <text x="1026" y="1662"><tspan font-weight="800" fill="#64748b">PHẢN HỒI LOA</tspan>: SPEAKER_FEEDBACK_VOICE_ONLY = true → thao tác nút tay giữ im lặng</text>
    </g>
  </g>''')

    out.append(draw_title_block(
        "STATES 1, 2 & 3 — IDLE, MANUAL & AUTO MODES",
        "FT-WIN-PROT-SIM-02",
        "2 OF 5",
    ))
    out.append(svg_footer())
    return "\n".join(out)
