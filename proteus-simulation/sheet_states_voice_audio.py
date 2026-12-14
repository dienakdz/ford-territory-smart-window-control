"""
Sheet 5 Generator: Proteus 8 Simulation State 8
(Dual-Core Voice Control PTT + INMP441, Wi-Fi AP+STA & Flask NLP, MAX98357A Speaker).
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


def build_states_voice_audio_sheet() -> str:
    """Return complete SVG string for Sheet 5 (Voice, Wi-Fi/Flask & Speaker)."""
    out: list[str] = [svg_header("Ford Territory Smart Window - State 8 (Voice, Wi-Fi & Speaker)")]
    out.append(sheet_banner(
        60, 52, 2480,
        "TRẠNG THÁI MÔ PHỎNG PROTEUS 8: GIỌNG NÓI DUAL-CORE (PTT + INMP441), WI-FI / FLASK NLP & LOA MAX98357A",
        "Đồng bộ với voice_control.cpp, speaker_control.cpp, web_server.cpp, server_voice.py, audio/recognizer.py, nlp/matcher.py & config.h",
        "SHEET 5: VOICE AI & SPEAKER",
        "#4f46e5",
    ))

    # ==================== TOP PIPELINE STRIP ====================
    out.append('<rect x="60" y="126" width="2480" height="112" rx="6" fill="#eef2ff" stroke="#4f46e5" stroke-width="1.8"/>')
    pipe_steps = [
        ("1. KÍCH HOẠT", "#1e293b", ["• PTT GPIO2 → LOW (50ms)", "• Hoặc Web /api/voice/record", "• Gọi speakerStop() ngay!"]),
        ("2. CORE 0 THU ÂM I²S", "#0369a1", ["• Cấp phát 96,000B PSRAM", "• INMP441 16kHz × 3s (3.3V)", "• DC-Blocker 0.985 + VAD≥180"]),
        ("3. WIFI STA → FLASK", "#4f46e5", ["• 172.20.10.3 → .2:5000", "• POST /recognize (96KB)", "• Giải phóng PSRAM ngay"]),
        ("4. GOOGLE STT + NLP", "#7e22ce", ["• Digital AGC (max 3.5x)", "• Google STT (vi-VN) + 400ms", "• NLP 2 lớp (0.72) → 8 lệnh"]),
        ("5. CORE 1 & LOA I²S", "#15803d", ["• Check baselineValid (lệnh UP)", "• motorRun(..., voiceDriven=true)", "• Motor DỪNG → Loa MAX98357A"]),
    ]
    px = 76
    for idx, (st_t, st_c, st_lines) in enumerate(pipe_steps):
        out.append(f'<rect x="{px}" y="138" width="464" height="88" rx="5" fill="#ffffff" stroke="{st_c}" stroke-width="1.8"/>')
        out.append(f'<rect x="{px}" y="138" width="464" height="24" rx="4" fill="{st_c}"/>')
        out.append(txt(px + 12, 154, st_t, size=10.8, fill="#ffffff", weight="800"))
        ly = 180
        for sl in st_lines:
            out.append(txt(px + 12, ly, sl, size=10.2, fill="#0f172a", weight="600"))
            ly += 18
        if idx < 4:
            out.append(f'<line x1="{px + 464}" y1="182" x2="{px + 494}" y2="182" stroke="{st_c}" stroke-width="2.6" marker-end="url(#arr-wifi)"/>')
        px += 496

    # ==================== LEFT COLUMN: PTT + INMP441 + CORE 0 ====================
    lx, ly, lw, lh = 60, 252, 770, 816
    out.append(draw_panel_box(
        lx, ly, lw, lh,
        "PHÂN HỆ THU ÂM I²S (PTT GPIO2 + INMP441 3.3V + CORE 0)",
        "16kHz • 3s • 96KB PSRAM", "#0284c7", "#0284c7",
    ))

    # PTT + INMP441 modules
    out.append(f'''<g>
    <rect x="{lx + 20}" y="{ly + 52}" width="340" height="150" fill="{PALETTE['comp_fill']}" stroke="{PALETTE['comp_stroke']}" stroke-width="2"/>
    {txt(lx + 28, ly + 46, "SW5  VOICE_PTT_BTN (GPIO2 INPUT_PULLUP)", size=10.8, fill="#000080", weight="800")}
    {txt(lx + 32, ly + 78, "• Trạng thái chờ: GPIO2 = HIGH (3.3V kéo nội)", size=10.2, fill="#334155")}
    {txt(lx + 32, ly + 100, "• Khi nhấn nút: GPIO2 = LOW (debounce 50ms)", size=10.2, fill="#dc2626", weight="700")}
    {txt(lx + 32, ly + 122, "• Gọi speakerStop() ngay lập tức để chống", size=10.2, fill="#0f172a", weight="600")}
    {txt(lx + 40, ly + 140, "lọt tiếng loa vào mic & tránh sụt dòng!", size=10.2, fill="#0f172a", weight="600")}
    {txt(lx + 32, ly + 164, "• Kích triggerVoiceListen() trên Core 0", size=10.2, fill="#0284c7", weight="700")}
    {txt(lx + 32, ly + 186, "• Phím thay thế: Web UI hoặc Serial 'R'/'r'", size=10, fill="#64748b")}

    <rect x="{lx + 380}" y="{ly + 52}" width="370" height="150" fill="{PALETTE['comp_fill']}" stroke="{PALETTE['comp_stroke']}" stroke-width="2"/>
    {txt(lx + 388, ly + 46, "U5  INMP441 MEMS I²S MIC (CHỈ 3.3V!)", size=10.8, fill="#000080", weight="800")}
    {txt(lx + 392, ly + 78, "• VDD = 3.3V (từ ESP32 3V3 — KHÔNG cấp 5V!)", size=10.2, fill="#7e22ce", weight="800")}
    {txt(lx + 392, ly + 100, "• GND & L/R nối GND → Kênh trái (SLOT_LEFT)", size=10.2, fill="#0f172a")}
    {txt(lx + 392, ly + 122, "• SCK (GPIO14) | WS (GPIO15) | SD (GPIO16)", size=10.2, fill="#006600", weight="700")}
    {txt(lx + 392, ly + 144, "• I2S_MODE_STD, 16kHz, 32-bit Mono Left", size=10.2, fill="#334155")}
    {txt(lx + 392, ly + 166, "• Dịch bit >> 16 × VOICE_MIC_GAIN (2)", size=10.2, fill="#334155")}
    {txt(lx + 392, ly + 188, "• DC-Blocker (α=0.985, fc≈35Hz), skip 200 mẫu", size=10, fill="#475569")}
  </g>''')

    # Logic Probes
    out.append(draw_logic_probe(lx + 20, ly + 216, "GPIO2 PTT", "0", "LOW", 136))
    out.append(draw_logic_probe(lx + 168, ly + 216, "G14 SCK", "CLK", "PWM", 136))
    out.append(draw_logic_probe(lx + 316, ly + 216, "G15 WS 16k", "CLK", "PWM", 136))
    out.append(draw_logic_probe(lx + 464, ly + 216, "G16 SD", "DATA", "HIGH", 136))
    out.append(draw_logic_probe(lx + 612, ly + 216, "PSRAM 96K", "ON", "HIGH", 138))

    # Core 0 Processing Box
    out.append(f'''<g>
    <rect x="{lx + 20}" y="{ly + 254}" width="730" height="234" rx="5" fill="#f0f9ff" stroke="#0369a1" stroke-width="1.8"/>
    <rect x="{lx + 20}" y="{ly + 254}" width="730" height="26" rx="4" fill="#0369a1"/>
    {txt(lx + 32, ly + 272, "XỬ LÝ TRÊN CORE 0 — VoiceTaskCore0 (Stack 10240 bytes, Priority 1)", size=11, fill="#ffffff", weight="800")}
    {txt(lx + 34, ly + 302, "1. Kiểm tra WiFi.status() == WL_CONNECTED (nếu mất STA → hủy thu âm, báo log).", size=10.5, fill="#0f172a")}
    {txt(lx + 34, ly + 324, "2. Cấp phát động 96,000 bytes trên OPI PSRAM: ps_malloc(96000) (fallback malloc()).", size=10.5, fill="#0f172a", weight="700")}
    {txt(lx + 34, ly + 346, "   → Giữ trống ~150-200KB SRAM nội để Wi-Fi & WebServer :80 không bao giờ treo/crash.", size=10.2, fill="#475569")}
    {txt(lx + 34, ly + 368, "3. Thu đủ 48,000 mẫu (3 giây @ 16kHz), đọc từng block 256 mẫu int32_t từ DMA I2S.", size=10.5, fill="#0f172a")}
    {txt(lx + 34, ly + 390, "4. Lọc DC-Blocker: y[n] = x[n] - x[n-1] + 0.985*y[n-1], bỏ 200 mẫu đầu tránh tiếng 'bụp'.", size=10.5, fill="#0f172a")}
    {txt(lx + 34, ly + 412, "5. Kiểm tra VAD nội bộ: nếu peak < VOICE_MIN_SPEECH_PEAK (180) → hủy gửi, free() ngay.", size=10.5, fill="#b45309", weight="700")}
    {txt(lx + 34, ly + 434, "6. HTTP POST http://172.20.10.2:5000/recognize (connect 2.5s, timeout 8s, octet-stream).", size=10.5, fill="#0369a1", weight="700")}
    {txt(lx + 34, ly + 456, "7. Gọi free(pcmBuffer) NGAY sau HTTP POST; parse 'COMMAND:text' → đặt voicePendingReq.", size=10.5, fill="#15803d", weight="700")}
    {txt(lx + 34, ly + 478, "8. Core 1 loop() gọi checkVoicePendingReq() đọc voicePendingReq & thực thi motor!", size=10.5, fill="#0f172a")}
  </g>''')

    # I2S Bus Logic Analyzer Scope
    i2s_traces = [
        {
            "label": "GPIO14 I2S_SCK (Bit Clock)",
            "color": "#facc15",
            "scale": "64×fs = 1.024 MHz",
            "points": [(i * 0.04, 0.85 if i % 2 == 0 else 0.15) for i in range(26)],
        },
        {
            "label": "GPIO15 I2S_WS (Word Select 16kHz)",
            "color": "#22d3ee",
            "scale": "LOW=Left(Mic) | HIGH=Right",
            "points": [(0.0, 0.15), (0.48, 0.15), (0.48, 0.85), (0.96, 0.85), (0.96, 0.15), (1.0, 0.15)],
        },
        {
            "label": "GPIO16 I2S_SD (32-bit PCM Data Left)",
            "color": "#4ade80",
            "scale": "Active in Left Slot (L/R=GND)",
            "points": [
                (0.0, 0.2), (0.06, 0.85), (0.12, 0.2), (0.18, 0.85), (0.24, 0.85),
                (0.30, 0.2), (0.36, 0.85), (0.44, 0.2), (0.48, 0.2), (0.96, 0.2), (1.0, 0.2),
            ],
        },
    ]
    out.append(draw_oscilloscope(
        lx + 20, ly + 502, 730, 298,
        "LOGIC ANALYZER — GIAO THỨC I²S THU ÂM INMP441 (I2S_STD_SLOT_LEFT)",
        i2s_traces,
        markers=[(0.0, "LEFT SLOT (ACTIVE)", "#4ade80"), (0.48, "RIGHT SLOT (HI-Z)", "#94a3b8")],
        footer_note="Chân L/R nối GND → Dữ liệu 24-bit hợp lệ xuất hiện trong nửa chu kỳ WS=LOW (kênh trái)",
    ))

    # ==================== CENTER COLUMN: WI-FI, FLASK & WEB DASHBOARD ====================
    cx, cy, cw, ch = 855, 252, 890, 816
    out.append(draw_panel_box(
        cx, cy, cw, ch,
        "WI-FI AP+STA, PYTHON FLASK NLP (:5000) & WEB DASHBOARD (:80)",
        "STA: 172.20.10.3 | AP: 192.168.4.1", "#4f46e5", "#4f46e5",
    ))

    # Network Topology Box
    out.append(f'''<g>
    <rect x="{cx + 20}" y="{cy + 50}" width="850" height="122" rx="5" fill="#eef2ff" stroke="#4f46e5" stroke-width="1.8"/>
    {txt(cx + 34, cy + 72, "CẤU HÌNH MẠNG KÉP WIFI_AP_STA (config.h & web_server.cpp):", size=11, fill="#312e81", weight="800")}
    {txt(cx + 34, cy + 94, "• SoftAP Dự Phòng: SSID 'FORD-WINDOW-DEBUG' | IP http://192.168.4.1 (Mask 255.255.255.0)", size=10.3, fill="#0f172a", weight="600")}
    {txt(cx + 34, cy + 114, "• iPhone Hotspot STA: Static IP 172.20.10.3 | GW/DNS 172.20.10.1 | Subnet /28 (255.255.255.240)", size=10.3, fill="#0f172a", weight="600")}
    {txt(cx + 34, cy + 134, "• Laptop Flask Server: http://172.20.10.2:5000 (GET /ping → PONG | POST /recognize → COMMAND:text)", size=10.3, fill="#3730a3", weight="700")}
    {txt(cx + 34, cy + 154, "• Cảnh báo hệ thống: checkWiFiStatus() tự động kiểm tra lại kết nối và ping Flask định kỳ.", size=10, fill="#475569")}
  </g>''')

    # Flask Processing & 8-Command NLP Table
    out.append(f'''<g>
    <rect x="{cx + 20}" y="{cy + 186}" width="850" height="394" rx="5" fill="#ffffff" stroke="#6366f1" stroke-width="1.8"/>
    <rect x="{cx + 20}" y="{cy + 186}" width="850" height="26" rx="4" fill="#4f46e5"/>
    {txt(cx + 32, cy + 204, "PYTHON FLASK SERVER (server_voice.py) — GOOGLE STT & BỘ KHỚP NLP 2 LỚP", size=10.8, fill="#ffffff", weight="800")}
    {txt(cx + 34, cy + 232, "1. Audio Pipeline (recognizer.py): Kiểm tra ≥8000B → lưu last_voice.wav → skip nếu peak<45 →", size=10.2, fill="#0f172a", weight="600")}
    {txt(cx + 50, cy + 250, "Digital AGC (300 < peak < 12000, tối đa 3.5x) → đệm 400ms im lặng → Google STT (vi-VN, 10s).", size=10.2, fill="#0f172a", weight="600")}
    {txt(cx + 34, cy + 272, "2. NLP 2 Lớp (normalizer.py + matcher.py): Chuẩn hóa NFC + sửa lỗi đồng âm → Khóa hướng Word-Boundary", size=10.2, fill="#0f172a", weight="600")}
    {txt(cx + 50, cy + 290, "(chống nhầm 'hạ' trong 'hạng') → Fuzzy SequenceMatcher (ngưỡng SIMILARITY_THRESHOLD = 0.72).", size=10.2, fill="#0f172a", weight="600")}
    <line x1="{cx + 32}" y1="{cy + 302}" x2="{cx + 858}" y2="{cy + 302}" stroke="#e0e7ff"/>

    <g font-size="10.2" fill="#0f172a">
      <text x="{cx + 34}" y="{cy + 322}" font-weight="800" fill="#312e81">Mã lệnh trả về</text>
      <text x="{cx + 186}" y="{cy + 322}" font-weight="800" fill="#312e81">Câu nói tiếng Việt mẫu</text>
      <text x="{cx + 500}" y="{cy + 322}" font-weight="800" fill="#312e81">Hành vi trên Core 1 &amp; Thời gian</text>

      <text x="{cx + 34}" y="{cy + 346}" font-weight="700" fill="#15803d">AUTO_UP</text>
      <text x="{cx + 186}" y="{cy + 346}">"nâng kính", "nâng hết kính", "đóng kính"</text>
      <text x="{cx + 500}" y="{cy + 346}">MODE_AUTO lên LIMIT_TOP (cần CAL + Anti-Pinch)</text>

      <text x="{cx + 34}" y="{cy + 370}" font-weight="700" fill="#1d4ed8">AUTO_DOWN</text>
      <text x="{cx + 186}" y="{cy + 370}">"hạ kính", "hạ hết kính", "mở kính"</text>
      <text x="{cx + 500}" y="{cy + 370}">MODE_AUTO xuống LIMIT_BOTTOM</text>

      <text x="{cx + 34}" y="{cy + 394}" font-weight="700" fill="#15803d">UP_HALF</text>
      <text x="{cx + 186}" y="{cy + 394}">"nâng một nửa", "lên 1/2 kính"</text>
      <text x="{cx + 500}" y="{cy + 394}">MODE_TIMED_STEP UP (timeUp/2 ≈ 2600ms)</text>

      <text x="{cx + 34}" y="{cy + 418}" font-weight="700" fill="#15803d">UP_THIRD</text>
      <text x="{cx + 186}" y="{cy + 418}">"nâng một phần ba", "đóng 1/3"</text>
      <text x="{cx + 500}" y="{cy + 418}">MODE_TIMED_STEP UP (timeUp/3 ≈ 1733ms)</text>

      <text x="{cx + 34}" y="{cy + 442}" font-weight="700" fill="#15803d">UP_TWO_THIRDS</text>
      <text x="{cx + 186}" y="{cy + 442}">"nâng hai phần ba", "lên 2/3"</text>
      <text x="{cx + 500}" y="{cy + 442}">MODE_TIMED_STEP UP (2*timeUp/3 ≈ 3466ms)</text>

      <text x="{cx + 34}" y="{cy + 466}" font-weight="700" fill="#1d4ed8">DOWN_HALF</text>
      <text x="{cx + 186}" y="{cy + 466}">"hạ một nửa", "mở 1/2 kính"</text>
      <text x="{cx + 500}" y="{cy + 466}">MODE_TIMED_STEP DOWN (timeDown/2 ≈ 2400ms)</text>

      <text x="{cx + 34}" y="{cy + 490}" font-weight="700" fill="#1d4ed8">DOWN_THIRD</text>
      <text x="{cx + 186}" y="{cy + 490}">"hạ một phần ba", "hé kính", "mở 1/3"</text>
      <text x="{cx + 500}" y="{cy + 490}">MODE_TIMED_STEP DOWN (timeDown/3 ≈ 1600ms)</text>

      <text x="{cx + 34}" y="{cy + 514}" font-weight="700" fill="#1d4ed8">DOWN_TWO_THIRDS</text>
      <text x="{cx + 186}" y="{cy + 514}">"hạ hai phần ba", "xuống 2/3"</text>
      <text x="{cx + 500}" y="{cy + 514}">MODE_TIMED_STEP DOWN (2*timeDown/3 ≈ 3200ms)</text>
    </g>

    <rect x="{cx + 32}" y="{cy + 528}" width="826" height="42" rx="4" fill="#fef2f2" stroke="#fca5a5"/>
    {txt(cx + 42, cy + 545, "⚠ LƯU Ý LỆNH DỪNG (STOP): IGNORE_KEYWORDS ('dừng', 'ngừng', 'ngưng', 'stop', 'thôi', 'đứng lại') → trả về UNKNOWN.", size=10, fill="#991b1b", weight="700")}
    {txt(cx + 42, cy + 562, "   VOICE_REQ_STOP có trong types.h nhưng không xử lý trong checkVoicePendingReq() — Dừng khẩn cấp dùng công tắc / limit / anti-pinch.", size=9.8, fill="#7f1d1d")}
  </g>''')

    # Web Dashboard Endpoints Box
    out.append(f'''<g>
    <rect x="{cx + 20}" y="{cy + 594}" width="850" height="206" rx="5" fill="#f8fafc" stroke="#334155" stroke-width="1.8"/>
    <rect x="{cx + 20}" y="{cy + 594}" width="850" height="26" rx="4" fill="#1e293b"/>
    {txt(cx + 32, cy + 612, "WEB DASHBOARD REALTIME (Port 80 — http://172.20.10.3 hoặc http://192.168.4.1)", size=10.8, fill="#ffffff", weight="800")}
    {txt(cx + 34, cy + 640, "• GET /                : Giao diện HTML Dashboard (Adaptive Polling: 250ms khi chạy/CAL/Timing, 1000ms khi nghỉ)", size=10.2, fill="#0f172a", weight="600")}
    {txt(cx + 34, cy + 662, "• GET /api/status      : JSON trạng thái motor, ADC GPIO1/GPIO10, baseline, time_up/down, Wi-Fi + 20 dòng log", size=10.2, fill="#0f172a")}
    {txt(cx + 34, cy + 684, "• GET /api/logs        : Toàn bộ Ring Buffer (tối đa 90 dòng × 148 ký tự đồng bộ portMUX_TYPE giữa 2 Core)", size=10.2, fill="#0f172a")}
    {txt(cx + 34, cy + 706, "• POST /api/voice/record : Kích hoạt Core 0 thu âm 3 giây từ trình duyệt điện thoại / laptop", size=10.2, fill="#0369a1", weight="700")}
    {txt(cx + 34, cy + 728, "• /api/cal/start | abort : Bắt đầu hoặc hủy hiệu chuẩn CAL Baseline từ xa (giữ baseline cũ nếu hủy)", size=10.2, fill="#b45309", weight="700")}
    {txt(cx + 34, cy + 750, "• /api/timing/measure_up | measure_down | abort : Tự động đo thời gian nâng/hạ toàn phần", size=10.2, fill="#0891b2", weight="700")}
    {txt(cx + 34, cy + 772, "• POST /api/speaker/test?type=up|down|pinch : Phát thử ngay 3 đoạn thoại tiếng Việt ra loa MAX98357A", size=10.2, fill="#15803d", weight="700")}
    {txt(cx + 34, cy + 792, "* handleWebClient() chạy trong loop() Core 1 ngay cả khi motor đang vận hành.", size=9.8, fill="#64748b")}
  </g>''')

    # ==================== RIGHT COLUMN: CORE 1 + MAX98357A + SPEAKER ====================
    rx, ry, rw, rh = 1770, 252, 770, 816
    out.append(draw_panel_box(
        rx, ry, rw, rh,
        "THỰC THI CORE 1 & LOA I²S MAX98357A (CHỐNG SỤT ÁP)",
        "Voice-Only • Vol 75%", "#15803d", "#15803d",
    ))

    # Core 1 & MAX98357A boxes
    out.append(f'''<g>
    <rect x="{rx + 20}" y="{ry + 52}" width="730" height="170" rx="5" fill="#f0fdf4" stroke="#16a34a" stroke-width="1.8"/>
    <rect x="{rx + 20}" y="{ry + 52}" width="730" height="24" rx="4" fill="#16a34a"/>
    {txt(rx + 32, ry + 69, "CORE 1 — checkVoicePendingReq() & Cờ isVoiceDriven", size=10.8, fill="#ffffff", weight="800")}
    {txt(rx + 34, ry + 98, "• Mọi lệnh UP (AUTO_UP, UP_HALF, UP_THIRD, UP_TWO_THIRDS) đều khóa nếu !baselineValid.", size=10.2, fill="#dc2626", weight="700")}
    {txt(rx + 34, ry + 120, "• Gọi motorRun(up, MODE_AUTO, true) hoặc motorRunTimed(up, ms, true) → đặt isVoiceDriven = true", size=10.2, fill="#0f172a", weight="700")}
    {txt(rx + 34, ry + 142, "  SAU motorStop() để không bị xóa cờ trước khi bắt đầu hành trình.", size=10.2, fill="#334155")}
    {txt(rx + 34, ry + 164, "• Đi qua đầy đủ bảo vệ: limitsConflict(), LIMIT_TOP/BOT, MAX_RUN_MS=8000ms, Anti-Pinch +20mV.", size=10.2, fill="#0f172a")}
    {txt(rx + 34, ry + 186, "• Khi hoàn tất / chạm biên / hết timed step / xong đảo 1s → motorStop() → notifyWindow*().", size=10.2, fill="#15803d", weight="700")}
    {txt(rx + 34, ry + 208, "• Với SPEAKER_FEEDBACK_VOICE_ONLY = true: chỉ phát loa khi byVoice == true (thao tác tay im lặng).", size=10.2, fill="#475569")}

    <rect x="{rx + 20}" y="{ry + 244}" width="730" height="234" fill="{PALETTE['comp_fill']}" stroke="{PALETTE['comp_stroke']}" stroke-width="2"/>
    {txt(rx + 30, ry + 237, "U6  MAX98357A_I2S_AMP (5V) → LS1 LOA 4Ω 3W (speaker_control.cpp)", size=11, fill="#000080", weight="800")}
    {txt(rx + 34, ry + 266, "• Giao tiếp I²S: BCLK=GPIO17 | LRC=GPIO18 | DIN=GPIO21 | VIN=5V (LM2596) | SD & GAIN=NC", size=10.3, fill="#0f172a", weight="700")}
    {txt(rx + 34, ry + 288, "• SpeakerTask (Stack 6144, tskNO_AFFINITY): Đọc mảng PCM16 16kHz nhúng trong Flash PROGMEM", size=10.3, fill="#0f172a")}
    {txt(rx + 34, ry + 310, "  (audio_data.cpp sinh bởi generate_audio.py dùng Google TTS + miniaudio).", size=10, fill="#475569")}
    {txt(rx + 34, ry + 332, "• Nhân đôi mẫu Mono → Stereo (L=R) × SPEAKER_VOLUME (0.75f → tiết kiệm ~40% dòng đỉnh).", size=10.3, fill="#1d4ed8", weight="700")}
    {txt(rx + 34, ry + 354, "• Xả 64 mẫu 0 cuối clip để triệt tiếng 'pop/click' khi kết thúc phát.", size=10.2, fill="#334155")}
    <rect x="{rx + 34}" y="{ry + 368}" width="700" height="98" rx="4" fill="#fffdf0" stroke="#d4c788"/>
    {txt(rx + 46, ry + 388, "3 ĐOẠN THOẠI PHẢN HỒI TIẾNG VIỆT (OFFLINE PROGMEM — KHÔNG PHỤ THUỘC WI-FI):", size=10.2, fill="#800000", weight="800")}
    {txt(rx + 46, ry + 410, "1. SOUND_UP_DONE    (Phím 'S' / Web ?type=up)    → \"Đã nâng kính\"", size=10.3, fill="#15803d", weight="700")}
    {txt(rx + 46, ry + 432, "2. SOUND_DOWN_DONE  (Phím 'D' / Web ?type=down)  → \"Đã hạ kính\"", size=10.3, fill="#1d4ed8", weight="700")}
    {txt(rx + 46, ry + 454, "3. SOUND_ANTI_PINCH (Phím 'A' / Web ?type=pinch) → \"Kẹt kính, đã hạ kính\"", size=10.3, fill="#dc2626", weight="700")}
  </g>''')

    # Anti-Brownout Sequence Oscilloscope
    spk_traces = [
        {
            "label": "GPIO2 PTT_BTN (Nhấn = LOW)",
            "color": "#facc15",
            "scale": "LOW ngắt loa ngay",
            "points": [(0.0, 0.85), (0.05, 0.85), (0.05, 0.15), (0.12, 0.15), (0.12, 0.85), (1.0, 0.85)],
        },
        {
            "label": "INMP441 + Wi-Fi POST (Core 0)",
            "color": "#22d3ee",
            "scale": "3s Thu âm + /recognize",
            "points": [(0.0, 0.1), (0.06, 0.1), (0.06, 0.85), (0.38, 0.85), (0.38, 0.1), (1.0, 0.1)],
        },
        {
            "label": "BTS7960 Motor PWM (Core 1)",
            "color": "#e879f9",
            "scale": "Chạy 1/2 kính (2600ms)",
            "points": [(0.0, 0.1), (0.40, 0.1), (0.40, 0.85), (0.74, 0.85), (0.74, 0.1), (1.0, 0.1)],
        },
        {
            "label": "GPIO21 MAX98357A Speaker",
            "color": "#4ade80",
            "scale": "Phát CHỈ SAU khi motor dừng",
            "points": [
                (0.0, 0.5), (0.76, 0.5), (0.77, 0.9), (0.79, 0.15), (0.81, 0.88),
                (0.83, 0.15), (0.85, 0.9), (0.87, 0.2), (0.89, 0.85), (0.91, 0.2),
                (0.93, 0.5), (1.0, 0.5),
            ],
        },
    ]
    out.append(draw_oscilloscope(
        rx + 20, ry + 496, 730, 304,
        "OSC_AUDIO — TRÌNH TỰ CHỐNG NHIỄU MIC & CHỐNG SỤT ÁP NGUỒN (ANTI-BROWNOUT)",
        spk_traces,
        markers=[
            (0.05, "PTT: MUTE SPK", "#facc15"),
            (0.40, "MOTOR RUN", "#e879f9"),
            (0.74, "MOTOR STOP", "#ffffff", "end"),
            (0.76, "PLAY VOICE", "#4ade80", "start"),
        ],
        footer_note="Không phát loa khi đang thu mic (isVoiceRecording) và không phát khi motor đang kéo dòng lớn!",
    ))

    # ==================== BOTTOM ROW: VIRTUAL TERMINALS (ESP32 + FLASK) ====================
    out.append(draw_virtual_terminal(
        60, 1084, 1220, 412,
        "VTERM_VOICE — ESP32-S3 UART0 (LUỒNG GIỌNG NÓI → MOTOR → LOA)",
        [
            ("#fbbf24", "[110s] [VOICE PTT] Nut nhan vat ly (GPIO2) kich hoat -> Bat dau thu am giong noi!"),
            ("#38bdf8", "[110s] [VOICE] Bat dau thu am 3 giay... Hay noi: het, 1/2, 1/3 hoac 2/3 kinh..."),
            ("#4ade80", "[114s] [VOICE] Google nghe: \"nâng một nửa kính (100%)\" -> LENH: UP_HALF"),
            ("#4ade80", "[114s] [VOICE -> MOTOR] NANG 1/2 KINH (2600ms) kich hoat!"),
            ("#e2e8f0", "[114s] [MOTOR] NANG KINH (UP) started | isVoiceDriven=true | MODE_TIMED_STEP"),
            ("#4ade80", "[117s] [TIMED STEP] Hoan tat buoc thoi gian (2600ms). DUNG MOTOR."),
            ("#c084fc", "[117s] [SPEAKER] Hoan tat nang kinh -> Phat tieng: \"Da nang kinh\""),
            ("#94a3b8", "--- Truong hop noi nham cau co tu khoa dung ('dung lai') ---"),
            ("#f87171", "[130s] [VOICE] Google nghe: \"dung lai (ngoai luong)\" -> LENH: UNKNOWN"),
        ],
    ))

    out.append(draw_virtual_terminal(
        1305, 1084, 1235, 412,
        "FLASK_CONSOLE — LAPTOP PYTHON VOICE SERVER (172.20.10.2:5000)",
        [
            ("#38bdf8", "FORD TERRITORY VOICE CONTROL SERVER (FLASK) | Listening http://0.0.0.0:5000"),
            ("#4ade80", "[PING] ESP32 da ket noi tu: http://172.20.10.3 | Dashboard: http://172.20.10.3"),
            ("#e2e8f0", "[AUDIO] Nhan 96000 bytes tu ESP32"),
            ("#e2e8f0", "[AUDIO] Tin hieu: Peak=6420, RMS=1185.4 | Da ghi file am thanh: last_voice.wav"),
            ("#fbbf24", "[GOOGLE] Dang gui Google Speech Recognition (vi-VN)... (AGC boost 2.8x + 400ms pad)"),
            ("#4ade80", "[NLP MATCH] \"nâng một nửa kính\" ==> [UP_HALF] | Do tuong dong: 100.0% (Khop lenh NANG 1/2 KINH)"),
            ("#4ade80", "[RESULT] LENH XAC NHAN: ===> [ UP_HALF ]"),
            ("#94a3b8", "--- Kiem thu tu khoa bo qua (IGNORE_KEYWORDS) ---"),
            ("#f87171", "[NLP IGNORE] Bo qua cau tro chuyen: \"dừng lại\" (Bo qua lenh dung ('dừng')) -> [ UNKNOWN ]"),
        ],
    ))

    # Bottom Summary & Title Block
    out.append(f'''<g>
    <rect x="64" y="1520" width="1845" height="148" fill="#ffffff" stroke="#1e293b" stroke-width="1.8"/>
    <rect x="64" y="1520" width="1845" height="24" fill="#1e293b"/>
    {txt(76, 1537, "TỔNG HỢP THAM SỐ GIỌNG NÓI, WI-FI & ÂM THANH LOA (CONFIG.H & VOICE-PROCESSING-SERVER/CONFIG.PY)", size=11.8, fill="#ffffff", weight="800")}
    <g font-size="11" fill="#0f172a">
      <text x="76" y="1564"><tspan font-weight="800" fill="#0284c7">I²S Mic (INMP441)</tspan>: GPIO14 (SCK), GPIO15 (WS), GPIO16 (SD), 3.3V, L/R=GND, 16kHz 32b Mono Left</text>
      <text x="76" y="1584"><tspan font-weight="800" fill="#0284c7">Buffer &amp; Xử lý Mic</tspan>: 3s = 48,000 mẫu = 96,000 B trên 8MB PSRAM | Gain=2 | DC-Blocker 0.985 | VAD≥180</text>
      <text x="76" y="1604"><tspan font-weight="800" fill="#4f46e5">Wi-Fi Dual Mode</tspan>: SoftAP FORD-WINDOW-DEBUG (192.168.4.1) + STA iPhone Hotspot (172.20.10.3/28)</text>
      <text x="76" y="1624"><tspan font-weight="800" fill="#4f46e5">Python Flask Server</tspan>: 172.20.10.2:5000 | MIN=8000B | peak&lt;45 skip | AGC max 3.5x | STT vi-VN | NLP ≥0.72</text>
      <text x="76" y="1644"><tspan font-weight="800" fill="#15803d">I²S Amp (MAX98357A)</tspan>: GPIO17 (BCLK), GPIO18 (LRC), GPIO21 (DIN), VIN=5V, 16kHz Stereo L=R, Loa 4Ω 3W</text>
      <text x="76" y="1662"><tspan font-weight="800" fill="#15803d">Chế độ phát loa</tspan>: SPEAKER_FEEDBACK_VOICE_ONLY = true | SPEAKER_VOLUME = 0.75f | Tắt khi bấm PTT</text>

      <line x1="1030" y1="1544" x2="1030" y2="1668" stroke="#cbd5e1"/>
      <text x="1046" y="1564"><tspan font-weight="800" fill="#b45309">Giới hạn mô phỏng Proteus 8 thực tế</tspan>:</text>
      <text x="1046" y="1584">• Proteus 8 không có model VSM cho ESP32-S3 Xtensa LX7, Wi-Fi, I2S INMP441 &amp; MAX98357A.</text>
      <text x="1046" y="1604">• Sơ đồ mô phỏng thể hiện đầy đủ giao tiếp phần cứng, dạng sóng I²S, luồng gói HTTP &amp; trình tự</text>
      <text x="1046" y="1624">  chống sụt áp để kiểm chứng mạch nguyên lý và đồng bộ hoàn toàn với mã nguồn ESP32-S3 + Python.</text>
      <text x="1046" y="1644">• Các khối nguồn, cầu chia áp, công tắc, cảm biến dòng ACS712 và motor 12V có thể chạy kiểm thử</text>
      <text x="1046" y="1662">  điện áp / dòng tải trực tiếp trên Proteus VSM.</text>
    </g>
  </g>''')

    out.append(draw_title_block(
        "STATE 8 — VOICE AI, WI-FI/FLASK & MAX98357A",
        "FT-WIN-PROT-SIM-05",
        "5 OF 5",
    ))
    out.append(svg_footer())
    return "\n".join(out)
