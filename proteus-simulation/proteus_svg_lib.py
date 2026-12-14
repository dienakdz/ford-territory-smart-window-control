"""
Reusable Proteus 8 ISIS Schematic & Virtual Instrument SVG Primitives.

Provides consistent Proteus-style symbols, color-coded buses, bridge hops,
virtual simulation instruments (Voltmeter, Ammeter, Logic Probe, Logic State,
Virtual Terminal, 4-Channel Digital Oscilloscope), and standard sheet frames
for the Ford Territory Smart Power Window Control simulation suite.
"""

from html import escape

SHEET_W = 2600
SHEET_H = 1720

# Proteus 8 ISIS & power-rail palette
PALETTE = {
    "bg": "#fafaf2",
    "grid_dot": "#cbd5c0",
    "grid_major": "#e5e8d8",
    "frame_outer": "#1e293b",
    "frame_inner": "#475569",
    "comp_fill": "#ffffcc",
    "comp_sub_fill": "#fffdf0",
    "comp_stroke": "#800000",
    "comp_title": "#000080",
    "pwr_12v": "#cc0000",
    "pwr_5v": "#d95300",
    "pwr_3v3": "#7e22ce",
    "gnd": "#111827",
    "sig": "#007700",
    "sig_active": "#16a34a",
    "sig_warn": "#d97706",
    "sig_fault": "#dc2626",
    "sig_dim": "#94a3b8",
    "wifi": "#4f46e5",
    "muted": "#64748b",
    "text": "#0f172a",
    "text_sub": "#334155",
}


def txt(
    x: float,
    y: float,
    content: str,
    size: float = 12,
    fill: str = "#0f172a",
    weight: str = "400",
    anchor: str = "start",
    family: str = "",
) -> str:
    """Render an escaped SVG <text> element."""
    fam_attr = f' font-family="{escape(family)}"' if family else ""
    w_attr = f' font-weight="{weight}"' if weight != "400" else ""
    a_attr = f' text-anchor="{anchor}"' if anchor != "start" else ""
    return (
        f'<text x="{x}" y="{y}" fill="{fill}" font-size="{size}"'
        f'{w_attr}{a_attr}{fam_attr}>{escape(content)}</text>'
    )


def svg_header(title: str = "Proteus 8 ISIS Schematic") -> str:
    """Return SVG root opening, defs (grid patterns & arrow markers), and Proteus frame."""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SHEET_W} {SHEET_H}" width="{SHEET_W}" height="{SHEET_H}" font-family="Consolas, Segoe UI, Arial, sans-serif">
  <title>{escape(title)}</title>
  <defs>
    <pattern id="proteus-grid" width="20" height="20" patternUnits="userSpaceOnUse">
      <circle cx="10" cy="10" r="0.9" fill="{PALETTE['grid_dot']}"/>
    </pattern>
    <pattern id="proteus-major" width="100" height="100" patternUnits="userSpaceOnUse">
      <path d="M 100 0 L 0 0 0 100" fill="none" stroke="{PALETTE['grid_major']}" stroke-width="1"/>
    </pattern>
    <marker id="arr-sig" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">
      <path d="M 0 1.5 L 9 5 L 0 8.5 z" fill="{PALETTE['sig']}"/>
    </marker>
    <marker id="arr-act" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5.5" markerHeight="5.5" orient="auto-start-reverse">
      <path d="M 0 1.5 L 9 5 L 0 8.5 z" fill="{PALETTE['sig_active']}"/>
    </marker>
    <marker id="arr-12v" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">
      <path d="M 0 1.5 L 9 5 L 0 8.5 z" fill="{PALETTE['pwr_12v']}"/>
    </marker>
    <marker id="arr-5v" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">
      <path d="M 0 1.5 L 9 5 L 0 8.5 z" fill="{PALETTE['pwr_5v']}"/>
    </marker>
    <marker id="arr-3v3" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">
      <path d="M 0 1.5 L 9 5 L 0 8.5 z" fill="{PALETTE['pwr_3v3']}"/>
    </marker>
    <marker id="arr-warn" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">
      <path d="M 0 1.5 L 9 5 L 0 8.5 z" fill="{PALETTE['sig_warn']}"/>
    </marker>
    <marker id="arr-cyan" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">
      <path d="M 0 1.5 L 9 5 L 0 8.5 z" fill="#0284c7"/>
    </marker>
    <marker id="arr-wifi" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">
      <path d="M 0 1.5 L 9 5 L 0 8.5 z" fill="{PALETTE['wifi']}"/>
    </marker>
  </defs>

  <rect width="{SHEET_W}" height="{SHEET_H}" fill="{PALETTE['bg']}"/>
  <rect width="{SHEET_W}" height="{SHEET_H}" fill="url(#proteus-major)"/>
  <rect width="{SHEET_W}" height="{SHEET_H}" fill="url(#proteus-grid)"/>

  <rect x="18" y="16" width="2564" height="1688" fill="none" stroke="{PALETTE['frame_outer']}" stroke-width="2.5"/>
  <rect x="42" y="38" width="2516" height="1644" fill="none" stroke="{PALETTE['frame_inner']}" stroke-width="1.5"/>

  <g fill="#334155" font-size="13" font-weight="700" text-anchor="middle">
    <text x="252" y="32">1</text><text x="671" y="32">2</text><text x="1090" y="32">3</text>
    <text x="1509" y="32">4</text><text x="1928" y="32">5</text><text x="2348" y="32">6</text>
    <text x="252" y="1698">1</text><text x="671" y="1698">2</text><text x="1090" y="1698">3</text>
    <text x="1509" y="1698">4</text><text x="1928" y="1698">5</text><text x="2348" y="1698">6</text>
    <text x="30" y="250">A</text><text x="30" y="660">B</text><text x="30" y="1070">C</text><text x="30" y="1480">D</text>
    <text x="2570" y="250">A</text><text x="2570" y="660">B</text><text x="2570" y="1070">C</text><text x="2570" y="1480">D</text>
  </g>
  <g stroke="#64748b" stroke-width="1">
    <line x1="461" y1="16" x2="461" y2="38"/><line x1="880" y1="16" x2="880" y2="38"/>
    <line x1="1300" y1="16" x2="1300" y2="38"/><line x1="1719" y1="16" x2="1719" y2="38"/>
    <line x1="2138" y1="16" x2="2138" y2="38"/>
    <line x1="461" y1="1682" x2="461" y2="1704"/><line x1="880" y1="1682" x2="880" y2="1704"/>
    <line x1="1300" y1="1682" x2="1300" y2="1704"/><line x1="1719" y1="1682" x2="1719" y2="1704"/>
    <line x1="2138" y1="1682" x2="2138" y2="1704"/>
    <line x1="18" y1="449" x2="42" y2="449"/><line x1="18" y1="860" x2="42" y2="860"/><line x1="18" y1="1271" x2="42" y2="1271"/>
    <line x1="2558" y1="449" x2="2582" y2="449"/><line x1="2558" y1="860" x2="2582" y2="860"/><line x1="2558" y1="1271" x2="2582" y2="1271"/>
  </g>
'''


def svg_footer() -> str:
    return "</svg>\n"


def gnd_symbol(x: float, y: float, color: str = "#111827") -> str:
    """Draw a standard 3-bar Proteus GND symbol dropping down from (x, y)."""
    return (
        f'<g stroke="{color}" stroke-width="2.4">'
        f'<line x1="{x}" y1="{y}" x2="{x}" y2="{y + 15}"/>'
        f'<line x1="{x - 14}" y1="{y + 15}" x2="{x + 14}" y2="{y + 15}"/>'
        f'<line x1="{x - 9}" y1="{y + 21}" x2="{x + 9}" y2="{y + 21}" stroke-width="2"/>'
        f'<line x1="{x - 4}" y1="{y + 27}" x2="{x + 4}" y2="{y + 27}" stroke-width="2"/>'
        f"</g>"
    )


def junction_dot(x: float, y: float, color: str = "#111827", r: float = 4.5) -> str:
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}"/>'


def sheet_banner(
    x: float,
    y: float,
    w: float,
    title: str,
    subtitle: str,
    badge: str,
    badge_bg: str = "#0284c7",
) -> str:
    """Top Proteus ISIS sheet header strip."""
    parts = [
        f'<rect x="{x}" y="{y}" width="{w}" height="62" rx="4" fill="#1e293b" stroke="#0f172a" stroke-width="1.8"/>',
        txt(x + 18, y + 26, title, size=17, fill="#ffffff", weight="800"),
        txt(x + 18, y + 48, subtitle, size=11.5, fill="#cbd5e1", weight="400"),
        f'<rect x="{x + w - 260}" y="{y + 13}" width="242" height="36" rx="6" fill="{badge_bg}"/>',
        txt(x + w - 139, y + 36, badge, size=12.5, fill="#ffffff", weight="800", anchor="middle"),
    ]
    return "\n  ".join(parts)


def draw_panel_box(
    x: float,
    y: float,
    w: float,
    h: float,
    title: str,
    status_badge: str,
    badge_color: str = "#16a34a",
    border_color: str = "#475569",
    badge_w: float = 223,
) -> str:
    """Draw a sub-simulation state container panel on multi-state sheets."""
    bx = x + w - badge_w - 12
    parts = [
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="#fcfcf6" stroke="{border_color}" stroke-width="2"/>',
        f'<rect x="{x}" y="{y}" width="{w}" height="36" rx="5" fill="#1e293b"/>',
        f'<rect x="{x}" y="{y + 26}" width="{w}" height="10" fill="#1e293b"/>',
        txt(x + 14, y + 24, title, size=13 if w > 500 else 11.5, fill="#ffffff", weight="800"),
        f'<rect x="{bx}" y="{y + 6}" width="{badge_w}" height="24" rx="4" fill="{badge_color}"/>',
        txt(bx + badge_w / 2, y + 22, status_badge, size=10.5, fill="#ffffff", weight="800", anchor="middle"),
    ]
    return "\n  ".join(parts)


def draw_voltmeter(
    x: float,
    y: float,
    ref: str,
    label: str,
    reading: str,
    accent: str = "#cc0000",
    w: float = 128,
    h: float = 64,
) -> str:
    """Proteus 8 DC Voltmeter instrument widget."""
    parts = [
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="#eef6ff" stroke="#1e40af" stroke-width="1.8"/>',
        f'<rect x="{x + 6}" y="{y + 22}" width="{w - 12}" height="24" rx="2" fill="#0f172a"/>',
        txt(x + 8, y + 15, f"{ref} (DC V)", size=10, fill="#1e3a8a", weight="800"),
        txt(x + w - 8, y + 15, "+V", size=10, fill=accent, weight="800", anchor="end"),
        txt(x + w / 2, y + 39, reading, size=13, fill="#38bdf8", weight="800", anchor="middle"),
        txt(x + w / 2, y + 58, label, size=9.5, fill="#334155", weight="700", anchor="middle"),
    ]
    return "\n  ".join(parts)


def draw_ammeter(
    x: float,
    y: float,
    ref: str,
    label: str,
    reading: str,
    accent: str = "#b45309",
    w: float = 128,
    h: float = 64,
) -> str:
    """Proteus 8 DC Ammeter instrument widget."""
    parts = [
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="#fffbeb" stroke="#b45309" stroke-width="1.8"/>',
        f'<rect x="{x + 6}" y="{y + 22}" width="{w - 12}" height="24" rx="2" fill="#0f172a"/>',
        txt(x + 8, y + 15, f"{ref} (DC A)", size=10, fill="#92400e", weight="800"),
        txt(x + w - 8, y + 15, "±A", size=10, fill=accent, weight="800", anchor="end"),
        txt(x + w / 2, y + 39, reading, size=13, fill="#facc15", weight="800", anchor="middle"),
        txt(x + w / 2, y + 58, label, size=9.5, fill="#334155", weight="700", anchor="middle"),
    ]
    return "\n  ".join(parts)


def draw_logic_probe(
    x: float,
    y: float,
    label: str,
    state: str,
    mode: str = "LOW",
    w: float = 110,
) -> str:
    """
    Proteus 8 LOGICPROBE badge.
    mode: 'LOW' (blue 0), 'HIGH' (red 1), 'PWM' (amber), 'OFF' (gray).
    """
    styles = {
        "LOW": ("#dbeafe", "#1d4ed8", "#1e3a8a"),
        "HIGH": ("#fee2e2", "#dc2626", "#991b1b"),
        "PWM": ("#fef3c7", "#d97706", "#92400e"),
        "OFF": ("#f1f5f9", "#64748b", "#475569"),
    }
    bg, stroke, fg = styles.get(mode, styles["OFF"])
    parts = [
        f'<rect x="{x}" y="{y}" width="{w}" height="24" rx="4" fill="{bg}" stroke="{stroke}" stroke-width="1.6"/>',
        f'<rect x="{x + 3}" y="{y + 3}" width="26" height="18" rx="3" fill="{stroke}"/>',
        txt(x + 16, y + 16, state, size=10.5, fill="#ffffff", weight="800", anchor="middle"),
        txt(x + 35, y + 16, label, size=9.8, fill=fg, weight="700"),
    ]
    return "\n  ".join(parts)


def draw_virtual_terminal(
    x: float,
    y: float,
    w: float,
    h: float,
    title: str,
    lines: list[tuple[str, str]],
) -> str:
    """
    Proteus 8 VIRTUAL TERMINAL (Serial Monitor UART0 115200 baud).
    lines: list of (color_hex, text_line)
    """
    parts = [
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5" fill="#0b1220" stroke="#334155" stroke-width="2"/>',
        f'<rect x="{x}" y="{y}" width="{w}" height="24" rx="4" fill="#1e293b"/>',
        txt(x + 10, y + 16, title, size=10.5, fill="#e2e8f0", weight="800"),
        txt(x + w - 10, y + 16, "115200 8N1", size=9.5, fill="#38bdf8", weight="700", anchor="end"),
    ]
    line_y = y + 42
    step = min(17, max(13, (h - 34) / max(len(lines), 1)))
    for color, content in lines:
        parts.append(txt(x + 10, line_y, content, size=10, fill=color, weight="600"))
        line_y += step
    return "\n  ".join(parts)


def draw_oscilloscope(
    x: float,
    y: float,
    w: float,
    h: float,
    title: str,
    traces: list[dict],
    markers: list[tuple[float, str, str]] | None = None,
    footer_note: str = "",
) -> str:
    """
    Proteus 8 DIGITAL OSCILLOSCOPE instrument panel.

    traces item dict:
      - label: str
      - color: str
      - points: list of (t_norm 0..1, v_norm 0..1 within channel band)
      - band_idx: int (0..N-1 from top)
      - scale: str
    markers: list of (t_norm 0..1, label, color)
    """
    parts = [
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="#091410" stroke="#1e293b" stroke-width="2.2"/>',
        f'<rect x="{x}" y="{y}" width="{w}" height="26" rx="5" fill="#1e293b"/>',
        txt(x + 12, y + 17, title, size=11, fill="#f8fafc", weight="800"),
        txt(x + w - 12, y + 17, "PROTEUS VSM DSO", size=9.5, fill="#4ade80", weight="700", anchor="end"),
    ]

    gx = x + 14
    gy = y + 36
    gw = w - 28
    gh = h - (62 if footer_note else 46)
    marker_band = 20 if markers else 4

    # Graticule grid
    parts.append(f'<rect x="{gx}" y="{gy}" width="{gw}" height="{gh}" fill="#06100c" stroke="#1f4d3a" stroke-width="1.2"/>')
    for i in range(1, 10):
        lx = gx + gw * i / 10.0
        parts.append(f'<line x1="{lx:.1f}" y1="{gy}" x2="{lx:.1f}" y2="{gy + gh}" stroke="#123024" stroke-width="1"/>')

    plot_top = gy + marker_band
    plot_h = max(gh - marker_band, 24)
    n_bands = max(len(traces), 1)
    band_h = plot_h / n_bands
    if markers:
        parts.append(f'<line x1="{gx}" y1="{plot_top:.1f}" x2="{gx + gw}" y2="{plot_top:.1f}" stroke="#1f4d3a" stroke-width="1"/>')
    for b in range(1, n_bands):
        ly = plot_top + b * band_h
        parts.append(f'<line x1="{gx}" y1="{ly:.1f}" x2="{gx + gw}" y2="{ly:.1f}" stroke="#1f4d3a" stroke-width="1" stroke-dasharray="4,3"/>')

    # Vertical phase markers (labels sit cleanly inside top marker_band)
    if markers:
        for item in markers:
            t_norm, mlabel, mcolor = item[0], item[1], item[2]
            m_anchor = item[3] if len(item) > 3 else ("end" if t_norm > 0.93 else "start")
            mx = gx + t_norm * gw
            parts.append(f'<line x1="{mx:.1f}" y1="{gy}" x2="{mx:.1f}" y2="{gy + gh}" stroke="{mcolor}" stroke-width="1.2" stroke-dasharray="4,3"/>')
            m_dx = -4 if m_anchor == "end" else 4
            parts.append(txt(mx + m_dx, gy + 13, mlabel, size=8.8, fill=mcolor, weight="700", anchor=m_anchor))

    # Traces
    for idx, tr in enumerate(traces):
        top_y = plot_top + idx * band_h + 16
        bot_y = plot_top + (idx + 1) * band_h - 6
        usable_h = max(bot_y - top_y, 10)
        pts_str = " ".join(
            f"{gx + tn * gw:.1f},{bot_y - vn * usable_h:.1f}"
            for tn, vn in tr["points"]
        )
        parts.append(f'<polyline points="{pts_str}" fill="none" stroke="{tr["color"]}" stroke-width="2.1" stroke-linejoin="round"/>')
        parts.append(txt(gx + 6, top_y - 3, f"{tr['label']}  [{tr['scale']}]", size=9.4, fill=tr["color"], weight="700"))

    if footer_note:
        parts.append(txt(x + 14, y + h - 8, footer_note, size=9.8, fill="#94a3b8", weight="600"))
    return "\n  ".join(parts)


def draw_motor_widget(
    x: float,
    y: float,
    w: float,
    h: float,
    ref: str,
    state: str,
    v_label: str,
    i_label: str,
    pwm_label: str,
) -> str:
    """
    Proteus DC Motor state widget.
    state: 'UP', 'DOWN', or 'STOP'
    """
    state_cfg = {
        "UP": ("#dcfce7", "#15803d", "↻ QUAY NÂNG (MOVING_UP)"),
        "DOWN": ("#dbeafe", "#1d4ed8", "↺ QUAY HẠ (MOVING_DOWN)"),
        "STOP": ("#f1f5f9", "#475569", "■ DỪNG (STOPPED)"),
    }
    bg, accent, st_txt = state_cfg.get(state, state_cfg["STOP"])
    cx = x + w * 0.74
    cy = y + h * 0.44
    r = min(w, h) * 0.175
    parts = [
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{PALETTE["comp_fill"]}" stroke="{PALETTE["comp_stroke"]}" stroke-width="2.1"/>',
        txt(x + 6, y - 6, f"{ref}  WINDOW_MOTOR_12V", size=11.8, fill=PALETTE["comp_title"], weight="800"),
        txt(x + 8, y + 26, "1: M+", size=10.5, fill="#800000", weight="700"),
        txt(x + 8, y + h - 36, "2: M-", size=10.5, fill="#800000", weight="700"),
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{bg}" stroke="{accent}" stroke-width="2.5"/>',
        txt(cx, cy + 7, "M", size=20, fill=accent, weight="800", anchor="middle"),
        f'<rect x="{x + 6}" y="{y + h - 26}" width="{w - 12}" height="20" rx="3" fill="{accent}"/>',
        txt(x + w / 2, y + h - 12, st_txt, size=9.5, fill="#ffffff", weight="800", anchor="middle"),
        txt(x + 8, y + 48, v_label, size=9.2, fill="#0f172a", weight="700"),
        txt(x + 8, y + 66, i_label, size=9.2, fill="#b45309", weight="700"),
        txt(x + 8, y + 84, pwm_label, size=9.2, fill="#334155", weight="600"),
    ]
    return "\n  ".join(parts)


def draw_title_block(
    title: str,
    doc_no: str,
    sheet_label: str,
    rev: str = "v2.1 (SIM)",
    date_str: str = "2026-11-29",
    firmware_ref: str = "main @ 83e038d (config.h)",
) -> str:
    """Classic Proteus 8 ISIS bottom-right Title Block (x=1926..2544, y=1520..1668)."""
    x, y, w, h = 1926, 1520, 618, 148
    parts = [
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{PALETTE["comp_fill"]}" stroke="#1e293b" stroke-width="2"/>',
        f'<line x1="{x}" y1="{y + 46}" x2="{x + w}" y2="{y + 46}" stroke="#1e293b" stroke-width="1.5"/>',
        f'<line x1="{x}" y1="{y + 84}" x2="{x + w}" y2="{y + 84}" stroke="#1e293b" stroke-width="1.5"/>',
        f'<line x1="{x}" y1="{y + 116}" x2="{x + w}" y2="{y + 116}" stroke="#1e293b" stroke-width="1.5"/>',
        f'<line x1="{x + 334}" y1="{y + 46}" x2="{x + 334}" y2="{y + h}" stroke="#1e293b" stroke-width="1.5"/>',
        f'<line x1="{x + 484}" y1="{y + 84}" x2="{x + 484}" y2="{y + h}" stroke="#1e293b" stroke-width="1.5"/>',
        txt(x + 10, y + 17, "TITLE", size=10.5, fill="#64748b", weight="700"),
        txt(x + w / 2, y + 36, title, size=14.2, fill="#0f172a", weight="800", anchor="middle"),
        txt(x + 10, y + 61, "DOCUMENT NO.", size=10, fill="#64748b"),
        txt(x + 10, y + 77, doc_no, size=12, fill="#000080", weight="700"),
        txt(x + 344, y + 61, "FIRMWARE REF", size=10, fill="#64748b"),
        txt(x + 344, y + 77, firmware_ref, size=11.5, fill="#000080", weight="700"),
        txt(x + 10, y + 98, "SOFTWARE / STYLE", size=10, fill="#64748b"),
        txt(x + 10, y + 111, "Proteus 8 Professional ISIS Simulation", size=11.5, fill="#0f172a", weight="700"),
        txt(x + 344, y + 98, "DATE", size=10, fill="#64748b"),
        txt(x + 344, y + 111, date_str, size=11.5, fill="#0f172a", weight="700"),
        txt(x + 494, y + 98, "REV", size=10, fill="#64748b"),
        txt(x + 494, y + 111, rev, size=11.5, fill="#800000", weight="800"),
        txt(x + 10, y + 130, "POWER RAILS", size=10, fill="#64748b"),
        txt(x + 10, y + 143, "+12V_BAT / -F1 / +12V_MOT / +5V_LM2596 / +3V3", size=10.8, fill="#0f172a", weight="700"),
        txt(x + 344, y + 130, "ACTIVE GPIOS", size=10, fill="#64748b"),
        txt(x + 344, y + 143, "15 Signal GPIOs", size=11, fill="#006600", weight="700"),
        txt(x + 494, y + 130, "SHEET", size=10, fill="#64748b"),
        txt(x + 494, y + 143, sheet_label, size=11, fill="#0f172a", weight="700"),
    ]
    return "\n  ".join(parts)
