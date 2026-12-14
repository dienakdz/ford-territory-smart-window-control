"""
Sheet 1 Generator: Master Proteus 8 ISIS Simulation Schematic (REV 2.1).

Includes all verified hardware blocks (-F1 fuse, -S1 key switch, LM2596 5V buck,
ACS712 + R1=10 Ohm / R2=20 Ohm divider, ESP32-S3 N16R8, 4-mode switch, limits,
PTT, INMP441, BTS7960, Motor 12V, MAX98357A, 4 Ohm 3W speaker, Wi-Fi/Flask)
plus Proteus 8 Virtual Instruments (Oscilloscope, Virtual Terminal, Voltmeters,
Ammeter, and Logic Probes).
"""

from proteus_svg_lib import (
    PALETTE,
    draw_ammeter,
    draw_logic_probe,
    draw_oscilloscope,
    draw_title_block,
    draw_virtual_terminal,
    draw_voltmeter,
    gnd_symbol,
    junction_dot,
    svg_footer,
    svg_header,
    txt,
)


def build_master_sheet() -> str:
    """Return complete SVG string for Sheet 1 (Master Proteus 8 Simulation)."""
    out: list[str] = [svg_header("Ford Territory Smart Window - Proteus 8 Master Simulation Schematic")]

    # ==================== COMMON GND BUSES ====================
    out.append(f'<g stroke="{PALETTE["gnd"]}" stroke-width="3" fill="none" stroke-linejoin="round" stroke-linecap="round">')
    # Top GND rail & left vertical spine & bottom bus & right return
    out.append('  <path d="M 65 150 L 65 72 L 1790 72"/>')
    out.append('  <path d="M 65 150 L 65 1482 L 2480 1482 L 2480 915 L 1940 915"/>')
    # B1(-) -> x=65
    out.append('  <line x1="90" y1="150" x2="65" y2="150"/>')
    # LM2596 IN- and OUT- to top GND rail
    out.append('  <line x1="795" y1="112" x2="795" y2="72"/>')
    out.append('  <line x1="865" y1="112" x2="865" y2="72"/>')
    # ACS712 GND to top GND rail (hop over +5V y=165)
    out.append('  <path d="M 1790 212 L 1790 173 A 8 8 0 0 1 1790 157 L 1790 72"/>')
    # Left peripherals GND taps (hop over +3.3V spine x=115)
    out.append('  <path d="M 205 580 L 123 580 A 8 8 0 0 0 107 580 L 65 580"/>')
    out.append('  <path d="M 205 675 L 123 675 A 8 8 0 0 0 107 675 L 65 675"/>')
    out.append('  <path d="M 205 810 L 123 810 A 8 8 0 0 0 107 810 L 65 810"/>')
    out.append('  <path d="M 205 945 L 123 945 A 8 8 0 0 0 107 945 L 65 945"/>')
    # INMP441 GND & L/R tied at x=165 -> hop x=115 -> x=65
    out.append('  <path d="M 205 1215 L 165 1215 L 165 1275 L 205 1275"/>')
    out.append('  <path d="M 165 1245 L 123 1245 A 8 8 0 0 0 107 1245 L 65 1245"/>')
    # U1 ESP32 GND & U6 MAX98357A GND to bottom GND bus
    out.append('  <line x1="1140" y1="1240" x2="1140" y2="1482"/>')
    out.append('  <line x1="1850" y1="1310" x2="1850" y2="1482"/>')
    # BTS7960 B- & GND to return bus
    out.append('  <line x1="1940" y1="885" x2="1940" y2="915"/>')
    out.append('  <line x1="2020" y1="885" x2="2020" y2="915"/>')
    out.append("</g>")

    for jx, jy in [
        (65, 150), (795, 72), (865, 72), (65, 580), (65, 675), (65, 810),
        (65, 945), (65, 1245), (165, 1245), (1140, 1482), (1850, 1482), (2020, 915),
    ]:
        out.append(junction_dot(jx, jy, PALETTE["gnd"]))

    for gx in (65, 1140, 1850):
        out.append(gnd_symbol(gx, 1482))
    out.append(txt(150, 1471, "NET: GND (COMMON GROUND BUS)", size=12, fill=PALETTE["gnd"], weight="700"))

    # ==================== +12V POWER RAIL ====================
    out.append(f'<g stroke="{PALETTE["pwr_12v"]}" stroke-width="3.5" fill="none" stroke-linejoin="round" stroke-linecap="round">')
    out.append('  <line x1="235" y1="222" x2="268" y2="222"/>')  # B1(+) -> F1
    out.append('  <line x1="352" y1="222" x2="386" y2="222"/>')  # F1 -> SW1
    out.append('  <line x1="522" y1="222" x2="556" y2="222"/>')  # SW1 -> Split
    out.append('  <path d="M 556 222 L 556 148 L 605 148"/>')   # Branch 1 -> LM2596 IN+
    out.append('  <path d="M 556 222 L 556 295 L 1620 295"/>')  # Branch 2 -> ACS712 IP+
    out.append('  <path d="M 1870 295 L 1940 295 L 1940 560"/>') # ACS712 IP- -> BTS7960 B+
    out.append("</g>")
    out.append(junction_dot(556, 222, PALETTE["pwr_12v"], 5))
    out.append(txt(251, 211, "W01", size=10.5, fill="#990000", weight="800", anchor="middle"))
    out.append(txt(369, 211, "W01A", size=10.5, fill="#990000", weight="800", anchor="middle"))
    out.append(txt(550, 139, "+12V_SW", size=11, fill="#990000", weight="700", anchor="end"))
    out.append(txt(1210, 284, "NET: +12V_SW (Cấp nguồn động lực qua ACS712 trước cầu H)", size=11.5, fill="#990000", weight="700", anchor="middle"))
    out.append(txt(1930, 420, "NET: +12V_MOT", size=11.5, fill="#990000", weight="700", anchor="end"))

    # ==================== +5V LOGIC RAIL ====================
    out.append(f'<g stroke="{PALETTE["pwr_5v"]}" stroke-width="3" fill="none" stroke-linejoin="round" stroke-linecap="round">')
    out.append('  <line x1="895" y1="165" x2="2440" y2="165"/>')
    out.append('  <path d="M 1140 165 L 1140 287 A 8 8 0 0 1 1140 303 L 1140 394 A 8 8 0 0 1 1140 410 L 1140 450"/>')
    out.append('  <line x1="1845" y1="165" x2="1845" y2="212"/>')
    out.append('  <line x1="2020" y1="165" x2="2020" y2="560"/>')
    out.append('  <path d="M 2440 165 L 2440 907 A 8 8 0 0 1 2440 923 L 2440 1348 L 1980 1348 L 1980 1310"/>')
    out.append("</g>")
    for jx in (1140, 1845, 2020):
        out.append(junction_dot(jx, 165, PALETTE["pwr_5v"]))
    out.append(txt(1380, 154, "NET: +5V_LOGIC (Từ LM2596 OUT+ → ESP32 5V, ACS712 VCC, BTS7960 VCC, MAX98357A VIN)", size=11.5, fill="#b43d00", weight="700", anchor="middle"))

    # ==================== +3.3V ESP32 LDO RAIL ====================
    out.append(f'<g stroke="{PALETTE["pwr_3v3"]}" stroke-width="2.6" fill="none" stroke-linejoin="round" stroke-linecap="round">')
    out.append('  <path d="M 1070 450 L 1070 402 L 115 402 L 115 1155 L 205 1155"/>')
    out.append('  <line x1="115" y1="490" x2="205" y2="490"/>')
    out.append("</g>")
    out.append(junction_dot(115, 490, PALETTE["pwr_3v3"]))
    out.append(txt(560, 392, "NET: +3V3_ESP32 (Từ chân 3V3 của ESP32 → INMP441 VDD & tham chiếu SW2)", size=11, fill="#6b21a8", weight="700", anchor="middle"))

    # ==================== TOP COMPONENTS ====================
    # B1: 12V Battery
    out.append(f'''<g>
    <rect x="90" y="112" width="145" height="150" fill="{PALETTE['comp_fill']}" stroke="{PALETTE['comp_stroke']}" stroke-width="2.2"/>
    {txt(94, 104, "B1", size=14, fill="#800000", weight="800")}
    {txt(120, 104, "BATTERY 12V", size=12.5, fill="#000080", weight="700")}
    <line x1="130" y1="162" x2="195" y2="162" stroke="#800000" stroke-width="2.5"/>
    <line x1="146" y1="176" x2="179" y2="176" stroke="#800000" stroke-width="5"/>
    <line x1="130" y1="190" x2="195" y2="190" stroke="#800000" stroke-width="2.5"/>
    <line x1="146" y1="204" x2="179" y2="204" stroke="#800000" stroke-width="5"/>
    {txt(97, 155, "2: (-)", size=11, fill="#800000", weight="700")}
    {txt(228, 226, "1: (+)", size=11, fill="#800000", weight="700", anchor="end")}
    {txt(162, 248, "Ắc Quy 12V DC", size=10.5, fill="#475569", anchor="middle")}
  </g>''')

    # F1: Main Fuse
    out.append(f'''<g>
    <rect x="268" y="197" width="84" height="50" fill="{PALETTE['comp_fill']}" stroke="{PALETTE['comp_stroke']}" stroke-width="2.2"/>
    <rect x="286" y="211" width="48" height="22" fill="#fffdf0" stroke="#800000" stroke-width="1.8"/>
    <line x1="268" y1="222" x2="352" y2="222" stroke="#cc0000" stroke-width="2.4"/>
    {txt(272, 189, "F1", size=13.5, fill="#800000", weight="800")}
    {txt(296, 189, "FUSE", size=12, fill="#000080", weight="700")}
    {txt(310, 263, "Cầu chì tổng", size=10, fill="#475569", anchor="middle")}
  </g>''')

    # SW1: Ignition Key Switch
    out.append(f'''<g>
    <rect x="386" y="182" width="136" height="80" fill="{PALETTE['comp_fill']}" stroke="{PALETTE['comp_stroke']}" stroke-width="2.2"/>
    {txt(390, 174, "SW1", size=13.5, fill="#800000", weight="800")}
    {txt(426, 174, "KEY_SWITCH", size=12, fill="#000080", weight="700")}
    <line x1="386" y1="222" x2="420" y2="222" stroke="#800000" stroke-width="2.2"/>
    <circle cx="424" cy="222" r="3.5" fill="none" stroke="#800000" stroke-width="2"/>
    <line x1="427" y1="220" x2="480" y2="205" stroke="#800000" stroke-width="2.5"/>
    <circle cx="484" cy="222" r="3.5" fill="none" stroke="#800000" stroke-width="2"/>
    <line x1="487" y1="222" x2="522" y2="222" stroke="#800000" stroke-width="2.2"/>
    {txt(392, 214, "1", size=10.5, fill="#800000", weight="700")}
    {txt(515, 214, "2", size=10.5, fill="#800000", weight="700", anchor="end")}
    {txt(454, 251, "Khóa điện (ON)", size=10.5, fill="#15803d", weight="700", anchor="middle")}
  </g>''')

    # MOD1: LM2596 Buck
    out.append(f'''<g>
    <rect x="605" y="112" width="290" height="130" fill="{PALETTE['comp_fill']}" stroke="{PALETTE['comp_stroke']}" stroke-width="2.2"/>
    {txt(610, 104, "MOD1", size=13.5, fill="#800000", weight="800")}
    {txt(660, 104, "LM2596_BUCK_5V", size=12.5, fill="#000080", weight="700")}
    {txt(614, 153, "IN+ (1)", size=11.5, fill="#800000", weight="700")}
    {txt(795, 130, "IN-(2)", size=11, fill="#800000", weight="700", anchor="middle")}
    {txt(865, 130, "OUT-(4)", size=11, fill="#800000", weight="700", anchor="middle")}
    {txt(887, 169, "(3) OUT+ (~5V)", size=11.5, fill="#800000", weight="700", anchor="end")}
    <line x1="635" y1="184" x2="865" y2="184" stroke="#cbd5e1" stroke-dasharray="4,3"/>
    {txt(750, 206, "DC-DC STEP-DOWN 12V → 5V", size=11.5, fill="#000080", weight="700", anchor="middle")}
    {txt(750, 226, "Cấp nguồn ổn áp cho toàn khối VXL", size=10.5, fill="#475569", anchor="middle")}
  </g>''')

    # U3: ACS712
    out.append(f'''<g>
    <rect x="1620" y="212" width="250" height="146" fill="{PALETTE['comp_fill']}" stroke="{PALETTE['comp_stroke']}" stroke-width="2.2"/>
    {txt(1622, 204, "U3", size=13.5, fill="#800000", weight="800")}
    {txt(1650, 204, "ACS712_SENSOR", size=12.5, fill="#000080", weight="700")}
    {txt(1790, 230, "GND(3)", size=11, fill="#800000", weight="700", anchor="middle")}
    {txt(1845, 230, "VCC(1)", size=11, fill="#800000", weight="700", anchor="middle")}
    {txt(1628, 300, "IP+ (4)", size=12, fill="#800000", weight="700")}
    {txt(1862, 300, "(5) IP-", size=12, fill="#800000", weight="700", anchor="end")}
    {txt(1745, 266, "HALL CURRENT SENSOR", size=11.5, fill="#000080", weight="700", anchor="middle")}
    {txt(1745, 323, "(Trước cầu H • Đảo IP+/IP-)", size=10.5, fill="#475569", anchor="middle")}
    {txt(1720, 350, "VIOUT / OUT (2)", size=11.5, fill="#800000", weight="700", anchor="middle")}
  </g>''')

    # R1 / R2 Voltage Divider (10 Ohm / 20 Ohm) -> GPIO10
    out.append(f'''<g>
    <line x1="1720" y1="358" x2="1720" y2="390" stroke="{PALETTE['sig']}" stroke-width="2.5"/>
    <rect x="1710" y="390" width="20" height="52" fill="{PALETTE['comp_fill']}" stroke="{PALETTE['comp_stroke']}" stroke-width="2"/>
    {txt(1700, 412, "R1", size=12, fill="#800000", weight="800", anchor="end")}
    {txt(1700, 428, "10Ω", size=11, fill="#000080", weight="700", anchor="end")}
    <line x1="1720" y1="442" x2="1720" y2="495" stroke="{PALETTE['sig']}" stroke-width="2.5"/>
    {junction_dot(1720, 495, PALETTE['sig'])}
    <line x1="1720" y1="495" x2="1440" y2="495" stroke="{PALETTE['sig']}" stroke-width="2.5" marker-end="url(#arr-sig)"/>
    {txt(1602, 486, "NET: GPIO10_ACS_ADC (≤3.33V)", size=11, fill="#006600", weight="700", anchor="middle")}
    <line x1="1720" y1="495" x2="1755" y2="495" stroke="{PALETTE['sig']}" stroke-width="2.5"/>
    <rect x="1755" y="485" width="52" height="20" fill="{PALETTE['comp_fill']}" stroke="{PALETTE['comp_stroke']}" stroke-width="2"/>
    {txt(1781, 477, "R2 = 20Ω", size=11.5, fill="#800000", weight="800", anchor="middle")}
    {txt(1781, 522, "Chia áp 2/3 (5V→3.33V)", size=10, fill="#000080", weight="700", anchor="middle")}
    <line x1="1807" y1="495" x2="1845" y2="495" stroke="{PALETTE['gnd']}" stroke-width="2.5"/>
    {gnd_symbol(1845, 495)}
  </g>''')

    # ==================== PROTEUS INSTRUMENTS (TOP & METERS) ====================
    # VM1 on +12V_SW
    out.append(f'<line x1="649" y1="295" x2="649" y2="315" stroke="{PALETTE["pwr_12v"]}" stroke-width="2" stroke-dasharray="3,2"/>')
    out.append(junction_dot(649, 295, PALETTE["pwr_12v"], 4))
    out.append(draw_voltmeter(585, 315, "VM1", "+12V_SW (Key ON)", "12.00 V", PALETTE["pwr_12v"]))

    # VM2 on +5V_LOGIC
    out.append(f'<line x1="1009" y1="165" x2="1009" y2="190" stroke="{PALETTE["pwr_5v"]}" stroke-width="2" stroke-dasharray="3,2"/>')
    out.append(junction_dot(1009, 165, PALETTE["pwr_5v"], 4))
    out.append(draw_voltmeter(945, 190, "VM2", "LM2596 OUT+", "5.00 V", PALETTE["pwr_5v"]))

    # AM1 on +12V_SW -> ACS712
    out.append(f'<line x1="1305" y1="295" x2="1305" y2="254" stroke="{PALETTE["pwr_12v"]}" stroke-width="2" stroke-dasharray="3,2"/>')
    out.append(draw_ammeter(1235, 190, "AM1", "Dòng tải 12V (Idle/UP/Stall)", "0.0 / 3.8 / 6.8A", w=144))

    # VM3 on GPIO1_SWITCH_ADC
    out.append(f'<line x1="774" y1="515" x2="774" y2="532" stroke="{PALETTE["sig"]}" stroke-width="2" stroke-dasharray="3,2"/>')
    out.append(junction_dot(774, 515, PALETTE["sig"], 4))
    out.append(draw_voltmeter(710, 532, "VM3", "GPIO1 SW_ADC (REL)", "3.13 V", PALETTE["sig"]))

    # VM4 on GPIO10_ACS_ADC
    out.append(f'<line x1="1478" y1="495" x2="1478" y2="452" stroke="{PALETTE["sig"]}" stroke-width="2" stroke-dasharray="3,2"/>')
    out.append(junction_dot(1478, 495, PALETTE["sig"], 4))
    out.append(draw_voltmeter(1460, 388, "VM4", "GPIO10 ACS_ADC", "1.67 V", PALETTE["sig"]))

    # ==================== CENTER MCU: U1 ESP32-S3 N16R8 ====================
    out.append(f'''<g>
    <rect x="990" y="450" width="450" height="790" fill="{PALETTE['comp_fill']}" stroke="{PALETTE['comp_stroke']}" stroke-width="2.8"/>
    {txt(1440, 440, "U1  ESP32-S3-N16R8 (16MB / 8MB PSRAM)", size=13.5, fill="#000080", weight="800", anchor="end")}
    {txt(1070, 468, "3V3", size=11.5, fill="#7e22ce", weight="800", anchor="middle")}
    {txt(1140, 468, "5V / VIN", size=11.5, fill="#d95300", weight="800", anchor="middle")}
    {txt(1250, 468, "EN (Pull-up)", size=11, fill="#475569", anchor="middle")}
    {txt(1365, 468, "USB (⚠ Ngắt 5V ngoài)", size=10.5, fill="#92400e", weight="700", anchor="middle")}
    <line x1="1005" y1="478" x2="1425" y2="478" stroke="#d4c788" stroke-width="1.2"/>

    <rect x="1148" y="510" width="134" height="655" fill="#fffdf0" stroke="#d4c788" stroke-dasharray="4,3"/>
    {txt(1215, 550, "DUAL-CORE", size=13, fill="#000080", weight="800", anchor="middle")}
    {txt(1215, 570, "Xtensa LX7", size=12, fill="#000080", weight="700", anchor="middle")}
    <line x1="1160" y1="585" x2="1270" y2="585" stroke="#cbd5e1"/>
    {txt(1215, 612, "CORE 1 (Main)", size=11.5, fill="#800000", weight="700", anchor="middle")}
    {txt(1215, 632, "• Switch ADC 40ms", size=10.2, fill="#334155", anchor="middle")}
    {txt(1215, 650, "• Limit TOP/BOT", size=10.2, fill="#334155", anchor="middle")}
    {txt(1215, 668, "• BTS7960 PWM 180", size=10.2, fill="#334155", anchor="middle")}
    {txt(1215, 686, "• Deadtime 150ms", size=10.2, fill="#334155", anchor="middle")}
    {txt(1215, 704, "• Timeout 8000ms", size=10.2, fill="#334155", anchor="middle")}
    {txt(1215, 724, "• Anti-Pinch +20mV", size=10.2, fill="#b45309", weight="700", anchor="middle")}
    {txt(1215, 740, "  Reverse 1000ms", size=10.2, fill="#b45309", weight="700", anchor="middle")}
    {txt(1215, 760, "• NVS: \"fordwin\"", size=10.2, fill="#334155", anchor="middle")}
    {txt(1215, 778, "• CAL & Timing", size=10.2, fill="#334155", anchor="middle")}
    {txt(1215, 796, "• WebServer :80", size=10.2, fill="#334155", anchor="middle")}

    <line x1="1160" y1="822" x2="1270" y2="822" stroke="#cbd5e1"/>
    {txt(1215, 848, "CORE 0 (Tasks)", size=11.5, fill="#0e7490", weight="700", anchor="middle")}
    {txt(1215, 868, "• VoiceTaskCore0", size=10.2, fill="#155e75", anchor="middle")}
    {txt(1215, 886, "• 96KB PSRAM Buf", size=10.2, fill="#155e75", anchor="middle")}
    {txt(1215, 904, "• 16kHz 3s PTT", size=10.2, fill="#155e75", anchor="middle")}
    {txt(1215, 922, "• DC-Blocker + VAD", size=10.2, fill="#155e75", anchor="middle")}
    {txt(1215, 940, "• POST /recognize", size=10.2, fill="#155e75", anchor="middle")}
    {txt(1215, 960, "• SpeakerTask I2S", size=10.2, fill="#1d4ed8", weight="700", anchor="middle")}
    {txt(1215, 976, "  (Voice-Only 75%)", size=10.2, fill="#1d4ed8", weight="700", anchor="middle")}

    <line x1="1160" y1="1005" x2="1270" y2="1005" stroke="#cbd5e1"/>
    {txt(1215, 1030, "WIFI_AP_STA", size=11, fill="#4f46e5", weight="700", anchor="middle")}
    {txt(1215, 1048, "AP: 192.168.4.1", size=10, fill="#475569", anchor="middle")}
    {txt(1215, 1064, "STA: 172.20.10.3", size=10, fill="#475569", anchor="middle")}
    {txt(1215, 1084, "Unused GPIOs:", size=10, fill="#475569", anchor="middle")}
    {txt(1215, 1100, "GPIO3,11..13,19,20", size=9.5, fill="#64748b", anchor="middle")}
    {txt(1215, 1114, "(NC / Reserved)", size=9.5, fill="#64748b", anchor="middle")}

    <g font-size="11.8" font-weight="700" fill="#800000" text-anchor="start">
      <text x="1000" y="520">GPIO1 / SWITCH_ADC</text>
      <text x="1000" y="680">GPIO8 / LIMIT_TOP</text>
      <text x="1000" y="815">GPIO9 / LIMIT_BOT</text>
      <text x="1000" y="950">GPIO2 / VOICE_PTT</text>
      <text x="1000" y="1105">GPIO14 / I2S_SCK</text>
      <text x="1000" y="1155">GPIO15 / I2S_WS</text>
      <text x="1000" y="1205">GPIO16 / I2S_DIN</text>
    </g>
    <g font-size="11.8" font-weight="700" fill="#800000" text-anchor="end">
      <text x="1430" y="500">ACS_ADC / GPIO10</text>
      <text x="1430" y="620">MOT_RPWM / GPIO4</text>
      <text x="1430" y="670">MOT_LPWM / GPIO5</text>
      <text x="1430" y="720">MOT_R_EN / GPIO6</text>
      <text x="1430" y="770">MOT_L_EN / GPIO7</text>
      <text x="1430" y="1085">SPK_BCLK / GPIO17</text>
      <text x="1430" y="1140">SPK_LRC / GPIO18</text>
      <text x="1430" y="1195">SPK_DIN / GPIO21</text>
    </g>
    {txt(1140, 1230, "GND", size=12, fill="#111827", weight="800", anchor="middle")}
    {txt(1310, 1230, "RF_WIFI", size=12, fill="#4f46e5", weight="800", anchor="middle")}
  </g>''')

    # ==================== LEFT PERIPHERALS ====================
    # SW2: 4-Mode Analog Switch
    out.append(f'''<g>
    <rect x="205" y="465" width="360" height="140" fill="{PALETTE['comp_fill']}" stroke="{PALETTE['comp_stroke']}" stroke-width="2.2"/>
    {txt(210, 457, "SW2", size=13.5, fill="#800000", weight="800")}
    {txt(255, 457, "4MODE_WINDOW_SWITCH", size=12.5, fill="#000080", weight="700")}
    {txt(214, 495, "1: VREF", size=11.5, fill="#7e22ce", weight="700")}
    {txt(214, 585, "2: GND", size=11.5, fill="#111827", weight="700")}
    {txt(556, 520, "3: ADC_SIG", size=11.5, fill="#800000", weight="700", anchor="end")}
    <rect x="285" y="485" width="185" height="108" fill="#fffdf0" stroke="#d4c788"/>
    {txt(377, 503, "Thang điện áp 4 nấc:", size=11, fill="#000080", weight="700", anchor="middle")}
    {txt(293, 520, "• REL: ≥2850mV  • UP: 2250-2800", size=10.2, fill="#334155")}
    {txt(293, 537, "• A_UP: 1400-2050 • DN: 550-1150", size=10.2, fill="#334155")}
    {txt(293, 554, "• A_DN: ≤280mV • Khác: UNKNOWN", size=10.2, fill="#334155")}
    {txt(293, 571, "(Cụm cầu trở zin Ford Territory)", size=9.8, fill="#64748b")}
    {txt(293, 587, "CAL: A_DN 2s → REL → A_UP 2s", size=10, fill="#b45309", weight="700")}
  </g>
  <line x1="565" y1="515" x2="990" y2="515" stroke="{PALETTE['sig']}" stroke-width="2.5" marker-end="url(#arr-sig)"/>
  {txt(777, 506, "NET: GPIO1_SWITCH_ADC (4-sample avg, 40ms debounce)", size=11, fill="#006600", weight="700", anchor="middle")}''')

    # SW3: LIMIT_TOP (NC) + Logic Probe
    out.append(f'''<g>
    <rect x="205" y="635" width="360" height="100" fill="{PALETTE['comp_fill']}" stroke="{PALETTE['comp_stroke']}" stroke-width="2.2"/>
    {txt(210, 627, "SW3", size=13.5, fill="#800000", weight="800")}
    {txt(255, 627, "LIMIT_TOP (NC_SWITCH)", size=12.5, fill="#000080", weight="700")}
    {txt(214, 680, "1: COM", size=11.5, fill="#111827", weight="700")}
    {txt(556, 680, "2: NC_OUT", size=11.5, fill="#800000", weight="700", anchor="end")}
    <line x1="275" y1="675" x2="345" y2="675" stroke="#800000" stroke-width="2"/>
    <circle cx="348" cy="675" r="3.5" fill="#800000"/>
    <line x1="348" y1="675" x2="422" y2="669" stroke="#800000" stroke-width="3"/>
    <circle cx="425" cy="675" r="3.5" fill="#800000"/>
    <line x1="425" y1="675" x2="485" y2="675" stroke="#800000" stroke-width="2"/>
    {txt(385, 703, "NC: Bình thường LOW • Chạm đỉnh HIGH", size=10.8, fill="#000080", weight="700", anchor="middle")}
    {txt(385, 720, "(INPUT_PULLUP GPIO8 • Khóa UP)", size=10.2, fill="#475569", anchor="middle")}
  </g>
  <line x1="565" y1="675" x2="990" y2="675" stroke="{PALETTE['sig']}" stroke-width="2.5" marker-end="url(#arr-sig)"/>
  {txt(777, 666, "NET: GPIO8_LIMIT_TOP", size=11, fill="#006600", weight="700", anchor="middle")}
  {draw_logic_probe(720, 684, "PRB1: NC", "0", "LOW", 112)}''')

    # SW4: LIMIT_BOTTOM (NC) + Logic Probe
    out.append(f'''<g>
    <rect x="205" y="770" width="360" height="100" fill="{PALETTE['comp_fill']}" stroke="{PALETTE['comp_stroke']}" stroke-width="2.2"/>
    {txt(210, 762, "SW4", size=13.5, fill="#800000", weight="800")}
    {txt(255, 762, "LIMIT_BOTTOM (NC_SWITCH)", size=12.5, fill="#000080", weight="700")}
    {txt(214, 815, "1: COM", size=11.5, fill="#111827", weight="700")}
    {txt(556, 815, "2: NC_OUT", size=11.5, fill="#800000", weight="700", anchor="end")}
    <line x1="275" y1="810" x2="345" y2="810" stroke="#800000" stroke-width="2"/>
    <circle cx="348" cy="810" r="3.5" fill="#800000"/>
    <line x1="348" y1="810" x2="422" y2="804" stroke="#800000" stroke-width="3"/>
    <circle cx="425" cy="810" r="3.5" fill="#800000"/>
    <line x1="425" y1="810" x2="485" y2="810" stroke="#800000" stroke-width="2"/>
    {txt(385, 838, "NC: Bình thường LOW • Chạm đáy HIGH", size=10.8, fill="#000080", weight="700", anchor="middle")}
    {txt(385, 855, "(INPUT_PULLUP GPIO9 • Khóa DOWN)", size=10.2, fill="#475569", anchor="middle")}
  </g>
  <line x1="565" y1="810" x2="990" y2="810" stroke="{PALETTE['sig']}" stroke-width="2.5" marker-end="url(#arr-sig)"/>
  {txt(777, 801, "NET: GPIO9_LIMIT_BOTTOM", size=11, fill="#006600", weight="700", anchor="middle")}
  {draw_logic_probe(720, 819, "PRB2: NC", "0", "LOW", 112)}''')

    # SW5: VOICE PTT (NO) + Logic Probe
    out.append(f'''<g>
    <rect x="205" y="905" width="360" height="100" fill="{PALETTE['comp_fill']}" stroke="{PALETTE['comp_stroke']}" stroke-width="2.2"/>
    {txt(210, 897, "SW5", size=13.5, fill="#800000", weight="800")}
    {txt(255, 897, "VOICE_PTT_BTN (NO_PUSH)", size=12.5, fill="#000080", weight="700")}
    {txt(214, 950, "1: GND", size=11.5, fill="#111827", weight="700")}
    {txt(556, 950, "2: PTT_SIG", size=11.5, fill="#800000", weight="700", anchor="end")}
    <line x1="275" y1="945" x2="345" y2="945" stroke="#800000" stroke-width="2"/>
    <circle cx="348" cy="945" r="3.5" fill="none" stroke="#800000" stroke-width="2"/>
    <line x1="348" y1="934" x2="425" y2="934" stroke="#800000" stroke-width="3"/>
    <line x1="386" y1="934" x2="386" y2="922" stroke="#800000" stroke-width="2.5"/>
    <circle cx="425" cy="945" r="3.5" fill="none" stroke="#800000" stroke-width="2"/>
    <line x1="428" y1="945" x2="485" y2="945" stroke="#800000" stroke-width="2"/>
    {txt(385, 974, "NO: Nhấn kéo LOW (debounce 50ms)", size=10.8, fill="#000080", weight="700", anchor="middle")}
    {txt(385, 991, "(INPUT_PULLUP GPIO2 • Ngắt loa & thu 3s)", size=10.2, fill="#475569", anchor="middle")}
  </g>
  <line x1="565" y1="945" x2="990" y2="945" stroke="{PALETTE['sig']}" stroke-width="2.5" marker-end="url(#arr-sig)"/>
  {txt(777, 936, "NET: GPIO2_VOICE_PTT", size=11, fill="#006600", weight="700", anchor="middle")}
  {draw_logic_probe(720, 954, "PRB3: PTT", "1", "HIGH", 112)}''')

    # U5: INMP441
    out.append(f'''<g>
    <rect x="205" y="1055" width="360" height="260" fill="{PALETTE['comp_fill']}" stroke="{PALETTE['comp_stroke']}" stroke-width="2.2"/>
    {txt(210, 1047, "U5", size=13.5, fill="#800000", weight="800")}
    {txt(242, 1047, "INMP441_I2S_MIC (3.3V)", size=12.5, fill="#000080", weight="700")}
    {txt(214, 1160, "1: VDD (3.3V)", size=11.8, fill="#7e22ce", weight="700")}
    {txt(214, 1220, "2: GND", size=11.8, fill="#111827", weight="700")}
    {txt(214, 1280, "3: L/R (Left=GND)", size=11.8, fill="#111827", weight="700")}
    {txt(556, 1105, "SCK (BCLK) :5", size=11.8, fill="#800000", weight="700", anchor="end")}
    {txt(556, 1155, "WS (LRC) :4", size=11.8, fill="#800000", weight="700", anchor="end")}
    {txt(556, 1205, "SD (DOUT) :6", size=11.8, fill="#800000", weight="700", anchor="end")}
    <line x1="365" y1="1075" x2="365" y2="1295" stroke="#d4c788" stroke-dasharray="3,3"/>
    {txt(460, 1250, "I2S_MODE_STD", size=11, fill="#000080", weight="700", anchor="middle")}
    {txt(460, 1268, "16kHz • 32-bit Mono", size=10.5, fill="#475569", anchor="middle")}
    {txt(460, 1286, "Slot Left (L/R→GND)", size=10.5, fill="#475569", anchor="middle")}
  </g>
  <line x1="990" y1="1100" x2="565" y2="1100" stroke="{PALETTE['sig']}" stroke-width="2.5" marker-end="url(#arr-sig)"/>
  {txt(777, 1091, "NET: GPIO14_MIC_SCK (BCLK)", size=11, fill="#006600", weight="700", anchor="middle")}
  <line x1="990" y1="1150" x2="565" y2="1150" stroke="{PALETTE['sig']}" stroke-width="2.5" marker-end="url(#arr-sig)"/>
  {txt(777, 1141, "NET: GPIO15_MIC_WS", size=11, fill="#006600", weight="700", anchor="middle")}
  <line x1="565" y1="1200" x2="990" y2="1200" stroke="{PALETTE['sig']}" stroke-width="2.5" marker-end="url(#arr-sig)"/>
  {txt(777, 1191, "NET: GPIO16_MIC_SD", size=11, fill="#006600", weight="700", anchor="middle")}''')

    # ==================== RIGHT SIDE MODULES ====================
    # U4: BTS7960
    out.append(f'''<g>
    <rect x="1680" y="560" width="380" height="325" fill="{PALETTE['comp_fill']}" stroke="{PALETTE['comp_stroke']}" stroke-width="2.2"/>
    {txt(1685, 552, "U4", size=13.5, fill="#800000", weight="800")}
    {txt(1718, 552, "BTS7960_IBT2_DRIVER (43A)", size=12.5, fill="#000080", weight="700")}
    {txt(1936, 578, "B+ (12V)", size=11.5, fill="#cc0000", weight="800", anchor="middle")}
    {txt(2020, 578, "7: VCC(5V)", size=11, fill="#d95300", weight="800", anchor="middle")}
    <g font-size="11.8" font-weight="700" fill="#800000">
      <text x="1690" y="620">1: RPWM</text>
      <text x="1690" y="670">2: LPWM</text>
      <text x="1690" y="720">3: R_EN</text>
      <text x="1690" y="770">4: L_EN</text>
      <text x="1690" y="815" fill="#64748b">5: R_IS</text>
      <text x="1690" y="850" fill="#64748b">6: L_IS</text>
    </g>
    <line x1="1680" y1="810" x2="1658" y2="810" stroke="#64748b" stroke-width="2"/>
    {txt(1645, 814, "×", size=13, fill="#dc2626", weight="800")}
    {txt(1605, 814, "NC", size=10.5, fill="#64748b")}
    <line x1="1680" y1="845" x2="1658" y2="845" stroke="#64748b" stroke-width="2"/>
    {txt(1645, 849, "×", size=13, fill="#dc2626", weight="800")}
    {txt(1605, 849, "NC", size=10.5, fill="#64748b")}
    <rect x="1775" y="610" width="155" height="225" fill="#fffdf0" stroke="#d4c788"/>
    {txt(1852, 635, "H-BRIDGE", size=11.5, fill="#000080", weight="700", anchor="middle")}
    {txt(1852, 658, "UP: RPWM=180", size=10.2, fill="#334155", anchor="middle")}
    {txt(1852, 674, "LPWM = 0", size=10.2, fill="#334155", anchor="middle")}
    {txt(1852, 698, "DOWN: LPWM=180", size=10.2, fill="#334155", anchor="middle")}
    {txt(1852, 714, "RPWM = 0", size=10.2, fill="#334155", anchor="middle")}
    {txt(1852, 738, "R_EN = L_EN = 1", size=10.2, fill="#334155", anchor="middle")}
    {txt(1852, 762, "Deadtime 150ms", size=10.2, fill="#b45309", weight="700", anchor="middle")}
    {txt(1852, 782, "IS pins không dùng", size=10, fill="#64748b", anchor="middle")}
    {txt(1852, 798, "(đo dòng từ ACS712)", size=10, fill="#64748b", anchor="middle")}
    {txt(2050, 650, "M+ (OUT_A)", size=12.5, fill="#800000", weight="800", anchor="end")}
    {txt(2050, 740, "M- (OUT_B)", size=12.5, fill="#800000", weight="800", anchor="end")}
    {txt(1940, 875, "B- (GND)", size=11.5, fill="#111827", weight="800", anchor="middle")}
    {txt(2020, 875, "8: GND", size=11.5, fill="#111827", weight="800", anchor="middle")}
  </g>''')

    # Wires U1 -> U4 + Probe badges
    for wy, net, p_lbl, p_st, p_mode in [
        (615, "NET: GPIO4_RPWM", "RPWM", "0", "LOW"),
        (665, "NET: GPIO5_LPWM", "LPWM", "0", "LOW"),
        (715, "NET: GPIO6_R_EN", "R_EN", "0", "LOW"),
        (765, "NET: GPIO7_L_EN", "L_EN", "0", "LOW"),
    ]:
        out.append(f'<line x1="1440" y1="{wy}" x2="1680" y2="{wy}" stroke="{PALETTE["sig"]}" stroke-width="2.5" marker-end="url(#arr-sig)"/>')
        out.append(txt(1595, wy - 8, net, size=10.8, fill="#006600", weight="700", anchor="middle"))
        out.append(draw_logic_probe(1450, wy + 5, p_lbl, p_st, p_mode, 82))

    # M1: Window Motor 12V
    out.append(f'''<g>
    <rect x="2170" y="585" width="215" height="205" fill="{PALETTE['comp_fill']}" stroke="{PALETTE['comp_stroke']}" stroke-width="2.2"/>
    {txt(2175, 577, "M1", size=13.5, fill="#800000", weight="800")}
    {txt(2208, 577, "WINDOW_MOTOR_12V", size=12.5, fill="#000080", weight="700")}
    {txt(2178, 650, "1: M+", size=11.8, fill="#800000", weight="700")}
    {txt(2178, 740, "2: M-", size=11.8, fill="#800000", weight="700")}
    <circle cx="2295" cy="690" r="38" fill="#fffdf0" stroke="#800000" stroke-width="2.5"/>
    {txt(2295, 698, "M", size=26, fill="#800000", weight="800", anchor="middle")}
    {txt(2277, 758, "DC 12V Reversible", size=11, fill="#000080", weight="700", anchor="middle")}
    {txt(2277, 775, "Kính ghế phụ Territory", size=10.5, fill="#475569", anchor="middle")}
  </g>
  <line x1="2060" y1="645" x2="2170" y2="645" stroke="{PALETTE['pwr_12v']}" stroke-width="4" marker-end="url(#arr-12v)"/>
  <line x1="2060" y1="735" x2="2170" y2="735" stroke="{PALETTE['pwr_12v']}" stroke-width="4" marker-end="url(#arr-12v)"/>
  {txt(2115, 635, "M+", size=11.5, fill="#990000", weight="700", anchor="middle")}
  {txt(2115, 725, "M-", size=11.5, fill="#990000", weight="700", anchor="middle")}''')

    # VM5 Motor Voltmeter below M1
    out.append(f'<line x1="2135" y1="645" x2="2135" y2="835" stroke="{PALETTE["pwr_12v"]}" stroke-width="1.8" stroke-dasharray="3,2"/>')
    out.append(f'<line x1="2135" y1="835" x2="2170" y2="835" stroke="{PALETTE["pwr_12v"]}" stroke-width="1.8" stroke-dasharray="3,2"/>')
    out.append(draw_voltmeter(2170, 810, "VM5", "M+/M- (±8.47V PWM)", "0.00 V", PALETTE["pwr_12v"], w=150))

    # U6: MAX98357A
    out.append(f'''<g>
    <rect x="1680" y="1020" width="380" height="290" fill="{PALETTE['comp_fill']}" stroke="{PALETTE['comp_stroke']}" stroke-width="2.2"/>
    {txt(1685, 1012, "U6", size=13.5, fill="#800000", weight="800")}
    {txt(1718, 1012, "MAX98357A_I2S_AMP", size=12.5, fill="#000080", weight="700")}
    <g font-size="11.8" font-weight="700" fill="#800000">
      <text x="1690" y="1085">5: BCLK</text>
      <text x="1690" y="1140">6: LRC</text>
      <text x="1690" y="1195">7: DIN</text>
      <text x="1690" y="1245" fill="#64748b">3: SD</text>
      <text x="1690" y="1280" fill="#64748b">4: GAIN</text>
    </g>
    <line x1="1680" y1="1240" x2="1658" y2="1240" stroke="#64748b" stroke-width="2"/>
    {txt(1645, 1244, "×", size=13, fill="#dc2626", weight="800")}
    {txt(1640, 1244, "Mặc định board", size=10.2, fill="#64748b", anchor="end")}
    <line x1="1680" y1="1275" x2="1658" y2="1275" stroke="#64748b" stroke-width="2"/>
    {txt(1645, 1279, "×", size=13, fill="#dc2626", weight="800")}
    {txt(1640, 1279, "Mặc định board", size=10.2, fill="#64748b", anchor="end")}
    <rect x="1780" y="1055" width="160" height="190" fill="#fffdf0" stroke="#d4c788"/>
    {txt(1860, 1082, "CLASS-D I2S AMP", size=11.5, fill="#000080", weight="700", anchor="middle")}
    {txt(1860, 1105, "16kHz • 16-bit Stereo", size=10.2, fill="#334155", anchor="middle")}
    {txt(1860, 1123, "Mono duplicated L=R", size=10.2, fill="#334155", anchor="middle")}
    {txt(1860, 1143, "Volume = 0.75f", size=10.2, fill="#334155", anchor="middle")}
    {txt(1860, 1163, "Voice-Only Feedback", size=10.2, fill="#1d4ed8", weight="700", anchor="middle")}
    {txt(1860, 1183, "Phát sau khi motor", size=10, fill="#475569", anchor="middle")}
    {txt(1860, 1198, "dừng hoàn toàn", size=10, fill="#475569", anchor="middle")}
    {txt(1860, 1220, "Ngắt khi nhấn PTT", size=10, fill="#475569", anchor="middle")}
    {txt(2050, 1105, "SPK+ (8)", size=12, fill="#800000", weight="800", anchor="end")}
    {txt(2050, 1190, "SPK- (9)", size=12, fill="#800000", weight="800", anchor="end")}
    {txt(1850, 1300, "2: GND", size=11.5, fill="#111827", weight="800", anchor="middle")}
    {txt(1980, 1300, "1: VIN (5V)", size=11.5, fill="#d95300", weight="800", anchor="middle")}
  </g>
  <line x1="1440" y1="1080" x2="1680" y2="1080" stroke="{PALETTE['sig']}" stroke-width="2.5" marker-end="url(#arr-sig)"/>
  {txt(1560, 1071, "NET: GPIO17_SPK_BCLK", size=11, fill="#006600", weight="700", anchor="middle")}
  <line x1="1440" y1="1135" x2="1680" y2="1135" stroke="{PALETTE['sig']}" stroke-width="2.5" marker-end="url(#arr-sig)"/>
  {txt(1560, 1126, "NET: GPIO18_SPK_LRC", size=11, fill="#006600", weight="700", anchor="middle")}
  <line x1="1440" y1="1190" x2="1680" y2="1190" stroke="{PALETTE['sig']}" stroke-width="2.5" marker-end="url(#arr-sig)"/>
  {txt(1560, 1181, "NET: GPIO21_SPK_DIN", size=11, fill="#006600", weight="700", anchor="middle")}''')

    # LS1: Speaker
    out.append(f'''<g>
    <rect x="2170" y="1045" width="215" height="195" fill="{PALETTE['comp_fill']}" stroke="{PALETTE['comp_stroke']}" stroke-width="2.2"/>
    {txt(2175, 1037, "LS1", size=13.5, fill="#800000", weight="800")}
    {txt(2212, 1037, "SPEAKER_4R_3W", size=12.5, fill="#000080", weight="700")}
    {txt(2178, 1105, "1: (+)", size=11.8, fill="#800000", weight="700")}
    {txt(2178, 1190, "2: (-)", size=11.8, fill="#800000", weight="700")}
    <rect x="2255" y="1120" width="24" height="45" fill="#fffdf0" stroke="#800000" stroke-width="2.2"/>
    <polygon points="2279,1120 2314,1095 2314,1190 2279,1165" fill="#fffdf0" stroke="#800000" stroke-width="2.2"/>
    <path d="M 2326 1125 Q 2340 1142 2326 1160" fill="none" stroke="#800000" stroke-width="2.2"/>
    <path d="M 2337 1112 Q 2356 1142 2337 1172" fill="none" stroke="#800000" stroke-width="2.2"/>
    {txt(2277, 1218, "Loa 4Ω - 3W", size=11.5, fill="#000080", weight="700", anchor="middle")}
    {txt(2277, 1233, "Phản hồi giọng nói", size=10, fill="#475569", anchor="middle")}
  </g>
  <line x1="2060" y1="1100" x2="2170" y2="1100" stroke="{PALETTE['sig']}" stroke-width="3.2" marker-end="url(#arr-sig)"/>
  <line x1="2060" y1="1185" x2="2170" y2="1185" stroke="{PALETTE['sig']}" stroke-width="3.2" marker-end="url(#arr-sig)"/>
  {txt(2115, 1091, "SPK+", size=11.5, fill="#006600", weight="700", anchor="middle")}
  {txt(2115, 1176, "SPK-", size=11.5, fill="#006600", weight="700", anchor="middle")}''')

    # ==================== TOP-RIGHT: PROTEUS 4-CH OSCILLOSCOPE ====================
    osc_traces = [
        {
            "label": "CH A: GPIO4 RPWM (UP)",
            "color": "#facc15",
            "scale": "PWM 180 (70.6%)",
            "points": [
                (0.0, 0.1), (0.12, 0.1), (0.12, 0.85), (0.19, 0.85), (0.19, 0.1),
                (0.22, 0.1), (0.22, 0.85), (0.29, 0.85), (0.29, 0.1),
                (0.32, 0.1), (0.32, 0.85), (0.39, 0.85), (0.39, 0.1),
                (0.42, 0.1), (0.42, 0.85), (0.49, 0.85), (0.49, 0.1), (1.0, 0.1),
            ],
        },
        {
            "label": "CH B: GPIO5 LPWM (REV)",
            "color": "#22d3ee",
            "scale": "Deadtime 150ms -> 1s",
            "points": [
                (0.0, 0.1), (0.58, 0.1), (0.58, 0.85), (0.65, 0.85), (0.65, 0.1),
                (0.68, 0.1), (0.68, 0.85), (0.75, 0.85), (0.75, 0.1),
                (0.78, 0.1), (0.78, 0.85), (0.85, 0.85), (0.85, 0.1), (1.0, 0.1),
            ],
        },
        {
            "label": "CH C: GPIO10 ACS_ADC",
            "color": "#e879f9",
            "scale": "Idle 1.67V | Base+20mV",
            "points": [
                (0.0, 0.18), (0.12, 0.18), (0.15, 0.68), (0.22, 0.45), (0.36, 0.46),
                (0.41, 0.88), (0.49, 0.90), (0.51, 0.20), (0.58, 0.20),
                (0.61, 0.55), (0.85, 0.40), (0.87, 0.18), (1.0, 0.18),
            ],
        },
        {
            "label": "CH D: GPIO21 SPK_DIN",
            "color": "#4ade80",
            "scale": "16kHz PCM16 (Post-Stop)",
            "points": [
                (0.0, 0.5), (0.88, 0.5), (0.89, 0.9), (0.90, 0.15), (0.91, 0.85),
                (0.92, 0.2), (0.93, 0.92), (0.94, 0.1), (0.95, 0.8), (0.96, 0.25),
                (0.97, 0.5), (1.0, 0.5),
            ],
        },
    ]
    out.append(draw_oscilloscope(
        2085, 185, 455, 355,
        "OSC1 — DIGITAL OSCILLOSCOPE (PWM / ACS712 / I2S)",
        osc_traces,
        markers=[(0.12, "START", "#94a3b8"), (0.49, "STALL", "#f87171"), (0.58, "REV 1s", "#38bdf8"), (0.88, "SPK", "#4ade80")],
        footer_note="Mẫu minh họa chu trình AUTO UP -> Kẹt (+20mV/150ms) -> Đảo 1s -> Loa",
    ))

    # ==================== BOTTOM-LEFT: VIRTUAL TERMINAL ====================
    vterm_lines = [
        ("#94a3b8", "[0s] [RESET] Nguyen nhan: POWER_ON (Cam nguon moi)"),
        ("#38bdf8", "[0s] [VOICE] INMP441 san sang (16kHz | 3s | PSRAM: BAT 8MB)"),
        ("#38bdf8", "[0s] [SPEAKER] MAX98357A san sang (BCLK:17|LRC:18|DIN:21)"),
        ("#4ade80", "[0s] [NVS] Loaded BASE=1880mV | TEST LIMIT=1900mV"),
        ("#4ade80", "[0s] [NVS] Travel time: UP=5200ms | DOWN=4800ms"),
        ("#e2e8f0", "[1s] [MODE] NORMAL MODE | SoftAP: 192.168.4.1 | STA: .3"),
        ("#fbbf24", "[4s] [SWITCH] AUTO UP | 1700mV -> [MOTOR] NANG KINH"),
        ("#f87171", "[6s] [CHONG KET] ACS>=BASE+20mV (150ms) -> DAO CHIEU 1s"),
        ("#c084fc", "[7s] [SPEAKER] Phat canh bao: \"Ket kinh, da ha kinh\""),
        ("#64748b", "Serial Cmds: [R] Voice  [P] Ping  [S/D/A] Test Loa"),
    ]
    out.append(draw_virtual_terminal(
        595, 1255, 515, 200,
        "VTERM1 — VIRTUAL TERMINAL (ESP32-S3 UART0)",
        vterm_lines,
    ))

    # ==================== WI-FI / FLASK SERVER BLOCK ====================
    out.append(f'<line x1="1310" y1="1240" x2="1310" y2="1272" stroke="{PALETTE["wifi"]}" stroke-width="2.8" stroke-dasharray="5,3"/>')
    out.append(f'''<g>
    <rect x="1165" y="1272" width="415" height="182" fill="#eef2ff" stroke="#312e81" stroke-width="2"/>
    {txt(1372, 1295, "NET_WIFI: AP+STA & FLASK VOICE SERVER", size=12.5, fill="#312e81", weight="800", anchor="middle")}
    <line x1="1178" y1="1304" x2="1568" y2="1304" stroke="#a5b4fc"/>
    {txt(1180, 1323, "• SoftAP: FORD-WINDOW-DEBUG (http://192.168.4.1)", size=11, fill="#1e1b4b", weight="600")}
    {txt(1180, 1341, "• STA Hotspot: Static IP 172.20.10.3/28 (GW .1)", size=11, fill="#1e1b4b", weight="600")}
    {txt(1180, 1359, "• Flask Server: http://172.20.10.2:5000", size=11, fill="#1e1b4b", weight="600")}
    {txt(1180, 1377, "  GET /ping → PONG | POST /recognize (96KB PCM16)", size=10.8, fill="#3730a3", weight="700")}
    {txt(1180, 1395, "• Google STT (vi-VN) + NLP (0.72) → 8 lệnh kính", size=11, fill="#1e1b4b")}
    {txt(1180, 1413, "• Web Dashboard :80 (CAL, Timing, Voice, Speaker Test)", size=10.8, fill="#475569")}
    {txt(1180, 1433, "• Lưu ý: Khóa lệnh nâng kính nếu chưa CAL Baseline", size=10.8, fill="#b45309", weight="700")}
  </g>''')

    # ==================== BOTTOM-RIGHT: SIMULATION GUIDE & MODULE MATRIX ====================
    out.append(f'''<g>
    <rect x="2085" y="1262" width="455" height="192" fill="#f0f9ff" stroke="#0369a1" stroke-width="1.8"/>
    <rect x="2085" y="1262" width="455" height="26" fill="#0369a1"/>
    {txt(2097, 1280, "BẢN ĐỒ 5 SHEET MÔ PHỎNG PROTEUS 8 ISIS", size=11.5, fill="#ffffff", weight="800")}
    {txt(2097, 1306, "• Sheet 1 (Hiện tại): Tổng thể hệ thống + Thiết bị đo ảo", size=10.8, fill="#0f172a", weight="700")}
    {txt(2097, 1326, "• Sheet 2: Khởi động/Chờ, Manual UP/DOWN & AUTO 1 chạm", size=10.8, fill="#0f172a")}
    {txt(2097, 1346, "• Sheet 3: Chống kẹt Anti-Pinch (+20mV/150ms, đảo 1s) & Limits", size=10.8, fill="#0f172a")}
    {txt(2097, 1366, "• Sheet 4: Hiệu chuẩn CAL Baseline (NVS) & Đo Timing (1/2,1/3,2/3)", size=10.8, fill="#0f172a")}
    {txt(2097, 1386, "• Sheet 5: Giọng nói Dual-Core (PTT+INMP441), Flask & MAX98357A", size=10.8, fill="#0f172a")}
    <line x1="2097" y1="1398" x2="2528" y2="1398" stroke="#bae6fd"/>
    {txt(2097, 1416, "Lưu ý Proteus VSM: ESP32-S3/BTS7960/I2S mô phỏng hành vi;", size=10.2, fill="#b45309", weight="700")}
    {txt(2097, 1434, "ACS712, Motor 12V, Switch, R1/R2 có mô hình mạch thực trong Proteus 8.", size=10.2, fill="#475569")}
  </g>''')

    # ==================== BOTTOM NETLIST SUMMARY & TITLE BLOCK ====================
    out.append(f'''<g>
    <rect x="64" y="1520" width="1845" height="148" fill="#ffffff" stroke="#1e293b" stroke-width="1.8"/>
    <rect x="64" y="1520" width="1845" height="24" fill="#1e293b"/>
    {txt(76, 1537, "BẢNG ĐẤU DÂY CHI TIẾT & THÔNG SỐ ĐỒNG BỘ (CONFIG.H + HARDWARE_WIRING_REFERENCE.MD + REV 2.1)", size=11.8, fill="#ffffff", weight="800")}
    <g font-size="10.8" fill="#0f172a">
      <text x="76" y="1562"><tspan font-weight="800" fill="#990000">+12V_BAT</tspan>: B1(+) → F1(Fuse) → SW1(1) | <tspan font-weight="800" fill="#990000">+12V_SW</tspan>: SW1(2) → MOD1(IN+) &amp; U3(IP+)</text>
      <text x="76" y="1581"><tspan font-weight="800" fill="#990000">+12V_MOT</tspan>: U3(IP-) → U4(B+) | <tspan font-weight="800" fill="#990000">M+/M-</tspan>: U4(M+, M-) → M1(1, 2)</text>
      <text x="76" y="1600"><tspan font-weight="800" fill="#b43d00">+5V_LOGIC</tspan>: MOD1(OUT+) → U1(5V), U3(VCC), U4(VCC), U6(VIN)</text>
      <text x="76" y="1619"><tspan font-weight="800" fill="#6b21a8">+3V3_ESP32</tspan>: U1(3V3) → U5(VDD) &amp; SW2(VREF) — Tuyệt đối không cấp 5V vào U5/GPIO</text>
      <text x="76" y="1638"><tspan font-weight="800" fill="#111827">GND_BUS</tspan>: B1(-), MOD1(IN-/OUT-), U3(GND), R2, U1(GND), U4(B-/GND), SW2..5, U5(GND,L/R), U6(GND)</text>
      <text x="76" y="1657"><tspan font-weight="800" fill="#b45309">KIỂM TRA THỰC TẾ</tspan>: R1=10Ω/R2=20Ω (2/3, đo kiểm dòng tải VIOUT), trị số Ampe F1, cầu trở SW2, mã ACS712 (5A/20A/30A).</text>

      <line x1="940" y1="1544" x2="940" y2="1668" stroke="#cbd5e1"/>
      <text x="954" y="1562"><tspan font-weight="800" fill="#006600">GPIO1</tspan> ← SW2(ADC_SIG) : Công tắc 4 nấc (ADC_11db)</text>
      <text x="954" y="1581"><tspan font-weight="800" fill="#006600">GPIO2</tspan> ← SW5(PTT_SIG) : Nút giọng nói NO (50ms)</text>
      <text x="954" y="1600"><tspan font-weight="800" fill="#006600">GPIO4..7</tspan> → U4(RPWM, LPWM, R_EN, L_EN) PWM=180</text>
      <text x="954" y="1619"><tspan font-weight="800" fill="#006600">GPIO8, 9</tspan> ← SW3(NC), SW4(NC) : Limit TOP/BOT</text>
      <text x="954" y="1638"><tspan font-weight="800" fill="#006600">GPIO10</tspan> ← ACS712 VIOUT qua R1=10Ω / R2=20Ω</text>
      <text x="954" y="1657"><tspan font-weight="800" fill="#006600">GPIO14..16</tspan> ↔ U5(SCK, WS, SD) : Micro INMP441</text>

      <line x1="1430" y1="1544" x2="1430" y2="1668" stroke="#cbd5e1"/>
      <text x="1444" y="1562"><tspan font-weight="800" fill="#006600">GPIO17</tspan> → U6(BCLK) : Speaker Bit Clock</text>
      <text x="1444" y="1581"><tspan font-weight="800" fill="#006600">GPIO18</tspan> → U6(LRC) : Speaker LR Clock</text>
      <text x="1444" y="1600"><tspan font-weight="800" fill="#006600">GPIO21</tspan> → U6(DIN) : Speaker Data (Vol 0.75)</text>
      <text x="1444" y="1619"><tspan font-weight="800" fill="#006600">SPK+ / -</tspan> → LS1(1, 2) : Loa 4Ω 3W (Voice-Only)</text>
      <text x="1444" y="1638"><tspan font-weight="800" fill="#dc2626">KHÔNG NỐI (NC)</tspan>: U4(R_IS, L_IS), U6(SD, GAIN)</text>
      <text x="1444" y="1657"><tspan font-weight="800" fill="#1d4ed8">ANTI-PINCH</tspan>: +20mV / 150ms / Reverse 1000ms</text>
    </g>
  </g>''')

    out.append(draw_title_block(
        "FORD TERRITORY SMART WINDOW — MASTER SIMULATION",
        "FT-WIN-PROT-SIM-01",
        "1 OF 5",
    ))
    out.append(svg_footer())
    return "\n".join(out)
