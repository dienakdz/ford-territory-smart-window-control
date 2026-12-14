"""
AutoCAD DXF R2010 (AC1024) — Bare Support Stand Frame 1:1 (Khung Giá Đỡ Mô Hình 880 x 1500 x 500 mm)
Project: Thiết Kế Và Chế Tạo Mô Hình Điều Khiển Nâng Hạ Kính Trên Cơ Sở Xe Ford Territory

True 1:1 Geometry in Model Space (1 drawing unit = 1 mm, $INSUNITS = 4, $MEASUREMENT = 1):
- Steel Tube Profile: Rectangular Hollow Section 20 x 40 x 1.2 mm (CT3)
  - 2 Vertical Posts & 2 Upper Horizontal Crossbars: 40 mm wide facing front, 20 mm deep front-to-back
  - 2 Base Feet (LAID FLAT / ĐẶT NẰM): 40 mm wide along X, 20 mm vertical height along Z, 500 mm long along Y
    - Asymmetric offset from post centerline (y = 0): 300 mm FRONT (y = -300..0), 200 mm BACK (y = 0..+200)
    - Clear overhang beyond 20 mm post depth (y = -10..+10): 290 mm front, 190 mm back
    - Posts (40 x 20 mm) weld flush onto the 40 mm flat top face of the base feet (z = 20 .. 1500 mm)
  - 4 Diagonal Gusset Braces (THANH GIÁ ĐỠ CHÉO CHÂN — 2 front, 2 back):
    - Profile: 20 x 40 x 1.2 mm laid flat (40 mm wide matching post/foot, 20 mm thickness), mitered 45 deg
    - Outer length L = 150 mm (horizontal/vertical leg from post-foot corner = 150 / sqrt(2) ~= 106.1 mm)
- Overall Frame Dimensions:
  - Total Height from Ground: 1500 mm (z = 0 .. 1500 mm; foot height = 20 mm, post cut length = 1480 mm)
  - Outer Frame Width:        880 mm (x = 0 .. 880 mm = 40 mm post + 800 mm inner span + 40 mm post)
  - Upper Working Frame Zone: 880 x 800 mm from top down (z = 700 .. 1500 mm), ONLY 2 horizontal bars (NO lower tie bar)
  - Bare open frame: no backing plate or working components installed

Drawing Views (TCVN 8-20 / TCVN 8-30 First-Angle Projection + TCVN 11:2008 3D Isometric):
- Hình chiếu đứng (Front View) — 1:1 mm
- Hình chiếu cạnh (Left Side View) — 1:1 mm
- Hình chiếu bằng (Top View) — 1:1 mm
- Hình chiếu 3D (SW Isometric, p = q = r = 1, exact 3D hidden-line removal) — 1:1 mm along axes
- Mặt cắt trích A-A (Steel tube 20 x 40 x 1.2 mm, 10x Model = 1:1 on A2 print)

Sheet Frame (TCVN 7285:2003 / ISO 5457 A2 Landscape 594 x 420 mm, scaled 10x -> Plot Scale 1:10):
- Model Space bounds: (0, 0) to (5940, 4200)
- TCVN Margins: Left = 20 mm (200 units), Top/Right/Bottom = 10 mm (100 units)
"""

import math
from pathlib import Path
import ezdxf
from ezdxf.enums import TextEntityAlignment


# TCVN 8-20:2002 / ISO 128-20 Layer Table (ACI screen colors + monochrome.ctb plot lineweights)
LAYER_SPECS = [
    ("BORDER", 7, 70, "CONTINUOUS"),        # Khung bản vẽ A2, khung tên TCVN, khung bảng kê (0.70 mm)
    ("OBJ_THICK", 7, 50, "CONTINUOUS"),     # Đường bao thấy khung thép hộp trên các hình chiếu & 3D (0.50 mm)
    ("OBJ_THIN", 4, 25, "CONTINUOUS"),      # Nét mảnh phụ, khung bảng kê bên trong, đường gióng cắt (0.25 mm)
    ("HIDDEN", 2, 20, "DASHED_CAD"),        # Đường khuất thanh ngang & cạnh khuất thanh chống 150 mm (0.20 mm)
    ("CENTER", 1, 18, "CENTER_CAD"),        # Đường trục tâm đối xứng, tim trụ đứng, đường cắt A-A (0.18 mm)
    ("DIM", 3, 18, "CONTINUOUS"),           # Kích thước liên kết TCVN 1:1 & mũi tên ghi chú (0.18 mm)
    ("HATCH", 8, 15, "CONTINUOUS"),         # Gạch mặt cắt thép ANSI31 & ký hiệu nền đất (0.15 mm)
    ("TEXT", 7, 20, "CONTINUOUS"),          # Chữ viết kỹ thuật Unicode, tên hình chiếu, bảng kê, khung tên (0.20 mm)
    ("GRID_TICK", 8, 15, "CONTINUOUS"),     # Lưới tọa độ tham chiếu 1..12 / A..H & dấu định tâm (0.15 mm)
]


# Exact 1:1 Frame Structural Parameters (mm)
INNER_W = 800.0
TUBE_WIDE = 40.0
TUBE_THIN = 20.0
TUBE_THK = 1.2

FRAME_W = INNER_W + 2.0 * TUBE_WIDE        # 880.0 mm outer width (40 + 800 + 40)
FRAME_H = 1500.0                           # 1500.0 mm total height from ground
WORK_H = 800.0                             # 800.0 mm working frame height from top down

FOOT_L = 500.0                             # 500.0 mm base foot length
FOOT_FRONT = 300.0                         # 300.0 mm front offset from upright centerline
FOOT_BACK = 200.0                          # 200.0 mm back offset from upright centerline
FOOT_H = TUBE_THIN                         # 20.0 mm foot height (laid flat: 40 mm wide x 20 mm high)
POST_LEN = FRAME_H - FOOT_H                # 1480.0 mm vertical post cut length

BRACE_LEN = 150.0                          # 150.0 mm outer length of each 45-deg foot brace (4 pcs)
BRACE_LEG = BRACE_LEN / math.sqrt(2.0)     # ~106.066 mm along foot & along upright from corner
BRACE_INNER_OFF = TUBE_THIN * math.sqrt(2.0)  # ~28.284 mm miter footprint along foot & upright

WORK_BOT_Z0 = FRAME_H - WORK_H             # 700.0 mm
WORK_BOT_Z1 = WORK_BOT_Z0 + TUBE_WIDE      # 740.0 mm
TOP_BAR_Z0 = FRAME_H - TUBE_WIDE           # 1460.0 mm
TOP_BAR_Z1 = FRAME_H                       # 1500.0 mm

# Sheet Placement Coordinates in 1:10 A2 Model Space (5940 x 4200)
FX0, FY0 = 560.0, 1750.0                   # Front View bottom-left ground corner
FX1, FY1 = FX0 + FRAME_W, FY0 + FRAME_H    # 1440.0, 3250.0

SX0, SY0 = 1830.0, FY0                     # Side View bottom-left ground corner (left = Back 200, right = Front 300)
SX1, SY1 = SX0 + FOOT_L, SY0 + FRAME_H     # 2330.0, 3250.0

TX0, TY0 = FX0, 780.0                      # Top View bottom-left corner (bottom = Front 300, top = Back 200)
TX1, TY1 = FX1, TY0 + FOOT_L               # 1440.0, 1280.0

ISO_OX, ISO_OY = 2860.0, 1130.0            # 3D Isometric origin (0, 0, 0) projection


def setup_document():
    doc = ezdxf.new("R2010", setup=True)
    doc.units = ezdxf.units.MM
    doc.header["$INSUNITS"] = 4
    doc.header["$MEASUREMENT"] = 1
    doc.header["$LTSCALE"] = 10.0  # ISO A2 Plot Scale 1:10 (5940 x 4200 mm)

    if "DASHED_CAD" not in doc.linetypes:
        doc.linetypes.add("DASHED_CAD", pattern=[3.0, 2.0, -1.0])
    if "CENTER_CAD" not in doc.linetypes:
        doc.linetypes.add("CENTER_CAD", pattern=[12.0, 7.5, -1.5, 1.5, -1.5])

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

    # TCVN 7583-1 / TCVN 5705:1993 Dimension Style for 1:1 Model Space -> Plot 1:10 on A2
    ds = doc.dimstyles.new("TCVN_1_1")
    ds.dxf.dimlfac = 1.0        # True 1:1 mm in Model Space
    ds.dxf.dimtxt = 24.0        # 2.4 mm printed text height on A2
    ds.dxf.dimasz = 22.0        # 2.2 mm closed arrowheads
    ds.dxf.dimexe = 15.0        # Extension past dim line
    ds.dxf.dimexo = 8.0         # Gap from origin
    ds.dxf.dimgap = 8.0         # Gap around dim text
    ds.dxf.dimtad = 1           # Text above dimension line (TCVN standard)
    ds.dxf.dimtih = 0           # Align horizontal dim text with line
    ds.dxf.dimtoh = 0           # Align vertical dim text with line (read from right)
    ds.dxf.dimtmove = 1         # Move text cleanly when tight
    ds.dxf.dimatfit = 3         # Best-fit arrows/text
    ds.dxf.dimdec = 0           # Integer mm for whole dimensions
    ds.dxf.dimazin = 8          # Suppress trailing zeros
    ds.dxf.dimtxsty = "CAD_BOLD"
    ds.dxf.dimclrd = 3
    ds.dxf.dimclre = 3
    ds.dxf.dimclrt = 7

    # Section Detail DimStyle (drawn 10x in Model Space = 1:1 on A2 paper)
    ds_det = doc.dimstyles.new("TCVN_DETAIL_10X")
    for attr in [
        "dimtxt", "dimasz", "dimexe", "dimexo", "dimgap", "dimtad",
        "dimtih", "dimtoh", "dimtmove", "dimatfit", "dimtxsty",
        "dimclrd", "dimclre", "dimclrt",
    ]:
        setattr(ds_det.dxf, attr, getattr(ds.dxf, attr))
    ds_det.dxf.dimlfac = 0.1    # 10x drawn size reads exact mm (40, 20, 1.2)
    ds_det.dxf.dimdec = 1       # Keep 1 decimal for 1.2
    ds_det.dxf.dimazin = 8      # Suppress .0 on 40 and 20
    ds_det.dxf.dimdsep = 46     # Use period '.' decimal separator (1.2)
    return doc


def add_rect(c, x1, y1, x2, y2, layer):
    c.add_lwpolyline([(x1, y1), (x2, y1), (x2, y2), (x1, y2)], close=True, dxfattribs={"layer": layer})


def add_line(c, x1, y1, x2, y2, layer):
    c.add_line((x1, y1), (x2, y2), dxfattribs={"layer": layer})


def add_poly(c, pts, layer, close=False):
    c.add_lwpolyline(pts, close=close, dxfattribs={"layer": layer})


def add_text(c, text, x, y, height, layer="TEXT", align=TextEntityAlignment.LEFT, bold=False, rot=0.0):
    style = "CAD_BOLD" if bold else "CAD_TXT"
    ent = c.add_text(text, dxfattribs={"layer": layer, "style": style, "height": height, "rotation": rot})
    ent.set_placement((x, y), align=align)
    return ent


def add_linear_dim_tcvn(msp, p1, p2, base, angle=0.0, dimstyle="TCVN_1_1", text_override=None, text_shift=None):
    dim = msp.add_linear_dim(
        base=base,
        p1=p1,
        p2=p2,
        angle=angle,
        dimstyle=dimstyle,
        text=text_override if text_override is not None else "<>",
        dxfattribs={"layer": "DIM"},
    )
    if text_shift is not None:
        dim.shift_text(text_shift[0], text_shift[1])
    dim.render()
    return dim


def add_aligned_dim_tcvn(msp, p1, p2, distance, dimstyle="TCVN_1_1", text_override=None):
    dim = msp.add_aligned_dim(
        p1=p1,
        p2=p2,
        distance=distance,
        dimstyle=dimstyle,
        text=text_override if text_override is not None else "<>",
        dxfattribs={"layer": "DIM"},
    )
    dim.render()
    return dim


def add_balloon(msp, target_pt, circle_center, num_str, radius=28.0):
    """TCVN / ISO 6433 circled item balloon with crisp solid leader arrow."""
    cx, cy = circle_center
    if target_pt is not None:
        dx = target_pt[0] - cx
        dy = target_pt[1] - cy
        length = math.hypot(dx, dy) or 1.0
        ux, uy = dx / length, dy / length
        sx, sy = cx + ux * radius, cy + uy * radius
        add_line(msp, sx, sy, target_pt[0], target_pt[1], "DIM")
        px, py = -uy, ux
        alen, awid = 20.0, 6.5
        b1 = (target_pt[0] - ux * alen + px * awid, target_pt[1] - uy * alen + py * awid)
        b2 = (target_pt[0] - ux * alen - px * awid, target_pt[1] - uy * alen - py * awid)
        msp.add_solid([target_pt, b1, b2], dxfattribs={"layer": "DIM"})

    msp.add_circle((cx, cy), radius, dxfattribs={"layer": "OBJ_THICK"})
    add_text(msp, num_str, cx, cy, 24.0, "TEXT", TextEntityAlignment.MIDDLE_CENTER, bold=True)


def add_ground_datum(msp, x1, x2, y):
    """Subtle TCVN ground level line with 45-degree earth hatching below."""
    add_line(msp, x1, y, x2, y, "OBJ_THIN")
    step = 45.0
    x = x1 + 20.0
    while x <= x2 - 5.0:
        add_line(msp, x, y, x - 22.0, y - 22.0, "HATCH")
        x += step


def draw_tcvn_a2_sheet_1_10(msp):
    """
    TCVN 7285:2003 / ISO 5457 A2 Landscape Sheet (594 x 420 mm) scaled 10x -> 5940 x 4200 mm.
    - Outer trim edge: (0, 0) .. (5940, 4200)
    - Left filing margin: 20 mm (200 units); Top/Right/Bottom margin: 10 mm (100 units)
    - Coordinate reference band: 5 mm outside main frame (x = 150..5890, y = 50..4150)
    - 12 columns (1..12) and 8 rows (A..H), plus 4 centering marks
    """
    add_rect(msp, 0, 0, 5940, 4200, "GRID_TICK")
    add_rect(msp, 150, 50, 5890, 4150, "GRID_TICK")
    add_rect(msp, 200, 100, 5840, 4100, "BORDER")

    col_w = 5640.0 / 12.0  # 470.0
    for i in range(1, 12):
        x = 200.0 + i * col_w
        add_line(msp, x, 4100, x, 4150, "GRID_TICK")
        add_line(msp, x, 50, x, 100, "GRID_TICK")
    for i in range(12):
        cx = 200.0 + (i + 0.5) * col_w
        add_text(msp, str(i + 1), cx, 4125.0, 20.0, "TEXT", TextEntityAlignment.MIDDLE_CENTER, bold=True)
        add_text(msp, str(i + 1), cx, 75.0, 20.0, "TEXT", TextEntityAlignment.MIDDLE_CENTER, bold=True)

    row_h = 4000.0 / 8.0   # 500.0
    for j in range(1, 8):
        y = 100.0 + j * row_h
        add_line(msp, 150, y, 200, y, "GRID_TICK")
        add_line(msp, 5840, y, 5890, y, "GRID_TICK")
    for j, lbl in enumerate(["H", "G", "F", "E", "D", "C", "B", "A"]):
        cy = 100.0 + (j + 0.5) * row_h
        add_text(msp, lbl, 175.0, cy, 20.0, "TEXT", TextEntityAlignment.MIDDLE_CENTER, bold=True)
        add_text(msp, lbl, 5865.0, cy, 20.0, "TEXT", TextEntityAlignment.MIDDLE_CENTER, bold=True)

    # TCVN 7285 Centering Marks (Dấu định tâm) at 4 midpoints
    add_line(msp, 3020, 4050, 3020, 4150, "BORDER")
    add_line(msp, 3020, 50, 3020, 150, "BORDER")
    add_line(msp, 150, 2100, 250, 2100, "BORDER")
    add_line(msp, 5790, 2100, 5890, 2100, "BORDER")


def draw_front_view(msp):
    """
    Hình chiếu đứng (Front View):
    - Outer width = 880 mm (40 mm left post + 800 mm clear working width + 40 mm right post)
    - Total height = 1500 mm from ground
    - 2 Base Feet laid flat (40 mm wide x 20 mm high) directly beneath the 40 mm posts (z = 0..20)
    - 2 Vertical Posts (z = 20..1500, L = 1480 mm) welded flush onto the 40 mm foot top face
    - 4 Diagonal Braces (L = 150 mm @ 45 deg, 20x40 laid flat): visible top edge at z = 20 + 106.1 = 126.1 mm,
      hidden inner heel edge at z = 20 + 106.1 - 28.3 = 97.8 mm across the 40 mm post width
    - ONLY 2 upper horizontal bars (z = 1460..1500 and z = 700..740), NO lower tie bar
    """
    add_ground_datum(msp, FX0 - 80, FX1 + 80, FY0)

    # 2 Base Feet laid flat (40 mm wide x 20 mm high, flush beneath posts at x = 0..40 and 840..880)
    add_rect(msp, FX0, FY0, FX0 + TUBE_WIDE, FY0 + FOOT_H, "OBJ_THICK")
    add_rect(msp, FX1 - TUBE_WIDE, FY0, FX1, FY0 + FOOT_H, "OBJ_THICK")

    # 2 Vertical Posts (40 mm wide facing front, welded atop feet z = 20..1500)
    add_rect(msp, FX0, FY0 + FOOT_H, FX0 + TUBE_WIDE, FY1, "OBJ_THICK")
    add_rect(msp, FX1 - TUBE_WIDE, FY0 + FOOT_H, FX1, FY1, "OBJ_THICK")

    # Front/Back Diagonal Braces projected onto Front View (outer tip z = 126.1 visible, inner heel z = 97.8 hidden)
    z_brace_top = FY0 + FOOT_H + BRACE_LEG
    z_brace_in = FY0 + FOOT_H + BRACE_LEG - BRACE_INNER_OFF
    for px_a, px_b in [(FX0, FX0 + TUBE_WIDE), (FX1 - TUBE_WIDE, FX1)]:
        add_line(msp, px_a, z_brace_top, px_b, z_brace_top, "OBJ_THICK")
        add_line(msp, px_a, z_brace_in, px_b, z_brace_in, "HIDDEN")

    # ONLY 2 Upper Horizontal Crossbars (L = 800 mm, H = 40 mm between posts; NO lower tie bar!)
    for z0, z1 in [(WORK_BOT_Z0, WORK_BOT_Z1), (TOP_BAR_Z0, TOP_BAR_Z1)]:
        add_rect(msp, FX0 + TUBE_WIDE, FY0 + z0, FX1 - TUBE_WIDE, FY0 + z1, "OBJ_THICK")

    # Vertical Symmetry Centerline
    cx = 0.5 * (FX0 + FX1)
    add_line(msp, cx, FY0 - 45, cx, FY1 + 55, "CENTER")

    # Section Cut Line A-A across Left Upright (at z = 1100 mm -> y = 2850)
    sy = FY0 + 1100.0
    add_line(msp, FX0 - 75, sy, FX0 - 25, sy, "BORDER")
    add_line(msp, FX0 - 25, sy, FX0 + TUBE_WIDE + 25, sy, "CENTER")
    add_line(msp, FX0 + TUBE_WIDE + 25, sy, FX0 + TUBE_WIDE + 75, sy, "BORDER")
    for ax in (FX0 - 55, FX0 + TUBE_WIDE + 55):
        add_line(msp, ax, sy, ax, sy - 52, "OBJ_THICK")
        msp.add_solid([(ax, sy - 64), (ax - 7, sy - 44), (ax + 7, sy - 44)], dxfattribs={"layer": "OBJ_THICK"})
    add_text(msp, "A", FX0 - 82, sy - 45, 28.0, "TEXT", TextEntityAlignment.MIDDLE_RIGHT, bold=True)
    add_text(msp, "A", FX0 + TUBE_WIDE + 82, sy - 45, 28.0, "TEXT", TextEntityAlignment.MIDDLE_LEFT, bold=True)

    # Dimensions (TCVN 7583-1)
    # Top Horizontal Chain 1 (y = 3365): 40 | 800 | 40
    add_linear_dim_tcvn(msp, (FX0, FY1), (FX0 + TUBE_WIDE, FY1), (FX0 + 20, FY1 + 115), 0, text_shift=(-52.0, 0.0))
    add_linear_dim_tcvn(msp, (FX0 + TUBE_WIDE, FY1), (FX1 - TUBE_WIDE, FY1), (cx, FY1 + 115), 0)
    add_linear_dim_tcvn(msp, (FX1 - TUBE_WIDE, FY1), (FX1, FY1), (FX1 - 20, FY1 + 115), 0, text_shift=(52.0, 0.0))

    # Top Horizontal Overall Width (y = 3500): 880
    add_linear_dim_tcvn(msp, (FX0, FY1), (FX1, FY1), (cx, FY1 + 250), 0)

    # Left Vertical Chain 1 (x = 425): 20 | 680 | 40 | 720 | 40
    vx_in = FX0 - 135.0
    add_linear_dim_tcvn(msp, (FX0, FY0), (FX0, FY0 + FOOT_H), (vx_in, FY0 + 10), 90, text_shift=(-58.0, 0.0))
    add_linear_dim_tcvn(msp, (FX0, FY0 + FOOT_H), (FX0, FY0 + WORK_BOT_Z0), (vx_in, FY0 + 360), 90)
    add_linear_dim_tcvn(msp, (FX0, FY0 + WORK_BOT_Z0), (FX0, FY0 + WORK_BOT_Z1), (vx_in, FY0 + 720), 90,
                        text_shift=(-44.0, 0.0))
    add_linear_dim_tcvn(msp, (FX0, FY0 + WORK_BOT_Z1), (FX0, FY0 + TOP_BAR_Z0), (vx_in, FY0 + 1100), 90)
    add_linear_dim_tcvn(msp, (FX0, FY0 + TOP_BAR_Z0), (FX0, FY1), (vx_in, FY1 - 20), 90, text_shift=(58.0, 0.0))

    # Left Vertical Overall Height (x = 285): 1500
    add_linear_dim_tcvn(msp, (FX0, FY0), (FX0, FY1), (FX0 - 275.0, FY0 + 750.0), 90)

    # Right Vertical Chain (x = 1565): 700 (lower open span) & 800 (working frame 880x800)
    vx_rt = FX1 + 125.0
    add_linear_dim_tcvn(msp, (FX1, FY0), (FX1, FY0 + WORK_BOT_Z0), (vx_rt, FY0 + 350.0), 90)
    add_linear_dim_tcvn(
        msp, (FX1, FY0 + WORK_BOT_Z0), (FX1, FY1), (vx_rt, FY0 + 1100.0), 90,
        text_override="<> (Mặt làm việc)",
    )

    add_text(msp, "HÌNH CHIẾU ĐỨNG", cx, FY0 - 155, 32.0, "TEXT", TextEntityAlignment.MIDDLE_CENTER, bold=True)


def draw_side_view(msp):
    """
    Hình chiếu cạnh (Left Side View, First-Angle aligned horizontally with Front View):
    - Left edge (SX0 = 1830) = PHÍA SAU (y = +200 mm)
    - Upright centerline (x = 1830 + 200 = 2030)
    - Right edge (SX1 = 2330) = PHÍA TRƯỚC (y = -300 mm)
    - Base Foot laid flat: 500 mm long x 20 mm vertical height (z = 0..20)
    - Vertical Post: 20 mm deep (x = 2020..2040), z = 20..1500 (L = 1480 mm)
    - 2 Visible 45-deg Diagonal Braces (outer length = 150 mm, thickness = 20 mm) on Back and Front sides
    - Hidden horizontal lines for the 2 upper crossbars ONLY (z = 700, 740, 1460)
    """
    add_ground_datum(msp, SX0 - 70, SX1 + 70, SY0)

    # Base Foot laid flat: 500 mm long x 20 mm tall (z = 0..20)
    add_rect(msp, SX0, SY0, SX1, SY0 + FOOT_H, "OBJ_THICK")

    # Vertical Post positioned asymmetrically: 200 mm from Back (left), 300 mm from Front (right)
    post_cx = SX0 + FOOT_BACK                 # 2030.0
    px0, px1 = post_cx - 0.5 * TUBE_THIN, post_cx + 0.5 * TUBE_THIN  # 2020.0 .. 2040.0
    add_rect(msp, px0, SY0 + FOOT_H, px1, SY1, "OBJ_THICK")

    # 2 Diagonal Gusset Braces in Side View (Back brace on left of px0; Front brace on right of px1)
    foot_top = SY0 + FOOT_H
    back_brace_pts = [
        (px0 - BRACE_LEG, foot_top),
        (px0 - BRACE_LEG + BRACE_INNER_OFF, foot_top),
        (px0, foot_top + BRACE_LEG - BRACE_INNER_OFF),
        (px0, foot_top + BRACE_LEG),
    ]
    front_brace_pts = [
        (px1 + BRACE_LEG, foot_top),
        (px1 + BRACE_LEG - BRACE_INNER_OFF, foot_top),
        (px1, foot_top + BRACE_LEG - BRACE_INNER_OFF),
        (px1, foot_top + BRACE_LEG),
    ]
    add_poly(msp, back_brace_pts, "OBJ_THICK", close=True)
    add_poly(msp, front_brace_pts, "OBJ_THICK", close=True)

    # Hidden lines for ONLY the 2 upper crossbars behind the left upright (at px0..px1)
    for hz in [WORK_BOT_Z0, WORK_BOT_Z1, TOP_BAR_Z0]:
        add_line(msp, px0, SY0 + hz, px1, SY0 + hz, "HIDDEN")

    # Upright Centerline (separating 200 mm Back and 300 mm Front)
    add_line(msp, post_cx, SY0 - 55, post_cx, SY1 + 55, "CENTER")

    # Front / Back labels positioned cleanly above the 150 mm diagonal braces (zero overlap)
    add_text(msp, "PHÍA SAU", SX0 + 5, SY0 + 185, 18.0, "TEXT", TextEntityAlignment.BOTTOM_LEFT, bold=True)
    add_text(msp, "PHÍA TRƯỚC", SX1 - 5, SY0 + 185, 18.0, "TEXT", TextEntityAlignment.BOTTOM_RIGHT, bold=True)

    # Aligned 150 mm Dimension along outer 45-deg edge of Front Diagonal Brace
    add_aligned_dim_tcvn(
        msp,
        (px1, foot_top + BRACE_LEG),
        (px1 + BRACE_LEG, foot_top),
        distance=58.0,
        text_override="<> (4×)",
    )

    # Top Horizontal Dimension (y = 3350): 20 mm upright depth
    add_linear_dim_tcvn(msp, (px0, SY1), (px1, SY1), (post_cx, SY1 + 100), 0, text_shift=(48.0, 0.0))

    # Right Vertical Dimensions (x = 2450): 20 (foot height) + 1480 (post cut length)
    vx_r = SX1 + 120.0
    add_linear_dim_tcvn(msp, (SX1, SY0), (px1, SY0 + FOOT_H), (vx_r, SY0 + 10), 90, text_shift=(-58.0, 0.0))
    add_linear_dim_tcvn(msp, (px1, SY0 + FOOT_H), (px1, SY1), (vx_r, SY0 + 760.0), 90)

    # Bottom Horizontal Dimensions: 200 (Back from centerline) | 300 (Front from centerline) and 500 overall
    add_linear_dim_tcvn(msp, (SX0, SY0), (post_cx, SY0), (SX0 + 100, SY0 - 125), 0)
    add_linear_dim_tcvn(msp, (post_cx, SY0), (SX1, SY0), (post_cx + 150, SY0 - 125), 0)
    add_linear_dim_tcvn(msp, (SX0, SY0), (SX1, SY0), (0.5 * (SX0 + SX1), SY0 - 255), 0)

    add_text(msp, "HÌNH CHIẾU CẠNH", 0.5 * (SX0 + SX1), SY0 - 380, 32.0, "TEXT",
             TextEntityAlignment.MIDDLE_CENTER, bold=True)


def draw_top_view(msp):
    """
    Hình chiếu bằng (Top View, First-Angle aligned vertically directly below Front View):
    - Top edge (TY1 = 1280) = PHÍA SAU (200 mm from upright centerline)
    - Upright centerline (y = 1280 - 200 = 1080)
    - Bottom edge (TY0 = 780) = PHÍA TRƯỚC (300 mm from upright centerline)
    - Base feet are 40 mm wide (laid flat) — FLUSH with 40 mm wide vertical posts!
    - 4 Diagonal Braces project 106.1 mm from post faces along feet (outer visible edge + inner hidden heel)
    """
    tcx = 0.5 * (TX0 + TX1)
    post_cy = TY1 - FOOT_BACK                 # 1080.0 (200 below top/Back edge, 300 above bottom/Front edge)
    by0, by1 = post_cy - 0.5 * TUBE_THIN, post_cy + 0.5 * TUBE_THIN  # 1070.0 .. 1090.0 (20 mm depth)

    # Top Horizontal Bar + 2 Vertical Posts viewed from top (x = 560..1440, y = 1070..1090)
    add_rect(msp, TX0, by0, TX0 + TUBE_WIDE, by1, "OBJ_THICK")
    add_rect(msp, TX0 + TUBE_WIDE, by0, TX1 - TUBE_WIDE, by1, "OBJ_THICK")
    add_rect(msp, TX1 - TUBE_WIDE, by0, TX1, by1, "OBJ_THICK")

    # 2 Base Feet laid flat + 4 Diagonal Braces (flush 40 mm wide: x = 560..600 and 1400..1440)
    y_front_tip = by0 - BRACE_LEG
    y_front_in = by0 - BRACE_LEG + BRACE_INNER_OFF
    y_back_tip = by1 + BRACE_LEG
    y_back_in = by1 + BRACE_LEG - BRACE_INNER_OFF

    for fx_a, fx_b in [(TX0, TX0 + TUBE_WIDE), (TX1 - TUBE_WIDE, TX1)]:
        # Front protruding foot (y = 780..1070) and Back protruding foot (y = 1090..1280)
        add_rect(msp, fx_a, TY0, fx_b, by0, "OBJ_THICK")
        add_rect(msp, fx_a, by1, fx_b, TY1, "OBJ_THICK")
        # Visible outer edges of front & back diagonal braces
        add_line(msp, fx_a, y_front_tip, fx_b, y_front_tip, "OBJ_THICK")
        add_line(msp, fx_a, y_back_tip, fx_b, y_back_tip, "OBJ_THICK")
        # Hidden inner heel edges of front & back diagonal braces (under sloped faces)
        add_line(msp, fx_a, y_front_in, fx_b, y_front_in, "HIDDEN")
        add_line(msp, fx_a, y_back_in, fx_b, y_back_in, "HIDDEN")
        # Centerline of each foot
        add_line(msp, 0.5 * (fx_a + fx_b), TY0 - 30, 0.5 * (fx_a + fx_b), TY1 + 30, "CENTER")

    # Horizontal Centerline through Upright Plane + Vertical Symmetry Axis
    add_line(msp, TX0 - 55, post_cy, TX1 + 55, post_cy, "CENTER")
    add_line(msp, tcx, TY0 - 45, tcx, TY1 + 45, "CENTER")

    # Clear Front / Back labels inside open middle area
    add_text(msp, "PHÍA SAU (200)", tcx + 120, TY1 - 35, 18.0, "TEXT", TextEntityAlignment.MIDDLE_LEFT, bold=True)
    add_text(msp, "PHÍA TRƯỚC (300)", tcx + 120, TY0 + 35, 18.0, "TEXT", TextEntityAlignment.MIDDLE_LEFT, bold=True)

    # Left Vertical Dimensions: 290 (Front overhang) | 20 (post depth) | 190 (Back overhang) & 500 overall
    add_linear_dim_tcvn(msp, (TX0, TY0), (TX0, by0), (TX0 - 135, 0.5 * (TY0 + by0)), 90)
    add_linear_dim_tcvn(msp, (TX0, by0), (TX0, by1), (TX0 - 135, post_cy), 90, text_shift=(-45.0, 0.0))
    add_linear_dim_tcvn(msp, (TX0, by1), (TX0, TY1), (TX0 - 135, 0.5 * (by1 + TY1)), 90)
    add_linear_dim_tcvn(msp, (TX0, TY0), (TX0, TY1), (TX0 - 275, 0.5 * (TY0 + TY1)), 90)

    # Bottom Horizontal Dimensions: 40 | 800 | 40 (y = 655) and 840 center-to-center (y = 525)
    add_linear_dim_tcvn(msp, (TX0, TY0), (TX0 + TUBE_WIDE, TY0), (TX0 + 20, TY0 - 125), 0, text_shift=(-52.0, 0.0))
    add_linear_dim_tcvn(msp, (TX0 + TUBE_WIDE, TY0), (TX1 - TUBE_WIDE, TY0), (tcx, TY0 - 125), 0)
    add_linear_dim_tcvn(msp, (TX1 - TUBE_WIDE, TY0), (TX1, TY0), (TX1 - 20, TY0 - 125), 0, text_shift=(52.0, 0.0))
    add_linear_dim_tcvn(msp, (TX0 + 20, TY0), (TX1 - 20, TY0), (tcx, TY0 - 255), 0)

    add_text(msp, "HÌNH CHIẾU BẰNG", tcx, TY0 - 380, 32.0, "TEXT", TextEntityAlignment.MIDDLE_CENTER, bold=True)


def add_rounded_rect_path(msp_or_hatch, x1, y1, x2, y2, r, layer=None, cw=False):
    """Build polyline vertices for rounded rectangle (smooth 8-seg corners for crisp CAD & HATCH)."""
    pts = []
    corners = [
        (x1 + r, y1 + r, math.pi, 1.5 * math.pi),
        (x2 - r, y1 + r, 1.5 * math.pi, 2.0 * math.pi),
        (x2 - r, y2 - r, 0.0, 0.5 * math.pi),
        (x1 + r, y2 - r, 0.5 * math.pi, math.pi),
    ]
    steps = 8
    for cx, cy, a0, a1 in corners:
        for k in range(steps + 1):
            ang = a0 + (a1 - a0) * k / steps
            pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    if cw:
        pts.reverse()
    if layer is not None:
        add_poly(msp_or_hatch, pts, layer, close=True)
    return pts


def draw_section_detail_aa(msp):
    """Mặt cắt trích A-A: Thép hộp 20 x 40 x 1.2 mm drawn at 10x Model (= 1:1 on A2 paper)."""
    cx, cy = 2080.0, 960.0
    w, h, t = 400.0, 200.0, 12.0   # 40 x 20 x 1.2 mm scaled 10x
    x1, x2 = cx - 0.5 * w, cx + 0.5 * w
    y1, y2 = cy - 0.5 * h, cy + 0.5 * h

    outer_pts = add_rounded_rect_path(msp, x1, y1, x2, y2, r=20.0, layer="OBJ_THICK")
    inner_pts = add_rounded_rect_path(msp, x1 + t, y1 + t, x2 - t, y2 - t, r=8.0, layer="OBJ_THICK", cw=True)

    # Steel ANSI31 45-degree hatch inside 1.2 mm wall
    hatch = msp.add_hatch(dxfattribs={"layer": "HATCH"})
    hatch.paths.add_polyline_path(outer_pts, is_closed=True, flags=1)
    hatch.paths.add_polyline_path(inner_pts, is_closed=True, flags=16)
    hatch.set_pattern_fill("ANSI31", scale=10.0)

    add_line(msp, x1 - 45, cy, x2 + 45, cy, "CENTER")
    add_line(msp, cx, y1 - 45, cx, y2 + 45, "CENTER")

    add_linear_dim_tcvn(msp, (x1, y2), (x2, y2), (cx, y2 + 70), 0, dimstyle="TCVN_DETAIL_10X")
    add_linear_dim_tcvn(msp, (x2, y1), (x2, y2), (x2 + 75, cy), 90, dimstyle="TCVN_DETAIL_10X")
    add_linear_dim_tcvn(
        msp, (x1, y1), (x1 + t, y1), (x1 + 0.5 * t, y1 - 70), 0,
        dimstyle="TCVN_DETAIL_10X", text_shift=(-58.0, 0.0),
    )
    add_text(msp, "Chiều dày t = 1.2 mm", x1 + t + 55, y1 - 72, 20.0, "TEXT",
             TextEntityAlignment.MIDDLE_LEFT, bold=True)

    add_text(msp, "MẶT CẮT A–A (THÉP HỘP 20×40×1.2)", cx, y1 - 155, 28.0, "TEXT",
             TextEntityAlignment.MIDDLE_CENTER, bold=True)
    add_text(msp, "Tỷ lệ trên bản in 1:1 (phóng đại 10:1 so với hình chiếu)", cx, y1 - 205, 21.0, "TEXT",
             TextEntityAlignment.MIDDLE_CENTER)


def _vsub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _vdot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _vcross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _vnorm(a):
    l = math.sqrt(_vdot(a, a)) or 1.0
    return (a[0] / l, a[1] / l, a[2] / l)


def _make_box_solid(x0, x1, y0, y1, z0, z1):
    """Return (faces_list, edges_list) for an axis-aligned box solid."""
    v = [
        (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
        (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1),
    ]
    raw_faces = [
        ((0, 3, 7, 4), (-1.0, 0.0, 0.0)),   # -X
        ((1, 2, 6, 5), (1.0, 0.0, 0.0)),    # +X
        ((0, 1, 5, 4), (0.0, -1.0, 0.0)),   # -Y
        ((3, 2, 6, 7), (0.0, 1.0, 0.0)),    # +Y
        ((0, 1, 2, 3), (0.0, 0.0, -1.0)),   # -Z
        ((4, 5, 6, 7), (0.0, 0.0, 1.0)),    # +Z
    ]
    faces = []
    for idx_tuple, nrm in raw_faces:
        pts = [v[i] for i in idx_tuple]
        d = _vdot(nrm, pts[0])
        faces.append((pts, nrm, d))
    edge_pairs = [
        (0, 1), (1, 2), (2, 3), (3, 0),
        (4, 5), (5, 6), (6, 7), (7, 4),
        (0, 4), (1, 5), (2, 6), (3, 7),
    ]
    edges = [(v[i], v[j]) for i, j in edge_pairs]
    return faces, edges


def _make_brace_prism(x0, x1, is_front):
    """Return (faces_list, edges_list) for a 45-deg mitered 150 mm diagonal brace extruded along x0..x1."""
    zf = FOOT_H
    if is_front:
        yz = [
            (-10.0 - BRACE_LEG, zf),
            (-10.0 - BRACE_LEG + BRACE_INNER_OFF, zf),
            (-10.0, zf + BRACE_LEG - BRACE_INNER_OFF),
            (-10.0, zf + BRACE_LEG),
        ]
    else:
        yz = [
            (10.0 + BRACE_LEG, zf),
            (10.0 + BRACE_LEG - BRACE_INNER_OFF, zf),
            (10.0, zf + BRACE_LEG - BRACE_INNER_OFF),
            (10.0, zf + BRACE_LEG),
        ]

    # 8 vertices: 0..3 at x0, 4..7 at x1
    v = [(x0, y, z) for (y, z) in yz] + [(x1, y, z) for (y, z) in yz]
    cx = 0.5 * (x0 + x1)
    cy = sum(p[1] for p in v) / 8.0
    cz = sum(p[2] for p in v) / 8.0
    centroid = (cx, cy, cz)

    raw_face_indices = [
        (0, 1, 2, 3),   # x = x0 side
        (4, 5, 6, 7),   # x = x1 side
        (0, 1, 5, 4),   # bottom miter sitting on foot z = 20
        (1, 2, 6, 5),   # inner 45-deg sloped face
        (2, 3, 7, 6),   # vertical miter against post y = +-10
        (3, 0, 4, 7),   # outer 45-deg sloped face (L = 150 mm)
    ]
    faces = []
    for idx_tuple in raw_face_indices:
        pts = [v[i] for i in idx_tuple]
        nrm = _vnorm(_vcross(_vsub(pts[1], pts[0]), _vsub(pts[2], pts[0])))
        if _vdot(nrm, _vsub(pts[0], centroid)) < 0.0:
            nrm = (-nrm[0], -nrm[1], -nrm[2])
        d = _vdot(nrm, pts[0])
        faces.append((pts, nrm, d))

    edge_pairs = [
        (0, 1), (1, 2), (2, 3), (3, 0),
        (4, 5), (5, 6), (6, 7), (7, 4),
        (0, 4), (1, 5), (2, 6), (3, 7),
    ]
    edges = [(v[i], v[j]) for i, j in edge_pairs]
    return faces, edges


def draw_3d_isometric_view(msp):
    """
    Hình chiếu 3D (Trục đo vuông góc đều quy ước, p = q = r = 1, TCVN 11:2008).
    Exact 3D general convex-polyhedron hidden-line removal across all 10 solids:
    - 2 Base Feet laid flat (40 x 20 mm, L = 500 mm: y = -300..+200)
    - 2 Vertical Posts (40 x 20 mm, z = 20..1500) flush on feet
    - 2 Upper Horizontal Crossbars (z = 700..740 and z = 1460..1500; NO lower tie bar)
    - 4 Diagonal Gusset Braces (20 x 40 mm laid flat, L = 150 mm @ 45 deg: 2 front, 2 back)
    """
    cos30 = math.cos(math.radians(30.0))
    sin30 = 0.5
    d_cam = (-1.0, -1.0, 1.0)

    def proj(p):
        x, y, z = p
        return (ISO_OX + (x - y) * cos30, ISO_OY + (x + y) * sin30 + z)

    def depth(p):
        return _vdot(p, d_cam)

    # Build 10 solids: (solid_idx, faces, edges)
    solids = [
        _make_box_solid(0.0, 40.0, -300.0, 200.0, 0.0, 20.0),               # Left foot
        _make_box_solid(840.0, 880.0, -300.0, 200.0, 0.0, 20.0),            # Right foot
        _make_box_solid(0.0, 40.0, -10.0, 10.0, 20.0, 1500.0),              # Left post
        _make_box_solid(840.0, 880.0, -10.0, 10.0, 20.0, 1500.0),           # Right post
        _make_box_solid(40.0, 840.0, -10.0, 10.0, WORK_BOT_Z0, WORK_BOT_Z1),# Working bottom bar
        _make_box_solid(40.0, 840.0, -10.0, 10.0, TOP_BAR_Z0, TOP_BAR_Z1),  # Top bar
        _make_brace_prism(0.0, 40.0, is_front=True),                        # Left front brace (150 mm)
        _make_brace_prism(0.0, 40.0, is_front=False),                       # Left back brace (150 mm)
        _make_brace_prism(840.0, 880.0, is_front=True),                     # Right front brace (150 mm)
        _make_brace_prism(840.0, 880.0, is_front=False),                    # Right back brace (150 mm)
    ]

    # Collect strictly front-facing faces as 2D occluders (dot(N, d_cam) > 1e-6)
    occluders = []
    for s_idx, (faces, _) in enumerate(solids):
        for pts3, nrm, d_plane in faces:
            nd = _vdot(nrm, d_cam)
            if nd > 1e-6:
                poly2d = [proj(p) for p in pts3]
                occluders.append((s_idx, nrm, d_plane, nd, poly2d))

    def ray_hit_face(uv, nrm, d_plane, nd):
        u, v = uv
        x0 = (u - ISO_OX) / cos30
        z0 = (v - ISO_OY) - 0.5 * x0
        p0 = (x0, 0.0, z0)
        t = (d_plane - _vdot(nrm, p0)) / nd
        return (x0 + t * d_cam[0], t * d_cam[1], z0 + t * d_cam[2])

    def clip_2d_segment_to_poly(p0, p1, poly):
        t0, t1 = 0.0, 1.0
        du, dv = p1[0] - p0[0], p1[1] - p0[1]
        n = len(poly)
        area = sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1] for i in range(n))
        if abs(area) < 1e-6:
            return None
        sign = 1.0 if area > 0 else -1.0
        for i in range(n):
            a = poly[i]
            b = poly[(i + 1) % n]
            ex, ey = b[0] - a[0], b[1] - a[1]
            nx, ny = -ey * sign, ex * sign
            num = nx * (p0[0] - a[0]) + ny * (p0[1] - a[1])
            den = nx * du + ny * dv
            if abs(den) < 1e-12:
                if num < -1e-9:
                    return None
            else:
                t = -num / den
                if den > 0:
                    t0 = max(t0, t)
                else:
                    t1 = min(t1, t)
            if t0 >= t1 - 1e-9:
                return None
        return (t0, t1)

    def subtract_intervals(intervals, cut):
        ca, cb = cut
        out = []
        for a, b in intervals:
            if cb <= a + 1e-9 or ca >= b - 1e-9:
                out.append((a, b))
            else:
                if ca > a + 1e-9:
                    out.append((a, ca))
                if cb < b - 1e-9:
                    out.append((cb, b))
        return out

    def edge_visible_on_own_solid(p3_a, p3_b, faces):
        """An edge is potentially visible if at least one adjacent face has dot(N, d_cam) >= -1e-6."""
        pm = (0.5 * (p3_a[0] + p3_b[0]), 0.5 * (p3_a[1] + p3_b[1]), 0.5 * (p3_a[2] + p3_b[2]))
        for _, nrm, d_plane in faces:
            if abs(_vdot(nrm, pm) - d_plane) < 1e-4:
                if _vdot(nrm, d_cam) >= -1e-6:
                    return True
        return False

    drawn_segments = []
    for s_idx, (faces, edges) in enumerate(solids):
        for p3_a, p3_b in edges:
            if not edge_visible_on_own_solid(p3_a, p3_b, faces):
                continue
            u0 = proj(p3_a)
            u1 = proj(p3_b)
            vis_intervals = [(0.0, 1.0)]
            for f_solid, nrm, d_plane, nd, poly2d in occluders:
                if f_solid == s_idx:
                    continue
                hit = clip_2d_segment_to_poly(u0, u1, poly2d)
                if hit is None:
                    continue
                ta, tb = hit
                tm = 0.5 * (ta + tb)
                pm_edge = (
                    p3_a[0] + tm * (p3_b[0] - p3_a[0]),
                    p3_a[1] + tm * (p3_b[1] - p3_a[1]),
                    p3_a[2] + tm * (p3_b[2] - p3_a[2]),
                )
                um = (u0[0] + tm * (u1[0] - u0[0]), u0[1] + tm * (u1[1] - u0[1]))
                qm_face = ray_hit_face(um, nrm, d_plane, nd)
                if depth(qm_face) > depth(pm_edge) + 1e-3:
                    vis_intervals = subtract_intervals(vis_intervals, (ta, tb))
                    if not vis_intervals:
                        break
            for ta, tb in vis_intervals:
                sa = (round(u0[0] + ta * (u1[0] - u0[0]), 3), round(u0[1] + ta * (u1[1] - u0[1]), 3))
                sb = (round(u0[0] + tb * (u1[0] - u0[0]), 3), round(u0[1] + tb * (u1[1] - u0[1]), 3))
                if math.hypot(sb[0] - sa[0], sb[1] - sa[1]) > 0.2:
                    drawn_segments.append(tuple(sorted([sa, sb])))

    for (p1, p2) in sorted(set(drawn_segments)):
        add_line(msp, p1[0], p1[1], p2[0], p2[1], "OBJ_THICK")

    # Isometric Envelope Dimensions (p = q = r = 1 -> associative 1:1 dims!)
    # 1. Outer Width = 880 mm along top front edge
    add_aligned_dim_tcvn(msp, proj((0.0, -10.0, 1500.0)), proj((880.0, -10.0, 1500.0)), distance=140.0)
    # 2. Total Height = 1500 mm on right side
    p_rt_bot = proj((880.0, -10.0, 0.0))
    p_rt_top = proj((880.0, -10.0, 1500.0))
    add_linear_dim_tcvn(msp, p_rt_bot, p_rt_top, (3955.0, 0.5 * (p_rt_bot[1] + p_rt_top[1])), 90)
    # 3. Foot length = 500 mm along bottom outer edge of left foot
    add_aligned_dim_tcvn(msp, proj((0.0, 200.0, 0.0)), proj((0.0, -300.0, 0.0)), distance=-120.0)

    # Front label clear of Balloon 3, Balloon 4, and BOM border
    p_front = proj((880.0, -300.0, 0.0))
    add_text(msp, "PHÍA TRƯỚC (300 mm)", p_front[0] - 42.0, p_front[1] - 58.0, 18.5, "TEXT",
             TextEntityAlignment.MIDDLE_CENTER, bold=True)

    # Numbered Callout Balloons (1..4) matching BOM Table
    add_balloon(msp, proj((40.0, -10.0, 1120.0)), (3060.0, 2480.0), "1")    # Thanh trụ đứng (L=1480)
    add_balloon(msp, proj((440.0, -10.0, 720.0)), (3360.0, 1980.0), "2")    # Thanh giằng ngang trên (L=800)
    add_balloon(msp, proj((860.0, -155.0, 10.0)), (3495.0, 1120.0), "3")    # Thanh chân đế đặt nằm (L=500)
    add_balloon(msp, proj((860.0, -55.0, 81.0)), (3410.0, 1490.0), "4")     # Thanh giá đỡ chéo chân (L=150)

    cx_3d = 3285.0
    add_text(msp, "HÌNH CHIẾU 3D (TRỤC ĐO VUÔNG GÓC ĐỀU)", cx_3d, 760.0, 32.0, "TEXT",
             TextEntityAlignment.MIDDLE_CENTER, bold=True)
    add_text(msp, "Tỷ lệ trục đo 1:1 (p = q = r = 1 • TCVN 11:2008) • Khung xương trống", cx_3d, 705.0, 22.0, "TEXT",
             TextEntityAlignment.MIDDLE_CENTER)


def draw_first_angle_symbol(msp, cx, cy):
    """Official TCVN 8-30 / ISO 128 First-Angle Projection symbol (truncated cone + concentric circles)."""
    x_l, x_r = cx - 95.0, cx - 25.0
    add_poly(msp, [(x_l, cy - 17), (x_r, cy - 32), (x_r, cy + 32), (x_l, cy + 17)], "OBJ_THICK", close=True)
    ccx = cx + 52.0
    msp.add_circle((ccx, cy), 32.0, dxfattribs={"layer": "OBJ_THICK"})
    msp.add_circle((ccx, cy), 17.0, dxfattribs={"layer": "OBJ_THICK"})
    add_line(msp, x_l - 20, cy, ccx + 48, cy, "CENTER")
    add_line(msp, ccx, cy - 48, ccx, cy + 48, "CENTER")


def draw_right_panel_tables_and_title(msp):
    """
    Right column (x = 4040 .. 5840, width = 1800 units = 180 mm exact TCVN width on A2):
    1. Top: First-Angle Symbol + Layer Legend (y = 2900 .. 4020)
    2. Upper-Mid: Technical Specifications & Fabrication Notes (y = 1600 .. 2840)
    3. Lower-Mid: BOM Table (y = 660 .. 1540, stacked directly atop Title Block)
    4. Bottom: Standard TCVN 7285 / TCVN 3821-83 Title Block (y = 100 .. 660 -> 180 x 56 mm on A2)
    """
    RX0, RX1 = 4040.0, 5840.0
    RCX = 0.5 * (RX0 + RX1)  # 4940.0

    # -------------------------------------------------------------------------
    # 1. Projection Convention & Layer Legend Box (y = 2900 .. 4020)
    # -------------------------------------------------------------------------
    add_rect(msp, RX0, 2900, RX1, 4020, "BORDER")
    add_line(msp, RX0, 3915, RX1, 3915, "OBJ_THIN")
    add_text(msp, "QUY ƯỚC CHIẾU & PHÂN CẤP NÉT VẼ TCVN 8-20", RCX, 3967.5, 26.0,
             "TEXT", TextEntityAlignment.MIDDLE_CENTER, bold=True)

    add_line(msp, RX0, 3700, RX1, 3700, "OBJ_THIN")
    add_line(msp, RX0 + 480, 3700, RX0 + 480, 3915, "OBJ_THIN")
    draw_first_angle_symbol(msp, RX0 + 240, 3807.5)
    add_text(msp, "Phương pháp chiếu: Góc chiếu thứ nhất (TCVN 8-30 / ISO 128-30)",
             RX0 + 515, 3842, 22.0, "TEXT", TextEntityAlignment.MIDDLE_LEFT, bold=True)
    add_text(msp, "Hình chiếu đứng (chính), Hình chiếu cạnh đặt bên phải, Hình chiếu bằng đặt bên dưới.",
             RX0 + 515, 3772, 19.5, "TEXT", TextEntityAlignment.MIDDLE_LEFT)

    l_cols = [RX0 + 280, RX0 + 700, RX0 + 960]
    for lx in l_cols:
        add_line(msp, lx, 2900, lx, 3700, "OBJ_THIN")
    add_line(msp, RX0, 3600, RX1, 3600, "OBJ_THIN")
    for htxt, hx in [
        ("Nét vẽ", RX0 + 140),
        ("Layer AutoCAD", 0.5 * (RX0 + 280 + RX0 + 700)),
        ("Bề dày in", 0.5 * (RX0 + 700 + RX0 + 960)),
        ("Công dụng trên bản vẽ", 0.5 * (RX0 + 960 + RX1)),
    ]:
        add_text(msp, htxt, hx, 3650, 20.5, "TEXT", TextEntityAlignment.MIDDLE_CENTER, bold=True)

    line_rows = [
        ("BORDER", "0.70 mm", "Khung bản vẽ, khung tên TCVN, bảng kê", "BORDER"),
        ("OBJ_THICK", "0.50 mm", "Đường bao thấy khung thép hộp 20×40 & 3D", "OBJ_THICK"),
        ("OBJ_THIN", "0.25 mm", "Đường phụ, mặt đất, kẻ ô bảng kê", "OBJ_THIN"),
        ("HIDDEN", "0.20 mm", "Cạnh khuất thanh ngang & thanh giá đỡ chéo", "HIDDEN"),
        ("CENTER", "0.18 mm", "Trục tâm đối xứng, tim trụ, đường cắt A–A", "CENTER"),
        ("DIM", "0.18 mm", "Đường gióng, đường kích thước TCVN 1:1", "DIM"),
        ("HATCH", "0.15 mm", "Ký hiệu mặt cắt thép ANSI31 & nền đất", "HATCH"),
    ]
    l_rh = 700.0 / len(line_rows)
    for idx, (lyr, lw_str, desc, sample_lyr) in enumerate(line_rows):
        yb = 3600.0 - (idx + 1) * l_rh
        ym = yb + 0.5 * l_rh
        if idx < len(line_rows) - 1:
            add_line(msp, RX0, yb, RX1, yb, "OBJ_THIN")
        add_line(msp, RX0 + 40, ym, RX0 + 240, ym, sample_lyr)
        add_text(msp, lyr, 0.5 * (l_cols[0] + l_cols[1]), ym, 19.0, "TEXT", TextEntityAlignment.MIDDLE_CENTER, bold=True)
        add_text(msp, lw_str, 0.5 * (l_cols[1] + l_cols[2]), ym, 19.0, "TEXT", TextEntityAlignment.MIDDLE_CENTER)
        add_text(msp, desc, l_cols[2] + 25.0, ym, 18.5, "TEXT", TextEntityAlignment.MIDDLE_LEFT)

    # -------------------------------------------------------------------------
    # 2. Technical Specifications & Fabrication Notes (y = 1600 .. 2840)
    # -------------------------------------------------------------------------
    add_rect(msp, RX0, 1600, RX1, 2840, "BORDER")
    add_line(msp, RX0, 2735, RX1, 2735, "OBJ_THIN")
    add_text(msp, "YÊU CẦU KỸ THUẬT & THÔNG SỐ CHẾ TẠO (TCVN)", RCX, 2787.5, 26.0,
             "TEXT", TextEntityAlignment.MIDDLE_CENTER, bold=True)

    tech_notes = [
        "1. Tỷ lệ thiết kế trong Model Space đúng 1:1 (1 đơn vị = 1 mm); xuất in khổ ISO A2 tỷ lệ 1:10.",
        "2. Tiêu chuẩn áp dụng: TCVN 7285:2003 (Khổ giấy), TCVN 8-20:2002 (Nét vẽ),",
        "   TCVN 7583-1 / TCVN 5705:1993 (Ghi kích thước), TCVN 3821-83 (Khung tên kỹ thuật).",
        "3. Vật liệu chế tạo: Thép hộp chữ nhật 20×40 mm, chiều dày thành t = 1.2 mm (1 li 2), thép CT3.",
        "4. Phủ bì khung giá đỡ: Rộng 880 mm (40+800+40) × Cao 1500 mm × Sâu chân đế 500 mm (2 chân).",
        "5. Khung mặt làm việc: Rộng phủ bì 880 mm × Cao 800 mm (z = 1500→700 mm); chỉ có 2 thanh ngang trên,",
        "   không có thanh cố định bên dưới, chưa lắp tấm nền và các chi tiết làm việc.",
        "6. Chân đế đặt nằm ngang (mặt 40 mm nằm, cao 20 mm), bố trí lệch tâm chịu tải về phía trước:",
        "   300 mm phía trước & 200 mm phía sau tính từ tim trụ; trụ đứng hàn trực tiếp lên mặt 40 mm.",
        "7. Gia cường chân đế bằng 4 thanh giá đỡ chéo vát 45° dài 150 mm (thép hộp 20×40×1.2 đặt nằm,",
        "   2 thanh trước & 2 thanh sau) hàn kín vào chân đế và trụ đứng; bịt 4 đầu chân, sơn phủ.",
    ]
    for i, line in enumerate(tech_notes):
        add_text(msp, line, RX0 + 28.0, 2675.0 - i * 96.0, 19.5, "TEXT")

    # -------------------------------------------------------------------------
    # 3. BOM Table / Bảng kê chi tiết (stacked atop Title Block: y = 660 .. 1540)
    # -------------------------------------------------------------------------
    add_rect(msp, RX0, 660, RX1, 1540, "BORDER")
    add_line(msp, RX0, 1440, RX1, 1440, "BORDER")
    add_text(msp, "BẢNG KÊ CHI TIẾT KHUNG THÉP HỘP 20×40×1.2 mm", RCX, 1490.0, 25.0,
             "TEXT", TextEntityAlignment.MIDDLE_CENTER, bold=True)

    c1, c2, c3, c4 = RX0 + 135.0, RX0 + 735.0, RX0 + 1235.0, RX0 + 1375.0
    for cx in (c1, c2, c3, c4):
        add_line(msp, cx, 660, cx, 1440, "OBJ_THIN")
    add_line(msp, RX0, 1345, RX1, 1345, "OBJ_THIN")

    for hdr, hx in [
        ("Vị trí", 0.5 * (RX0 + c1)),
        ("Tên chi tiết / Bộ phận", 0.5 * (c1 + c2)),
        ("Quy cách cắt (mm)", 0.5 * (c2 + c3)),
        ("SL", 0.5 * (c3 + c4)),
        ("Vật liệu / Ghi chú", 0.5 * (c4 + RX1)),
    ]:
        add_text(msp, hdr, hx, 1392.5, 20.0, "TEXT", TextEntityAlignment.MIDDLE_CENTER, bold=True)

    bom_rows = [
        ("1", "Thanh trụ đứng khung", "20 × 40 × 1.2; L = 1480", "2", "Thép CT3 (mặt 40 ra trước)"),
        ("2", "Thanh giằng ngang trên (2 thanh)", "20 × 40 × 1.2; L = 800", "2", "Thép CT3 (không có thanh dưới)"),
        ("3", "Thanh chân đế sa bàn (đặt nằm)", "20 × 40 × 1.2; L = 500", "2", "Nằm 40 (300 trước / 200 sau)"),
        ("4", "Thanh giá đỡ chéo chân (vát 45°)", "20 × 40 × 1.2; L = 150", "4", "Hàn chân–trụ (2 trước, 2 sau)"),
        ("—", "Khung vùng mặt làm việc (trống)", "880 × 800 (lọt lòng 800×720)", "1", "Tính từ z = 1500→700 (trống)"),
        ("TỔNG", "Tổng chiều dài phôi thép hộp", "2×1480+2×800+2×500+4×150 = 6160", "10", "≈ 6.16 m (~6.7 kg lý thuyết)"),
    ]
    rh = (1345.0 - 660.0) / len(bom_rows)
    for idx, (pos, name, spec, qty, note) in enumerate(bom_rows):
        yb = 1345.0 - (idx + 1) * rh
        ym = yb + 0.5 * rh
        if idx < len(bom_rows) - 1:
            add_line(msp, RX0, yb, RX1, yb, "OBJ_THIN")
        is_sum = pos == "TỔNG"
        add_text(msp, pos, 0.5 * (RX0 + c1), ym, 19.5, "TEXT", TextEntityAlignment.MIDDLE_CENTER, bold=True)
        add_text(msp, name, c1 + 16.0, ym, 18.5, "TEXT", TextEntityAlignment.MIDDLE_LEFT, bold=is_sum)
        add_text(msp, spec, c2 + 14.0, ym, 15.6 if is_sum else 17.5, "TEXT", TextEntityAlignment.MIDDLE_LEFT, bold=is_sum)
        add_text(msp, qty, 0.5 * (c3 + c4), ym, 19.5, "TEXT", TextEntityAlignment.MIDDLE_CENTER, bold=True)
        add_text(msp, note, c4 + 16.0, ym, 17.2 if is_sum else 17.8, "TEXT", TextEntityAlignment.MIDDLE_LEFT, bold=is_sum)

    # -------------------------------------------------------------------------
    # 4. Standard TCVN 7285 / TCVN 3821-83 Title Block (y = 100 .. 660 -> 180 x 56 mm)
    # -------------------------------------------------------------------------
    add_rect(msp, RX0, 100, RX1, 660, "BORDER")
    add_line(msp, RX0, 510, RX1, 510, "BORDER")
    for y_row in (428, 346, 264, 182):
        add_line(msp, RX0, y_row, RX1, y_row, "OBJ_THIN")

    vx1, vx2, vx3, vx4 = RX0 + 280, RX0 + 760, RX0 + 1000, RX0 + 1320
    for vx in (vx1, vx2, vx3):
        add_line(msp, vx, 100, vx, 510, "OBJ_THIN")
    add_line(msp, vx4, 100, vx4, 510, "BORDER")
    add_line(msp, vx4 + 260, 182, vx4 + 260, 264, "OBJ_THIN")

    add_text(msp, "KHUNG GIÁ ĐỠ MÔ HÌNH NÂNG HẠ KÍNH (TỶ LỆ 1:1)",
             RCX, 610, 30.0, "TEXT", TextEntityAlignment.MIDDLE_CENTER, bold=True)
    add_text(msp, "Đề tài: Thiết Kế Và Chế Tạo Mô Hình Điều Khiển Nâng Hạ Kính Trên Cơ Sở Xe Ford Territory",
             RCX, 550, 20.5, "TEXT", TextEntityAlignment.MIDDLE_CENTER)

    for col_txt, cx in [
        ("Chức danh", 0.5 * (RX0 + vx1)),
        ("Họ và tên", 0.5 * (vx1 + vx2)),
        ("Ký", 0.5 * (vx2 + vx3)),
        ("Ngày", 0.5 * (vx3 + vx4)),
    ]:
        add_text(msp, col_txt, cx, 469, 20.0, "TEXT", TextEntityAlignment.MIDDLE_CENTER, bold=True)

    sig_rows = [
        ("SVTH", "Nguyễn Minh Toàn", "", "05/12/2026", 387),
        ("GVHD", "Nguyễn Thành Tâm", "", "", 305),
        ("Duyệt", "ĐỒ ÁN TỐT NGHIỆP", "", "", 223),
        ("Đơn vị", "CNKT Ô TÔ", "", "TCVN", 141),
    ]
    for role, name, sign, dt, ym in sig_rows:
        add_text(msp, role, 0.5 * (RX0 + vx1), ym, 19.5, "TEXT", TextEntityAlignment.MIDDLE_CENTER, bold=True)
        add_text(msp, name, 0.5 * (vx1 + vx2), ym, 19.5, "TEXT", TextEntityAlignment.MIDDLE_CENTER, bold=(role == "SVTH"))
        add_text(msp, sign, 0.5 * (vx2 + vx3), ym, 18.5, "TEXT", TextEntityAlignment.MIDDLE_CENTER)
        add_text(msp, dt, 0.5 * (vx3 + vx4), ym, 18.5, "TEXT", TextEntityAlignment.MIDDLE_CENTER)

    rmx = 0.5 * (vx4 + RX1)
    add_text(msp, "Ký hiệu bản vẽ:", rmx, 487, 16.5, "TEXT", TextEntityAlignment.MIDDLE_CENTER)
    add_text(msp, "FT-TER-STAND-1-1", rmx, 452, 20.5, "TEXT", TextEntityAlignment.MIDDLE_CENTER, bold=True)

    add_text(msp, "Vật liệu khung:", rmx, 405, 16.5, "TEXT", TextEntityAlignment.MIDDLE_CENTER)
    add_text(msp, "Thép hộp 20×40×1.2", rmx, 370, 20.0, "TEXT", TextEntityAlignment.MIDDLE_CENTER, bold=True)

    add_text(msp, "Tỷ lệ Model / In:", rmx, 323, 16.5, "TEXT", TextEntityAlignment.MIDDLE_CENTER)
    add_text(msp, "1:1  /  1:10 (A2)", rmx, 288, 20.0, "TEXT", TextEntityAlignment.MIDDLE_CENTER, bold=True)

    add_text(msp, "Tờ", vx4 + 130, 241, 16.5, "TEXT", TextEntityAlignment.MIDDLE_CENTER)
    add_text(msp, "1", vx4 + 130, 206, 22.0, "TEXT", TextEntityAlignment.MIDDLE_CENTER, bold=True)
    add_text(msp, "Số tờ", vx4 + 390, 241, 16.5, "TEXT", TextEntityAlignment.MIDDLE_CENTER)
    add_text(msp, "1", vx4 + 390, 206, 22.0, "TEXT", TextEntityAlignment.MIDDLE_CENTER, bold=True)

    add_text(msp, "Khổ giấy: ISO A2", rmx, 141, 20.5, "TEXT", TextEntityAlignment.MIDDLE_CENTER, bold=True)


def main():
    doc = setup_document()
    msp = doc.modelspace()

    draw_tcvn_a2_sheet_1_10(msp)
    draw_front_view(msp)
    draw_side_view(msp)
    draw_top_view(msp)
    draw_section_detail_aa(msp)
    draw_3d_isometric_view(msp)
    draw_right_panel_tables_and_title(msp)

    doc.set_modelspace_vport(height=4320, center=(2970, 2100))
    out_dir = Path(__file__).resolve().parent
    out_dxf = out_dir / "ford-territory-stand-frame-1-1.dxf"
    doc.saveas(str(out_dxf))
    print(f"Generated Updated 1:1 TCVN Stand Frame DXF with 4x150mm Braces: {out_dxf}")


if __name__ == "__main__":
    main()
