"""
AutoCAD DXF R2010 (AC1024) Schematic Generator — IEC 60617 / TCVN Standard Style
Project: Ford Territory Smart Power Window Control (ESP32-S3 + BTS7960 + ACS712 + Voice/Speaker)
Sheet: ISO A3 Landscape (420mm x 297mm), 1 unit = 1 mm, TCVN 20mm binding margin
Plot Style: Standard AutoCAD layers (colored on CAD screen; plots crisp monochrome via monochrome.ctb)
"""

from pathlib import Path
import ezdxf
from ezdxf.enums import TextEntityAlignment


# Standard AutoCAD Electrical Layer Table (ACI colors for Model Space + ISO lineweights for Monochrome Print)
LAYER_SPECS = [
    ("BORDER", 7, 50, "CONTINUOUS"),        # Outer TCVN frame & title block (0.50mm)
    ("GRID_TICK", 8, 18, "CONTINUOUS"),     # Zone markers & internal divider lines (0.18mm)
    ("ENCLOSURE", 4, 25, "DASHDOT_CAD"),    # Control box dashed-dot boundary (0.25mm)
    ("WIRES_PWR", 1, 50, "CONTINUOUS"),     # +12V_BAT, +12V_SW, +12V_MOT, M+/M- (0.50mm heavy)
    ("WIRES_REG", 2, 35, "CONTINUOUS"),     # +5V_DC (LM2596) & +3V3_DC rails (0.35mm medium)
    ("WIRES_GND", 7, 40, "CONTINUOUS"),     # 0V / GND reference bus & returns (0.40mm)
    ("WIRES_CTRL", 3, 25, "CONTINUOUS"),    # Signal, ADC, PWM, I2S, Speaker wires (0.25mm)
    ("WIRES_NET", 5, 20, "DASHED_CAD"),     # Wireless / LAN interface link (0.20mm dashed)
    ("SYMS", 7, 35, "CONTINUOUS"),          # IEC 60617 component symbols & terminal circles (0.35mm)
    ("TAGS", 4, 25, "CONTINUOUS"),          # IEC tags (-A1, -K, -S1, -X1) & pin numbers (0.25mm)
    ("WIRE_NO", 6, 18, "CONTINUOUS"),       # Inline wire numbers & net names (0.18mm)
    ("DESC", 7, 18, "CONTINUOUS"),          # BOM table, technical notes & title block text (0.18mm)
]


def setup_document():
    doc = ezdxf.new("R2010", setup=True)
    doc.units = ezdxf.units.MM
    doc.header["$INSUNITS"] = 4
    doc.header["$MEASUREMENT"] = 1
    doc.header["$LTSCALE"] = 1.0

    if "DASHED_CAD" not in doc.linetypes:
        doc.linetypes.add("DASHED_CAD", pattern=[3.2, 2.0, -1.2])
    if "DASHDOT_CAD" not in doc.linetypes:
        doc.linetypes.add("DASHDOT_CAD", pattern=[6.5, 4.0, -1.0, 0.5, -1.0])

    # Standard Unicode TTF fonts for full Vietnamese engineering text in AutoCAD 2022
    if "CAD_TXT" not in doc.styles:
        doc.styles.add("CAD_TXT", font="arial.ttf")
    if "CAD_BOLD" not in doc.styles:
        doc.styles.add("CAD_BOLD", font="arialbd.ttf")

    for name, color, lw, ltype in LAYER_SPECS:
        if name in doc.layers:
            lyr = doc.layers.get(name)
            lyr.color = color
            lyr.dxf.lineweight = lw
            lyr.dxf.linetype = ltype
        else:
            doc.layers.add(name, color=color, lineweight=lw, linetype=ltype)

    return doc


def add_rect(msp, x1, y1, x2, y2, layer):
    pts = [(x1, y1), (x2, y1), (x2, y2), (x1, y2)]
    msp.add_lwpolyline(pts, close=True, dxfattribs={"layer": layer})


def add_line(msp, x1, y1, x2, y2, layer):
    msp.add_line((x1, y1), (x2, y2), dxfattribs={"layer": layer})


def add_poly(msp, pts, layer):
    msp.add_lwpolyline(pts, close=False, dxfattribs={"layer": layer})


def add_dot(msp, x, y, r, layer):
    hatch = msp.add_hatch(dxfattribs={"layer": layer})
    edge_path = hatch.paths.add_edge_path()
    edge_path.add_arc(center=(x, y), radius=r, start_angle=0, end_angle=360)


def add_arrow(msp, x, y, direction, layer, size=1.6):
    h = size * 0.45
    if direction == "R":
        pts = [(x, y), (x - size, y + h), (x - size, y - h)]
    elif direction == "L":
        pts = [(x, y), (x + size, y + h), (x + size, y - h)]
    elif direction == "U":
        pts = [(x, y), (x - h, y - size), (x + h, y - size)]
    else:
        pts = [(x, y), (x - h, y + size), (x + h, y + size)]
    msp.add_solid(pts, dxfattribs={"layer": layer})


def add_hop_v(msp, x, y_cross, y_start, y_end, layer, r=1.3):
    if y_start > y_end:
        add_line(msp, x, y_start, x, y_cross + r, layer)
        msp.add_arc((x, y_cross), radius=r, start_angle=-90, end_angle=90, dxfattribs={"layer": layer})
        add_line(msp, x, y_cross - r, x, y_end, layer)
    else:
        add_line(msp, x, y_start, x, y_cross - r, layer)
        msp.add_arc((x, y_cross), radius=r, start_angle=-90, end_angle=90, dxfattribs={"layer": layer})
        add_line(msp, x, y_cross + r, x, y_end, layer)


def add_hop_h(msp, y, x_cross, x_start, x_end, layer, r=1.3):
    if x_start > x_end:
        add_line(msp, x_start, y, x_cross + r, y, layer)
        msp.add_arc((x_cross, y), radius=r, start_angle=0, end_angle=180, dxfattribs={"layer": layer})
        add_line(msp, x_cross - r, y, x_end, y, layer)
    else:
        add_line(msp, x_start, y, x_cross - r, y, layer)
        msp.add_arc((x_cross, y), radius=r, start_angle=0, end_angle=180, dxfattribs={"layer": layer})
        add_line(msp, x_cross + r, y, x_end, y, layer)


def add_text(msp, text, x, y, height, layer="DESC", align=TextEntityAlignment.LEFT, bold=False):
    style = "CAD_BOLD" if bold else "CAD_TXT"
    ent = msp.add_text(text, dxfattribs={"layer": layer, "style": style, "height": height})
    ent.set_placement((x, y), align=align)
    return ent


def add_iec_gnd(msp, x, y, label=None, layer="WIRES_GND"):
    """IEC 60617 Noiseless / Functional Earth & 0V reference bar."""
    add_line(msp, x, y, x, y - 2.6, layer)
    add_line(msp, x - 2.4, y - 2.6, x + 2.4, y - 2.6, layer)
    add_line(msp, x - 1.6, y - 3.5, x + 1.6, y - 3.5, layer)
    add_line(msp, x - 0.8, y - 4.4, x + 0.8, y - 4.4, layer)
    if label:
        add_text(msp, label, x, y - 6.2, 1.5, "WIRE_NO", TextEntityAlignment.CENTER, bold=True)


def add_iec_0v_bar(msp, x, y, label="0V", layer="WIRES_GND"):
    """IEC 0V reference bar (used for isolated local return cross-ref)."""
    add_line(msp, x, y, x, y - 2.2, layer)
    msp.add_lwpolyline([(x - 2.2, y - 2.2), (x + 2.2, y - 2.2)], dxfattribs={"layer": layer, "const_width": 0.45})
    add_text(msp, label, x, y - 4.2, 1.45, "WIRE_NO", TextEntityAlignment.CENTER, bold=True)


def add_terminal(msp, x, y, num_str, align="L"):
    """IEC 60617 Terminal Block Circle (radius 1.2mm) with terminal index."""
    msp.add_circle((x, y), 1.2, dxfattribs={"layer": "SYMS"})
    if align == "L":
        add_text(msp, num_str, x - 1.7, y + 1.4, 1.35, "TAGS", TextEntityAlignment.RIGHT, bold=True)
    elif align == "R":
        add_text(msp, num_str, x + 1.7, y + 1.4, 1.35, "TAGS", TextEntityAlignment.LEFT, bold=True)
    else:
        add_text(msp, num_str, x, y + 1.6, 1.35, "TAGS", TextEntityAlignment.CENTER, bold=True)


def draw_iso_tcvn_frame(msp):
    """ISO 5457 / TCVN 7285 A3 Sheet: 20mm left binding margin, 5mm outer margins, zone grid."""
    add_rect(msp, 0, 0, 420, 297, "GRID_TICK")
    # Outer zone grid boundary (left 20mm, top/right/bottom 5mm)
    add_rect(msp, 20, 5, 415, 292, "GRID_TICK")
    # Main drawing border (inner 5mm zone strip -> 25..410, 10..287)
    add_rect(msp, 25, 10, 410, 287, "BORDER")

    # 8 columns (1..8) across 385mm
    col_w = 385.0 / 8.0
    for i in range(1, 8):
        x = 25 + i * col_w
        add_line(msp, x, 287, x, 292, "GRID_TICK")
        add_line(msp, x, 5, x, 10, "GRID_TICK")
    for i in range(8):
        cx = 25 + (i + 0.5) * col_w
        add_text(msp, str(i + 1), cx, 289.5, 2.0, "DESC", TextEntityAlignment.MIDDLE_CENTER, bold=True)
        add_text(msp, str(i + 1), cx, 7.5, 2.0, "DESC", TextEntityAlignment.MIDDLE_CENTER, bold=True)

    # 6 rows (A..F from top to bottom) across 277mm
    row_h = 277.0 / 6.0
    for j in range(1, 6):
        y = 10 + j * row_h
        add_line(msp, 20, y, 25, y, "GRID_TICK")
        add_line(msp, 410, y, 415, y, "GRID_TICK")
    for j, lbl in enumerate(["F", "E", "D", "C", "B", "A"]):
        cy = 10 + (j + 0.5) * row_h
        add_text(msp, lbl, 22.5, cy, 2.0, "DESC", TextEntityAlignment.MIDDLE_CENTER, bold=True)
        add_text(msp, lbl, 412.5, cy, 2.0, "DESC", TextEntityAlignment.MIDDLE_CENTER, bold=True)


def draw_iec_symbols_and_circuit(msp):
    # =========================================================================
    # ENCLOSURE BOUNDARY (TỦ / MẠCH ĐIỀU KHIỂN TRUNG TÂM)
    # =========================================================================
    add_rect(msp, 114, 70, 314, 273, "ENCLOSURE")
    add_text(msp, "KHỐI MẠCH ĐIỀU KHIỂN TRUNG TÂM (CONTROLLER PCB / ENCLOSURE)", 214, 274.5, 1.85, "TAGS", TextEntityAlignment.CENTER, bold=True)

    # =========================================================================
    # 1. TOP & BOTTOM POWER RAILS (12V_BAT, 12V_SW, 5V_DC, 3V3_DC, 0V/GND)
    # =========================================================================
    # --- Bottom 0V / GND Bus (y=74) & Top 0V Return Bus (y=280) ---
    # Left 0V Spine at x=33 connecting Top 0V Bus (y=280) and Bottom 0V Bus (y=74)
    add_poly(msp, [(33, 280), (33, 74), (308, 74)], "WIRES_GND")
    add_line(msp, 33, 280, 266, 280, "WIRES_GND")
    # Right GND return from BTS7960 -A2 routed down far right x=400 outside M1 & H1
    add_poly(msp, [(308, 74), (400, 74), (400, 134), (314, 134)], "WIRES_GND")
    add_dot(msp, 33, 256, 0.75, "WIRES_GND")
    add_dot(msp, 33, 74, 0.75, "WIRES_GND")
    add_iec_gnd(msp, 42, 74, "0V / GND")
    add_dot(msp, 42, 74, 0.75, "WIRES_GND")
    add_text(msp, "W00: 0V / GND (MASS CHUNG)", 58, 75.5, 1.65, "WIRE_NO", bold=True)

    # --- -G1: 12V Battery (x=42..52, y=249..263) ---
    add_line(msp, 33, 256, 43, 256, "WIRES_GND")
    msp.add_lwpolyline([(43, 253), (43, 259)], dxfattribs={"layer": "SYMS", "const_width": 0.7})
    add_line(msp, 46, 249, 46, 263, "SYMS")
    add_line(msp, 46, 256, 49, 256, "SYMS")
    msp.add_lwpolyline([(49, 253), (49, 259)], dxfattribs={"layer": "SYMS", "const_width": 0.7})
    add_line(msp, 52, 249, 52, 263, "SYMS")
    add_line(msp, 52, 256, 70, 256, "WIRES_PWR")
    add_text(msp, "-G1", 47.5, 265.2, 1.9, "TAGS", TextEntityAlignment.CENTER, bold=True)
    add_text(msp, "12V DC", 47.5, 246.2, 1.55, "DESC", TextEntityAlignment.CENTER)
    add_text(msp, "-", 41.2, 257.6, 1.7, "TAGS", bold=True)
    add_text(msp, "+", 53.5, 257.6, 1.7, "TAGS", bold=True)
    add_text(msp, "W01 (+12V_BAT)", 62.5, 260.0, 1.35, "WIRE_NO", TextEntityAlignment.CENTER)

    # --- -S1: Ignition Key Switch (IEC SPST NO + Key Handle, x=70..94, y=256) ---
    msp.add_circle((71, 256), 0.7, dxfattribs={"layer": "SYMS"})
    add_line(msp, 71.6, 256.3, 86, 261.2, "SYMS")
    msp.add_circle((87, 256), 0.7, dxfattribs={"layer": "SYMS"})
    # Dashed mechanical linkage to key actuator
    add_line(msp, 79, 259, 79, 266, "WIRES_NET")
    add_poly(msp, [(75, 266), (83, 266), (83, 269), (75, 269), (75, 266)], "SYMS")
    add_line(msp, 87.7, 256, 112.8, 256, "WIRES_PWR")
    add_text(msp, "-S1", 79, 270.8, 1.85, "TAGS", TextEntityAlignment.CENTER, bold=True)
    add_text(msp, "Khóa điện", 79, 251.5, 1.45, "DESC", TextEntityAlignment.CENTER)

    # --- Terminal -X1:1 (+12V_SW entering enclosure at x=114, y=256) ---
    add_terminal(msp, 114, 256, "-X1:1", "L")
    add_line(msp, 115.2, 256, 248, 256, "WIRES_PWR")   # Main +12V_SW Bus
    add_text(msp, "W02 (+12V_SW)", 196, 257.6, 1.6, "WIRE_NO", TextEntityAlignment.CENTER, bold=True)

    # --- -T1: LM2596 DC/DC Converter (IEC =/= Symbol, x=132..166, y=230..248) ---
    add_line(msp, 138, 256, 138, 248, "WIRES_PWR")
    add_dot(msp, 138, 256, 0.75, "WIRES_PWR")
    add_rect(msp, 128, 230, 166, 248, "SYMS")
    # IEC DC/DC diagonal & '=' symbols
    add_line(msp, 128, 230, 166, 248, "GRID_TICK")
    add_line(msp, 133, 243, 139, 243, "SYMS")
    add_line(msp, 133, 241.5, 139, 241.5, "SYMS")
    add_line(msp, 155, 235.5, 161, 235.5, "SYMS")
    add_line(msp, 155, 234, 161, 234, "SYMS")
    add_text(msp, "-T1", 128, 249.4, 1.85, "TAGS", bold=True)
    add_text(msp, "LM2596 (12V→5V)", 147, 226.8, 1.45, "DESC", TextEntityAlignment.CENTER)
    add_text(msp, "IN+", 139.2, 245.5, 1.4, "TAGS", bold=True)
    add_text(msp, "IN-", 149.2, 245.5, 1.4, "TAGS", bold=True)
    add_text(msp, "OUT-", 158.8, 245.5, 1.4, "TAGS", bold=True)
    add_text(msp, "OUT+", 164.5, 236, 1.4, "TAGS", TextEntityAlignment.MIDDLE_RIGHT, bold=True)
    # -T1 GND returns up to Top 0V Bus y=280 (hopping over +12V_SW y=256)
    add_hop_v(msp, 148, 256, 248, 280, "WIRES_GND", r=1.3)
    add_hop_v(msp, 157, 256, 248, 280, "WIRES_GND", r=1.3)
    add_dot(msp, 148, 280, 0.75, "WIRES_GND")
    add_dot(msp, 157, 280, 0.75, "WIRES_GND")

    # --- +5V_DC Bus (y=236, x=166..304) ---
    add_line(msp, 166, 236, 304, 236, "WIRES_REG")
    add_text(msp, "W03 (+5V_DC)", 181, 237.6, 1.5, "WIRE_NO", TextEntityAlignment.CENTER, bold=True)
    # Drop 1 -> -A1 (ESP32 5V/VIN at x=196)
    add_line(msp, 196, 236, 196, 214, "WIRES_REG")
    add_dot(msp, 196, 236, 0.75, "WIRES_REG")
    # Drop 2 -> -B1 (ACS712 VCC at x=276)
    add_line(msp, 276, 236, 276, 244, "WIRES_REG")
    add_dot(msp, 276, 236, 0.75, "WIRES_REG")
    # Drop 3 -> -A2 (BTS7960 VCC at x=298) & -A3 (MAX98357A VIN at x=304)
    add_line(msp, 298, 236, 298, 198, "WIRES_REG")
    add_dot(msp, 298, 236, 0.75, "WIRES_REG")
    add_poly(msp, [(304, 236), (304, 128), (298, 128), (298, 122)], "WIRES_REG")

    # --- -B1: ACS712 Hall Current Sensor (x=248..284, y=244..266) ---
    add_rect(msp, 248, 244, 284, 266, "SYMS")
    # IEC Hall/CT internal line + sensing loop
    add_line(msp, 248, 256, 284, 256, "WIRES_PWR")
    msp.add_circle((266, 256), 3.4, dxfattribs={"layer": "SYMS"})
    add_text(msp, "I>", 266, 256, 1.8, "TAGS", TextEntityAlignment.MIDDLE_CENTER, bold=True)
    add_text(msp, "-B1", 248, 267.4, 1.85, "TAGS", bold=True)
    add_text(msp, "ACS712", 256, 267.4, 1.6, "DESC", bold=True)
    add_text(msp, "IP+", 249.5, 257.6, 1.4, "TAGS", bold=True)
    add_text(msp, "IP-", 282.5, 257.6, 1.4, "TAGS", TextEntityAlignment.RIGHT, bold=True)
    add_text(msp, "GND", 266, 263.2, 1.35, "TAGS", TextEntityAlignment.CENTER, bold=True)
    add_text(msp, "VCC", 276, 245.5, 1.35, "TAGS", TextEntityAlignment.CENTER, bold=True)
    add_text(msp, "VIOUT", 256, 245.5, 1.35, "TAGS", TextEntityAlignment.CENTER, bold=True)
    add_line(msp, 266, 266, 266, 280, "WIRES_GND")
    add_dot(msp, 266, 280, 0.75, "WIRES_GND")
    # IP- -> +12V_MOT -> -A2 B+ (x=290, y=256..198)
    add_poly(msp, [(284, 256), (290, 256), (290, 198)], "WIRES_PWR")
    add_text(msp, "W04 (+12V_MOT)", 288.5, 224, 1.45, "WIRE_NO", TextEntityAlignment.RIGHT, bold=True)

    # --- -R1, -R2: IEC Rectangular Voltage Divider (ACS712 -> GPIO10) ---
    # VIOUT drops at x=256, hops over +5V bus y=236
    add_hop_v(msp, 256, 236, 244, 231, "WIRES_CTRL", r=1.3)
    add_rect(msp, 254, 221, 258, 231, "SYMS")   # IEC Resistor -R1 (4x10mm)
    add_text(msp, "-R1", 252.8, 226, 1.6, "TAGS", TextEntityAlignment.MIDDLE_RIGHT, bold=True)
    add_line(msp, 256, 221, 256, 206, "WIRES_CTRL")
    add_dot(msp, 256, 206, 0.7, "WIRES_CTRL")
    add_line(msp, 256, 206, 226, 206, "WIRES_CTRL")
    add_arrow(msp, 226, 206, "L", "WIRES_CTRL")
    add_text(msp, "W10 (ACS_ADC ≤3.3V)", 241, 207.5, 1.45, "WIRE_NO", TextEntityAlignment.CENTER, bold=True)
    add_line(msp, 256, 206, 262, 206, "WIRES_CTRL")
    add_rect(msp, 262, 204, 272, 208, "SYMS")   # IEC Resistor -R2 (10x4mm)
    add_text(msp, "-R2", 267, 209.5, 1.6, "TAGS", TextEntityAlignment.CENTER, bold=True)
    add_text(msp, "(Chia áp)", 267, 213.2, 1.35, "DESC", TextEntityAlignment.CENTER)
    add_line(msp, 272, 206, 279, 206, "WIRES_GND")
    add_iec_0v_bar(msp, 279, 206, "0V")

    # =========================================================================
    # 2. CONTROLLER -A1 (ESP32-S3 N16R8) & +3.3V RAIL
    # =========================================================================
    add_rect(msp, 168, 82, 226, 214, "SYMS")
    # Right-aligned cleanly at x=226 (to the right of 5V wire x=196)
    add_text(msp, "-A1  ESP32-S3 N16R8", 226, 215.5, 1.8, "TAGS", TextEntityAlignment.RIGHT, bold=True)

    # Top pins on -A1
    add_text(msp, "3V3", 184, 211.0, 1.45, "TAGS", TextEntityAlignment.CENTER, bold=True)
    add_text(msp, "5V/VIN", 196, 211.0, 1.45, "TAGS", TextEntityAlignment.CENTER, bold=True)
    add_text(msp, "USB(Ngắt 5V!)", 214, 211.0, 1.3, "DESC", TextEntityAlignment.CENTER)
    add_line(msp, 168, 209.5, 226, 209.5, "GRID_TICK")

    # +3V3_DC Bus from -A1 (184, 214) -> (184, 222) -> -X2:1 (114, 222) -> x=39 down to -S2 & -B2
    add_poly(msp, [(184, 214), (184, 222), (39, 222), (39, 108), (48, 108)], "WIRES_REG")
    add_terminal(msp, 114, 222, "-X2:1", "L")
    add_line(msp, 39, 202, 48, 202, "WIRES_REG")
    add_dot(msp, 39, 202, 0.7, "WIRES_REG")
    add_text(msp, "W05 (+3V3_DC)", 148, 223.8, 1.5, "WIRE_NO", TextEntityAlignment.CENTER, bold=True)

    # Center internal architecture text (break vertical divider lines cleanly around CORE 1 / CORE 0 band)
    add_line(msp, 194, 88, 194, 134, "GRID_TICK")
    add_line(msp, 194, 142, 194, 209.5, "GRID_TICK")
    add_line(msp, 200, 88, 200, 134, "GRID_TICK")
    add_line(msp, 200, 142, 200, 209.5, "GRID_TICK")
    add_text(msp, "CORE 1 / CORE 0", 197, 138, 1.35, "DESC", TextEntityAlignment.CENTER, bold=True)
    left_pins = [
        ("GPIO1", "SW_ADC", 196),
        ("GPIO8", "LIM_TOP", 170),
        ("GPIO9", "LIM_BOT", 148),
        ("GPIO2", "PTT_IN", 126),
        ("GPIO14", "I2S_SCK", 108),
        ("GPIO15", "I2S_WS", 98),
        ("GPIO16", "I2S_SD", 88),
    ]
    for gpio, fn, py in left_pins:
        add_text(msp, gpio, 169.5, py, 1.5, "TAGS", TextEntityAlignment.MIDDLE_LEFT, bold=True)
        add_text(msp, fn, 192.5, py, 1.3, "DESC", TextEntityAlignment.MIDDLE_RIGHT)

    right_pins = [
        ("GPIO10", "ACS_ADC", 206),
        ("GPIO4", "RPWM", 190),
        ("GPIO5", "LPWM", 180),
        ("GPIO6", "R_EN", 170),
        ("GPIO7", "L_EN", 160),
        ("GPIO17", "SPK_CLK", 114),
        ("GPIO18", "SPK_LRC", 104),
        ("GPIO21", "SPK_DIN", 94),
    ]
    for gpio, fn, py in right_pins:
        add_text(msp, gpio, 224.5, py, 1.5, "TAGS", TextEntityAlignment.MIDDLE_RIGHT, bold=True)
        add_text(msp, fn, 201.5, py, 1.3, "DESC", TextEntityAlignment.MIDDLE_LEFT)

    # Bottom GND on -A1
    add_text(msp, "GND", 184, 84.2, 1.45, "TAGS", TextEntityAlignment.CENTER, bold=True)
    add_line(msp, 184, 82, 184, 74, "WIRES_GND")
    add_dot(msp, 184, 74, 0.75, "WIRES_GND")

    # =========================================================================
    # 3. LEFT FIELD INPUTS (-S2..S5, -B2) & TERMINAL BLOCK -X2
    # =========================================================================
    # -S2: 4-Mode Window Switch (x=48..100, y=184..206)
    add_rect(msp, 48, 184, 100, 206, "SYMS")
    add_text(msp, "-S2", 48, 207.4, 1.85, "TAGS", bold=True)
    add_text(msp, "Công tắc kính 4 nấc", 56, 207.4, 1.45, "DESC")
    add_text(msp, "VREF", 49.2, 202, 1.35, "TAGS", TextEntityAlignment.MIDDLE_LEFT, bold=True)
    add_text(msp, "GND", 49.2, 188, 1.35, "TAGS", TextEntityAlignment.MIDDLE_LEFT, bold=True)
    add_text(msp, "SIG", 98.8, 196, 1.35, "TAGS", TextEntityAlignment.MIDDLE_RIGHT, bold=True)
    # Multi-step resistor divider icon inside -S2
    add_rect(msp, 61, 186, 89, 204, "GRID_TICK")
    add_text(msp, "REL:≥2850 | UP:2250-2800", 75, 200.0, 1.25, "DESC", TextEntityAlignment.CENTER)
    add_text(msp, "A_UP:1400-2050 | DN:550-1150", 75, 195.8, 1.25, "DESC", TextEntityAlignment.CENTER)
    add_text(msp, "A_DN:≤280mV (Cầu trở)", 75, 191.6, 1.25, "DESC", TextEntityAlignment.CENTER)
    add_text(msp, "CAL: A_DN 2s→REL→A_UP 2s", 75, 187.4, 1.2, "DESC", TextEntityAlignment.CENTER, bold=True)
    add_hop_h(msp, 188, 39, 48, 33, "WIRES_GND", r=1.3)
    add_dot(msp, 33, 188, 0.75, "WIRES_GND")
    add_line(msp, 100, 196, 112.8, 196, "WIRES_CTRL")
    add_terminal(msp, 114, 196, "-X2:2", "L")
    add_line(msp, 115.2, 196, 168, 196, "WIRES_CTRL")
    add_arrow(msp, 168, 196, "R", "WIRES_CTRL")
    add_text(msp, "W06 (SW_ADC)", 141, 197.6, 1.45, "WIRE_NO", TextEntityAlignment.CENTER, bold=True)

    # -S3: LIMIT_TOP (IEC NC Roller Limit Switch Symbol, x=48..100, y=164..177)
    add_line(msp, 33, 170, 37.7, 170, "WIRES_GND")
    add_hop_h(msp, 170, 39, 48, 33, "WIRES_GND", r=1.3)
    add_dot(msp, 33, 170, 0.75, "WIRES_GND")
    add_line(msp, 48, 170, 62, 170, "SYMS")
    msp.add_circle((62.8, 170), 0.7, dxfattribs={"layer": "SYMS"})
    # IEC NC contact: fixed bar slightly below, moving blade touching underside (closes to GND)
    add_line(msp, 62.8, 170.5, 76, 169.2, "SYMS")
    add_line(msp, 76, 167.5, 76, 170.5, "SYMS")
    msp.add_circle((76.8, 170), 0.7, dxfattribs={"layer": "SYMS"})
    # IEC mechanical roller cam actuator on top
    add_line(msp, 69.5, 170, 69.5, 174.2, "WIRES_NET")
    msp.add_circle((69.5, 175.4), 1.2, dxfattribs={"layer": "SYMS"})
    add_line(msp, 77.5, 170, 112.8, 170, "WIRES_CTRL")
    add_text(msp, "-S3", 52, 174.5, 1.8, "TAGS", bold=True)
    add_text(msp, "LIMIT_TOP (NC)", 86, 174.5, 1.45, "DESC", bold=True)
    add_text(msp, "Thường đóng LOW • Chạm đỉnh HIGH", 74, 163.5, 1.3, "DESC", TextEntityAlignment.CENTER)
    add_terminal(msp, 114, 170, "-X2:3", "L")
    add_line(msp, 115.2, 170, 168, 170, "WIRES_CTRL")
    add_arrow(msp, 168, 170, "R", "WIRES_CTRL")
    add_text(msp, "W07 (LIM_TOP)", 141, 171.6, 1.45, "WIRE_NO", TextEntityAlignment.CENTER, bold=True)

    # -S4: LIMIT_BOTTOM (IEC NC Roller Limit Switch Symbol, y=148)
    add_hop_h(msp, 148, 39, 48, 33, "WIRES_GND", r=1.3)
    add_dot(msp, 33, 148, 0.75, "WIRES_GND")
    add_line(msp, 48, 148, 62, 148, "SYMS")
    msp.add_circle((62.8, 148), 0.7, dxfattribs={"layer": "SYMS"})
    add_line(msp, 62.8, 148.5, 76, 147.2, "SYMS")
    add_line(msp, 76, 145.5, 76, 148.5, "SYMS")
    msp.add_circle((76.8, 148), 0.7, dxfattribs={"layer": "SYMS"})
    add_line(msp, 69.5, 148, 69.5, 152.2, "WIRES_NET")
    msp.add_circle((69.5, 153.4), 1.2, dxfattribs={"layer": "SYMS"})
    add_line(msp, 77.5, 148, 112.8, 148, "WIRES_CTRL")
    add_text(msp, "-S4", 52, 152.5, 1.8, "TAGS", bold=True)
    add_text(msp, "LIMIT_BOT (NC)", 86, 152.5, 1.45, "DESC", bold=True)
    add_text(msp, "Thường đóng LOW • Chạm đáy HIGH", 74, 141.5, 1.3, "DESC", TextEntityAlignment.CENTER)
    add_terminal(msp, 114, 148, "-X2:4", "L")
    add_line(msp, 115.2, 148, 168, 148, "WIRES_CTRL")
    add_arrow(msp, 168, 148, "R", "WIRES_CTRL")
    add_text(msp, "W08 (LIM_BOT)", 141, 149.6, 1.45, "WIRE_NO", TextEntityAlignment.CENTER, bold=True)

    # -S5: VOICE PTT (IEC NO Pushbutton Symbol, y=126)
    add_hop_h(msp, 126, 39, 48, 33, "WIRES_GND", r=1.3)
    add_dot(msp, 33, 126, 0.75, "WIRES_GND")
    add_line(msp, 48, 126, 62, 126, "SYMS")
    msp.add_circle((62.8, 126), 0.7, dxfattribs={"layer": "SYMS"})
    add_line(msp, 62.8, 128.8, 76.8, 128.8, "SYMS")
    add_line(msp, 69.8, 128.8, 69.8, 132.5, "WIRES_NET")
    add_poly(msp, [(67.3, 133.5), (67.3, 132.5), (72.3, 132.5), (72.3, 133.5)], "SYMS")
    msp.add_circle((76.8, 126), 0.7, dxfattribs={"layer": "SYMS"})
    add_line(msp, 77.5, 126, 112.8, 126, "WIRES_CTRL")
    add_text(msp, "-S5", 52, 130.5, 1.8, "TAGS", bold=True)
    add_text(msp, "PTT VOICE (NO)", 86, 130.5, 1.45, "DESC", bold=True)
    add_text(msp, "Nhấn LOW (50ms) → Ngắt loa & thu 3s", 74, 119.5, 1.3, "DESC", TextEntityAlignment.CENTER)
    add_terminal(msp, 114, 126, "-X2:5", "L")
    add_line(msp, 115.2, 126, 168, 126, "WIRES_CTRL")
    add_arrow(msp, 168, 126, "R", "WIRES_CTRL")
    add_text(msp, "W09 (PTT_BTN)", 141, 127.6, 1.45, "WIRE_NO", TextEntityAlignment.CENTER, bold=True)

    # -B2: INMP441 I2S Mic (x=48..100, y=83..112 — aligned cleanly with GPIO14/15/16 at 108/98/88)
    add_rect(msp, 48, 83, 100, 112, "SYMS")
    add_text(msp, "-B2", 48, 113.4, 1.85, "TAGS", bold=True)
    add_text(msp, "INMP441 (I2S 3.3V)", 56, 113.4, 1.45, "DESC", bold=True)
    msp.add_circle((74, 98), 4.2, dxfattribs={"layer": "SYMS"})
    add_line(msp, 69.0, 94, 69.0, 102, "SYMS")
    add_text(msp, "1:VDD", 49.2, 108, 1.35, "TAGS", TextEntityAlignment.MIDDLE_LEFT, bold=True)
    add_text(msp, "2:GND", 49.2, 96, 1.35, "TAGS", TextEntityAlignment.MIDDLE_LEFT, bold=True)
    add_text(msp, "3:L/R", 49.2, 88, 1.35, "TAGS", TextEntityAlignment.MIDDLE_LEFT, bold=True)
    add_text(msp, "SCK:5", 98.8, 108, 1.35, "TAGS", TextEntityAlignment.MIDDLE_RIGHT, bold=True)
    add_text(msp, "WS:4", 98.8, 98, 1.35, "TAGS", TextEntityAlignment.MIDDLE_RIGHT, bold=True)
    add_text(msp, "SD:6", 98.8, 88, 1.35, "TAGS", TextEntityAlignment.MIDDLE_RIGHT, bold=True)
    add_text(msp, "16kHz Mono Left", 74, 85.2, 1.25, "DESC", TextEntityAlignment.CENTER)
    add_poly(msp, [(48, 96), (43, 96), (43, 88), (48, 88)], "WIRES_GND")
    add_hop_h(msp, 92, 39, 43, 33, "WIRES_GND", r=1.3)
    add_dot(msp, 43, 92, 0.7, "WIRES_GND")
    add_dot(msp, 33, 92, 0.75, "WIRES_GND")

    for tno, net, py, d in [("-X2:6", "W11(SCK)", 108, "L"), ("-X2:7", "W12(WS)", 98, "L"), ("-X2:8", "W13(SD)", 88, "R")]:
        add_line(msp, 100, py, 112.8, py, "WIRES_CTRL")
        add_terminal(msp, 114, py, tno, "L")
        add_line(msp, 115.2, py, 168, py, "WIRES_CTRL")
        if d == "L":
            add_arrow(msp, 100, py, "L", "WIRES_CTRL")
        else:
            add_arrow(msp, 168, py, "R", "WIRES_CTRL")
        add_text(msp, net, 141, py + 1.5, 1.4, "WIRE_NO", TextEntityAlignment.CENTER, bold=True)

    # =========================================================================
    # 4. RIGHT CONTROLLER OUTPUTS (-A2 BTS7960, -A3 MAX98357A) & FIELD (-M1, -H1)
    # =========================================================================
    # -A2: BTS7960 / IBT-2 H-Bridge Driver (x=254..300, y=140..198)
    add_rect(msp, 254, 140, 300, 198, "SYMS")
    add_text(msp, "-A2", 254, 199.4, 1.85, "TAGS", bold=True)
    add_text(msp, "BTS7960 (43A)", 262, 199.4, 1.55, "DESC", bold=True)
    add_text(msp, "B+", 290, 195.0, 1.4, "TAGS", TextEntityAlignment.CENTER, bold=True)
    add_text(msp, "VCC", 298, 195.0, 1.35, "TAGS", TextEntityAlignment.CENTER, bold=True)
    for lbl, py in [("1:RPWM", 190), ("2:LPWM", 180), ("3:R_EN", 170), ("4:L_EN", 160)]:
        add_text(msp, lbl, 255.2, py, 1.4, "TAGS", TextEntityAlignment.MIDDLE_LEFT, bold=True)
    add_text(msp, "5:R_IS", 255.2, 151, 1.3, "DESC", TextEntityAlignment.MIDDLE_LEFT)
    add_text(msp, "6:L_IS", 255.2, 145, 1.3, "DESC", TextEntityAlignment.MIDDLE_LEFT)
    for ncy in [151, 145]:
        add_line(msp, 254, ncy, 249, ncy, "GRID_TICK")
        add_text(msp, "× NC", 248, ncy, 1.3, "DESC", TextEntityAlignment.MIDDLE_RIGHT)

    # Simplified IEC H-Bridge schematic icon inside -A2
    add_rect(msp, 272, 152, 291, 190, "GRID_TICK")
    add_text(msp, "H-BRIDGE", 281.5, 185.5, 1.45, "TAGS", TextEntityAlignment.CENTER, bold=True)
    add_text(msp, "PWM=180", 281.5, 179.5, 1.3, "DESC", TextEntityAlignment.CENTER)
    add_text(msp, "Dead 150ms", 281.5, 174.5, 1.3, "DESC", TextEntityAlignment.CENTER)
    add_text(msp, "R/L_EN=1", 281.5, 169.5, 1.3, "DESC", TextEntityAlignment.CENTER)
    add_text(msp, "AntiPinch", 281.5, 162.5, 1.3, "DESC", TextEntityAlignment.CENTER, bold=True)
    add_text(msp, "Rev 1000ms", 281.5, 157.5, 1.3, "DESC", TextEntityAlignment.CENTER)

    add_text(msp, "M+", 298.5, 184, 1.5, "TAGS", TextEntityAlignment.MIDDLE_RIGHT, bold=True)
    add_text(msp, "M-", 298.5, 164, 1.5, "TAGS", TextEntityAlignment.MIDDLE_RIGHT, bold=True)
    add_text(msp, "B-", 288, 142.0, 1.4, "TAGS", TextEntityAlignment.CENTER, bold=True)
    add_text(msp, "8:GND", 296.5, 142.0, 1.35, "TAGS", TextEntityAlignment.CENTER, bold=True)
    # B- & GND down to y=134 -> -X1:2? No, internal 0V return routed cleanly right to x=400 -> y=74
    add_line(msp, 288, 140, 288, 134, "WIRES_GND")
    add_line(msp, 296.5, 140, 296.5, 134, "WIRES_GND")
    add_line(msp, 288, 134, 314, 134, "WIRES_GND")
    add_dot(msp, 296.5, 134, 0.75, "WIRES_GND")
    add_terminal(msp, 314, 134, "-X1:2", "R")

    for net, py in [("W14(RPWM)", 190), ("W15(LPWM)", 180), ("W16(R_EN)", 170), ("W17(L_EN)", 160)]:
        add_line(msp, 226, py, 254, py, "WIRES_CTRL")
        add_arrow(msp, 254, py, "R", "WIRES_CTRL")
        add_text(msp, net, 240, py + 1.4, 1.4, "WIRE_NO", TextEntityAlignment.CENTER, bold=True)

    # -M1: IEC DC Window Motor (x=344..390, y=154..194)
    add_line(msp, 300, 184, 312.8, 184, "WIRES_PWR")
    add_terminal(msp, 314, 184, "-X1:3", "R")
    add_line(msp, 315.2, 184, 344, 184, "WIRES_PWR")
    add_arrow(msp, 344, 184, "R", "WIRES_PWR")
    add_text(msp, "W18 (M+)", 329, 185.6, 1.45, "WIRE_NO", TextEntityAlignment.CENTER, bold=True)

    add_line(msp, 300, 164, 312.8, 164, "WIRES_PWR")
    add_terminal(msp, 314, 164, "-X1:4", "R")
    add_line(msp, 315.2, 164, 344, 164, "WIRES_PWR")
    add_arrow(msp, 344, 164, "R", "WIRES_PWR")
    add_text(msp, "W19 (M-)", 329, 165.6, 1.45, "WIRE_NO", TextEntityAlignment.CENTER, bold=True)

    # IEC DC Motor Circle (M + DC bar inside)
    add_line(msp, 344, 184, 355, 184, "SYMS")
    add_line(msp, 344, 164, 355, 164, "SYMS")
    add_line(msp, 355, 184, 360, 178, "SYMS")
    add_line(msp, 355, 164, 360, 170, "SYMS")
    msp.add_circle((368, 174), 9.5, dxfattribs={"layer": "SYMS"})
    add_text(msp, "M", 368, 175.8, 5.0, "TAGS", TextEntityAlignment.MIDDLE_CENTER, bold=True)
    add_line(msp, 363.5, 170.5, 372.5, 170.5, "SYMS")
    add_line(msp, 363.5, 169.0, 366.0, 169.0, "SYMS")
    add_line(msp, 367.0, 169.0, 369.5, 169.0, "SYMS")
    add_line(msp, 370.5, 169.0, 372.5, 169.0, "SYMS")
    add_text(msp, "-M1", 368, 186.2, 1.85, "TAGS", TextEntityAlignment.CENTER, bold=True)
    add_text(msp, "MOTOR KÍNH 12V", 368, 160.2, 1.45, "DESC", TextEntityAlignment.CENTER, bold=True)
    add_text(msp, "(Ghế phụ Territory)", 368, 156.2, 1.35, "DESC", TextEntityAlignment.CENTER)

    # -A3: MAX98357A I2S Amplifier (x=254..300, y=82..122)
    add_rect(msp, 254, 82, 300, 122, "SYMS")
    add_text(msp, "-A3", 254, 123.4, 1.85, "TAGS", bold=True)
    add_text(msp, "MAX98357A", 262, 123.4, 1.55, "DESC", bold=True)
    for lbl, py in [("5:BCLK", 114), ("6:LRC", 104), ("7:DIN", 94)]:
        add_text(msp, lbl, 255.2, py, 1.4, "TAGS", TextEntityAlignment.MIDDLE_LEFT, bold=True)
    add_text(msp, "3:SD", 255.2, 87, 1.25, "DESC", TextEntityAlignment.MIDDLE_LEFT)
    add_text(msp, "4:GAIN", 255.2, 83.2, 1.25, "DESC", TextEntityAlignment.MIDDLE_LEFT)
    for ncy in [87, 83.2]:
        add_line(msp, 254, ncy, 249, ncy, "GRID_TICK")
        add_text(msp, "× NC", 248, ncy, 1.25, "DESC", TextEntityAlignment.MIDDLE_RIGHT)

    # IEC Amplifier Triangle Symbol inside -A3
    add_poly(msp, [(273, 94), (273, 114), (289, 104), (273, 94)], "SYMS")
    add_text(msp, "I2S", 278.5, 104, 1.5, "TAGS", TextEntityAlignment.MIDDLE_CENTER, bold=True)
    add_text(msp, "Vol 75% • Voice", 281, 88.0, 1.25, "DESC", TextEntityAlignment.CENTER)

    add_text(msp, "SPK+", 298.5, 110, 1.45, "TAGS", TextEntityAlignment.MIDDLE_RIGHT, bold=True)
    add_text(msp, "SPK-", 298.5, 96, 1.45, "TAGS", TextEntityAlignment.MIDDLE_RIGHT, bold=True)
    add_text(msp, "GND", 280, 83.8, 1.35, "TAGS", TextEntityAlignment.CENTER, bold=True)
    add_text(msp, "VIN", 297, 119.0, 1.35, "TAGS", TextEntityAlignment.CENTER, bold=True)
    add_line(msp, 280, 82, 280, 74, "WIRES_GND")
    add_dot(msp, 280, 74, 0.75, "WIRES_GND")

    for net, py in [("W20(BCLK)", 114), ("W21(LRC)", 104), ("W22(DIN)", 94)]:
        add_line(msp, 226, py, 254, py, "WIRES_CTRL")
        add_arrow(msp, 254, py, "R", "WIRES_CTRL")
        add_text(msp, net, 240, py + 1.4, 1.4, "WIRE_NO", TextEntityAlignment.CENTER, bold=True)

    # -H1: IEC Loudspeaker 4 Ohm 3W (x=344..388, y=90..118)
    add_line(msp, 300, 110, 312.8, 110, "WIRES_CTRL")
    add_terminal(msp, 314, 110, "-X1:5", "R")
    add_line(msp, 315.2, 110, 356, 110, "WIRES_CTRL")
    add_arrow(msp, 356, 110, "R", "WIRES_CTRL")
    add_text(msp, "W23 (SPK+)", 335, 111.6, 1.45, "WIRE_NO", TextEntityAlignment.CENTER, bold=True)

    add_line(msp, 300, 96, 312.8, 96, "WIRES_CTRL")
    add_terminal(msp, 314, 96, "-X1:6", "R")
    add_line(msp, 315.2, 96, 356, 96, "WIRES_CTRL")
    add_arrow(msp, 356, 96, "R", "WIRES_CTRL")
    add_text(msp, "W24 (SPK-)", 335, 97.6, 1.45, "WIRE_NO", TextEntityAlignment.CENTER, bold=True)

    # Standard IEC 60617 Loudspeaker Symbol
    add_rect(msp, 356, 94, 363, 112, "SYMS")
    add_poly(msp, [(363, 94), (373, 88), (373, 118), (363, 112)], "SYMS")
    add_text(msp, "-H1", 365, 119.5, 1.85, "TAGS", TextEntityAlignment.CENTER, bold=True)
    add_text(msp, "LOA 4Ω 3W", 365, 84.5, 1.45, "DESC", TextEntityAlignment.CENTER, bold=True)

    # =========================================================================
    # 5. WI-FI / FLASK VOICE SERVER INTERFACE (UPPER RIGHT QUADRANT x=326..406, y=206..268)
    # =========================================================================
    # IEC Antenna on right edge of -A1 at y=138 (completely clear of top ESP32 title!)
    add_line(msp, 226, 138, 232, 138, "WIRES_NET")
    add_poly(msp, [(232, 135.5), (229, 138), (232, 140.5)], "WIRES_NET")
    add_text(msp, "RF Wi-Fi", 234, 137.4, 1.35, "WIRE_NO")

    add_rect(msp, 326, 206, 405, 266, "WIRES_NET")
    add_text(msp, "KẾT NỐI KHÔNG DÂY & VOICE SERVER", 365.5, 261.0, 1.55, "TAGS", TextEntityAlignment.CENTER, bold=True)
    add_line(msp, 328, 258.5, 403, 258.5, "GRID_TICK")
    net_lines = [
        ("Chế độ: WIFI_AP_STA (ESP32-S3)", 253.5, True),
        ("• SoftAP: FORD-WINDOW-DEBUG", 248.5, False),
        ("  Dashboard: http://192.168.4.1", 244.0, False),
        ("• STA Hotspot: IP 172.20.10.3/28", 238.5, False),
        ("• Laptop Flask: 172.20.10.2:5000", 233.0, True),
        ("  GET /ping → PONG", 228.5, False),
        ("  POST /recognize (96KB PCM16 3s)", 224.0, False),
        ("• Google STT (vi-VN) + NLP (0.72)", 218.5, False),
        ("  → 8 lệnh (UP bị khóa nếu chưa CAL)", 214.0, False),
        ("• Anti-Pinch: Base+20mV, Rev 1s", 208.5, True),
    ]
    for txt, yy, bld in net_lines:
        add_text(msp, txt, 329.5, yy, 1.35, "DESC", bold=bld)

    # =========================================================================
    # 6. BOTTOM EQUIPMENT LEGEND TABLE (IEC BOM) & TCVN A3 TITLE BLOCK
    # =========================================================================
    # Equipment Table (x=27..266, y=12..62)
    add_rect(msp, 27, 12, 266, 62, "BORDER")
    add_line(msp, 27, 56, 266, 56, "BORDER")
    add_text(msp, "BẢNG KÊ THIẾT BỊ & ĐẤU NỐI CHÂN (IEC 60617 / CONFIG.H)", 146.5, 57.8, 1.85, "DESC", TextEntityAlignment.CENTER, bold=True)

    add_line(msp, 146, 12, 146, 56, "GRID_TICK")
    bom_left = [
        ("-G1 : Bình ắc quy 12V DC (+12V_BAT / 0V)", 51.5),
        ("-S1 : Công tắc chìa khóa (+12V_BAT → +12V_SW)", 47.0),
        ("-T1 : Hạ áp Buck LM2596 (12V → ~5V cấp VXL & 5V)", 42.5),
        ("-B1 : Cảm biến dòng ACS712 (đặt trước cầu H BTS7960)", 38.0),
        ("-R1,-R2 : Cầu chia áp ACS712 OUT (5V→≤3.3V) → GPIO10", 33.5),
        ("-A1 : ESP32-S3 N16R8 (Core 1: Control | Core 0: Voice)", 29.0),
        ("-A2 : Driver cầu H BTS7960 (GPIO4,5,6,7 | R_IS/L_IS=NC)", 24.5),
        ("-A3 : Amp I2S MAX98357A (GPIO17,18,21 | SD/GAIN=NC)", 20.0),
        ("-X1,-X2 : Cầu đấu dây nguồn, động lực & ngoại vi", 15.5),
    ]
    for txt, yy in bom_left:
        add_text(msp, txt, 29, yy, 1.45, "DESC")

    bom_right = [
        ("-S2 : Công tắc kính 4 nấc → GPIO1 (3.3V / GND / SIG)", 51.5),
        ("-S3 : Công tắc hành trình ĐỈNH (NC) → GPIO8", 47.0),
        ("-S4 : Công tắc hành trình ĐÁY (NC) → GPIO9", 42.5),
        ("-S5 : Nút nhấn giọng nói PTT (NO) → GPIO2", 38.0),
        ("-B2 : Micro I2S INMP441 (3.3V, L/R→GND, GPIO14,15,16)", 33.5),
        ("-M1 : Motor nâng/hạ kính 12V Ford Territory (M+ / M-)", 29.0),
        ("-H1 : Loa ngoài 4Ω 3W (SPK+ / SPK- từ MAX98357A)", 24.5),
        ("Lưu ý 1 : Ngắt 5V ngoài / kiểm tra cách ly khi cắm USB", 20.0),
        ("Lưu ý 2 : Chưa rõ trị số R1/R2, cầu trở -S2, mã ACS712", 15.5),
    ]
    for txt, yy in bom_right:
        add_text(msp, txt, 148, yy, 1.45, "DESC")

    # Standard Vietnamese / TCVN Engineering Title Block (x=270..408, y=12..46)
    add_rect(msp, 270, 12, 408, 46, "BORDER")
    add_line(msp, 270, 36, 408, 36, "BORDER")   # Top project title row
    add_line(msp, 270, 28, 408, 28, "GRID_TICK")
    add_line(msp, 270, 20, 408, 20, "GRID_TICK")
    add_line(msp, 304, 12, 304, 36, "GRID_TICK")
    add_line(msp, 336, 12, 336, 36, "GRID_TICK")
    add_line(msp, 376, 12, 376, 36, "GRID_TICK")
    add_line(msp, 392, 12, 392, 20, "GRID_TICK")

    add_text(msp, "SƠ ĐỒ NGUYÊN LÝ MẠCH ĐIỆN — KÍNH ĐIỆN THÔNG MINH FORD TERRITORY",
             339, 41.0, 1.85, "DESC", TextEntityAlignment.CENTER, bold=True)
    add_text(msp, "Firmware ref: main @ eb58bb4 • Tiêu chuẩn ký hiệu: IEC 60617 / TCVN",
             339, 37.3, 1.3, "DESC", TextEntityAlignment.CENTER)

    add_text(msp, "Người vẽ", 287, 32.0, 1.35, "DESC", TextEntityAlignment.CENTER)
    add_text(msp, "Kiểm tra", 287, 24.0, 1.35, "DESC", TextEntityAlignment.CENTER)
    add_text(msp, "Ngày", 287, 16.0, 1.35, "DESC", TextEntityAlignment.CENTER)

    add_text(msp, "ĐỒ ÁN TN", 320, 32.0, 1.35, "DESC", TextEntityAlignment.CENTER, bold=True)
    add_text(msp, "ESP32-S3", 320, 24.0, 1.35, "DESC", TextEntityAlignment.CENTER, bold=True)
    add_text(msp, "28/11/2026", 320, 16.0, 1.35, "DESC", TextEntityAlignment.CENTER)

    add_text(msp, "Ký hiệu bản vẽ:", 356, 33.2, 1.25, "DESC", TextEntityAlignment.CENTER)
    add_text(msp, "FT-TER-WIN-01", 356, 29.5, 1.5, "TAGS", TextEntityAlignment.CENTER, bold=True)
    add_text(msp, "Nguồn cấp:", 356, 25.2, 1.25, "DESC", TextEntityAlignment.CENTER)
    add_text(msp, "12V/5V/3.3V", 356, 21.5, 1.4, "DESC", TextEntityAlignment.CENTER, bold=True)
    add_text(msp, "Bản vẽ:", 356, 17.2, 1.25, "DESC", TextEntityAlignment.CENTER)
    add_text(msp, "NGUYÊN LÝ", 356, 13.5, 1.4, "DESC", TextEntityAlignment.CENTER, bold=True)

    add_text(msp, "Tỷ lệ", 392, 33.2, 1.25, "DESC", TextEntityAlignment.CENTER)
    add_text(msp, "NTS", 392, 29.5, 1.5, "DESC", TextEntityAlignment.CENTER, bold=True)
    add_text(msp, "Khổ giấy", 392, 25.2, 1.25, "DESC", TextEntityAlignment.CENTER)
    add_text(msp, "ISO A3", 392, 21.5, 1.45, "DESC", TextEntityAlignment.CENTER, bold=True)
    add_text(msp, "Tờ", 384, 17.2, 1.2, "DESC", TextEntityAlignment.CENTER)
    add_text(msp, "1", 384, 13.5, 1.45, "DESC", TextEntityAlignment.CENTER, bold=True)
    add_text(msp, "Số tờ", 400, 17.2, 1.2, "DESC", TextEntityAlignment.CENTER)
    add_text(msp, "1", 400, 13.5, 1.45, "DESC", TextEntityAlignment.CENTER, bold=True)


def main():
    doc = setup_document()
    msp = doc.modelspace()
    draw_iso_tcvn_frame(msp)
    draw_iec_symbols_and_circuit(msp)

    doc.set_modelspace_vport(height=305, center=(210, 148.5))
    out_dir = Path(__file__).resolve().parent
    out_dxf = out_dir / "ford-territory-schematic.dxf"
    doc.saveas(str(out_dxf))
    print(f"Generated IEC/TCVN DXF: {out_dxf}")


if __name__ == "__main__":
    main()
