"""
AutoCAD DXF R2010 (AC1024) — Pure 1:1 Working Board for Sa Bàn / Formex (TCVN Standard)
Project: Thiết Kế Và Chế Tạo Mô Hình Điều Khiển Nâng Hạ Kính Trên Cơ Sở Xe Ford Territory
Mechanism: Single-Rail Cable Window Regulator (Cơ cấu nâng hạ kính cáp đơn, L_rail = 550 mm)

True 1:1 Geometry in Model Space (1 drawing unit = 1 mm, $INSUNITS = 4, $MEASUREMENT = 1):
- NO paper sheet border (A3/A2/etc.) — pure 1:1 working board from (0, 0) to (884, 800) mm
  for direct 1:1 large-format printing & mounting onto the sa bàn Formex panel.
- Overall Sa Bàn / Working Frame:     884 x 800 mm  (x = 0..884,   y = 0..800)
- Uniform perimeter border & gap:      15 mm
- Part 1 (Bảng tên đề tài):           854 x 120 mm  (x = 15..869,  y = 665..785)
- Part 2 (Vùng cơ khí hoạt động):    570 x 635 mm  (x = 15..585,  y = 15..650)
  - Actual Single-Rail Regulator Length: L = 550 mm (y = 34..584)
  - Compact Demo Glass / Mica:           420 x 230 mm (effective travel ~270 mm; max top y = 612 < 650!)
  - Safety clearance below Part 1 gap:   38 mm below y = 650 (zero overshoot!)
- Part 3 (Vùng hệ thống điện):        269 x 635 mm  (x = 600..869, y = 15..650)
- All text sizes comply with TCVN 7284-2:2003 (>= 7.0 mm minimum) to prevent AutoCAD
  zoom-out white greeking boxes and ensure full legibility on the 884 x 800 mm sa bàn.
"""

from pathlib import Path
import ezdxf
from ezdxf.enums import TextEntityAlignment


# TCVN 8-20:2002 / ISO 128-20 Layer Table for 1:1 Full-Scale Print (S = 0.70..1.20 mm, thin = 0.35 mm)
LAYER_SPECS = [
    ("FRAME_OUTER", 7, 120, "CONTINUOUS"),  # Đường bao khung làm việc 884x800 & 3 phân vùng (1.20 mm)
    ("OBJ_THICK", 7, 70, "CONTINUOUS"),     # Đường bao thấy chi tiết cơ khí, kính, motor, module (0.70 mm)
    ("OBJ_THIN", 4, 35, "CONTINUOUS"),      # Chi tiết phụ, lỗ bắt vít, tản nhiệt, đường dẫn (0.35 mm)
    ("ENCLOSURE", 5, 50, "DASHDOT_CAD"),    # Đường bao cụm thiết bị trong vùng điện (0.50 mm nét chấm gạch)
    ("HIDDEN", 2, 35, "DASHED_CAD"),        # Đường khuất phần ray/cáp nằm sau kính (0.35 mm nét đứt)
    ("CENTER", 1, 35, "CENTER_CAD"),        # Đường trục tâm đối xứng, tâm lỗ, trục motor/puli (0.35 mm)
    ("PHANTOM", 6, 35, "PHANTOM_CAD"),      # Vị trí cực trị hành trình kính ĐỈNH / ĐÁY (0.35 mm nét chấm gạch đôi)
    ("DIM", 3, 35, "CONTINUOUS"),           # Kích thước liên kết TCVN 1:1 đặt ngoài khung Formex (0.35 mm)
    ("HATCH", 8, 25, "CONTINUOUS"),         # Đường gạch mặt cắt & phản quang kính (0.25 mm)
    ("TEXT", 7, 35, "CONTINUOUS"),          # Chữ viết kỹ thuật Unicode chuẩn TCVN 7284-2 (0.35 mm)
]


# Exact 1:1 Working Frame Coordinates (Origin at (0, 0), 1 unit = 1 mm)
GAP = 15.0
FW = 884.0                                  # Overall working frame width = 884 mm
FH = 800.0                                  # Overall working frame height = 800 mm
FX0, FY0 = 0.0, 0.0
FX1, FY1 = FX0 + FW, FY0 + FH               # 884.0, 800.0
INNER_W = FW - 2.0 * GAP                    # 854.0 mm (15 + 854 + 15 = 884 mm)

# Part 1: Bảng tên đề tài (854 x 120 mm)
P1_H = 120.0
P1_X0, P1_X1 = FX0 + GAP, FX1 - GAP         # 15.0 .. 869.0 (W = 854)
P1_Y1 = FY1 - GAP                           # 785.0
P1_Y0 = P1_Y1 - P1_H                        # 665.0 (H = 120)

# Part 2: Vùng cơ khí hoạt động của kính (570 x 635 mm)
P2_X0 = FX0 + GAP                           # 15.0
P2_X1 = P2_X0 + 570.0                       # 585.0 (W = 570)
P2_Y0 = FY0 + GAP                           # 15.0
P2_Y1 = P1_Y0 - GAP                         # 650.0 (H = 635; gap to P1_Y0 = 15 mm)

# Part 3: Vùng hệ thống điện (269 x 635 mm)
P3_X0 = P2_X1 + GAP                         # 600.0 (gap to P2_X1 = 15 mm)
P3_X1 = P3_X0 + 269.0                       # 869.0 (W = 269; right margin = 884 - 869 = 15 mm)
P3_Y0, P3_Y1 = P2_Y0, P2_Y1                 # 15.0 .. 650.0 (H = 635)


def setup_document():
    doc = ezdxf.new("R2010", setup=True)
    doc.units = ezdxf.units.MM
    doc.header["$INSUNITS"] = 4
    doc.header["$MEASUREMENT"] = 1
    doc.header["$LTSCALE"] = 1.0  # True 1:1 linetype scale!
    doc.header["$QTEXTMODE"] = 0  # Always render crisp glyphs, never bounding boxes

    if "DASHED_CAD" not in doc.linetypes:
        doc.linetypes.add("DASHED_CAD", pattern=[12.0, 8.0, -4.0])
    if "CENTER_CAD" not in doc.linetypes:
        doc.linetypes.add("CENTER_CAD", pattern=[24.0, 15.0, -3.0, 3.0, -3.0])
    if "DASHDOT_CAD" not in doc.linetypes:
        doc.linetypes.add("DASHDOT_CAD", pattern=[20.0, 12.0, -2.5, 2.0, -3.5])
    if "PHANTOM_CAD" not in doc.linetypes:
        doc.linetypes.add("PHANTOM_CAD", pattern=[30.0, 15.0, -3.0, 2.5, -3.0, 2.5, -4.0])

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

    # TCVN 7583-1 / TCVN 5705:1993 Dimension Style for true 1:1 print
    ds = doc.dimstyles.new("TCVN_1_1")
    ds.dxf.dimlfac = 1.0
    ds.dxf.dimtxt = 11.0
    ds.dxf.dimasz = 10.0
    ds.dxf.dimexe = 6.0
    ds.dxf.dimexo = 4.0
    ds.dxf.dimgap = 4.0
    ds.dxf.dimtad = 1
    ds.dxf.dimtih = 0
    ds.dxf.dimtoh = 0
    ds.dxf.dimtmove = 1
    ds.dxf.dimatfit = 3
    ds.dxf.dimdec = 0
    ds.dxf.dimazin = 8
    ds.dxf.dimtxsty = "CAD_BOLD"
    ds.dxf.dimclrd = 3
    ds.dxf.dimclre = 3
    ds.dxf.dimclrt = 7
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


def add_crosshair(c, cx, cy, r, ext=3.0, layer="CENTER"):
    add_line(c, cx - r - ext, cy, cx + r + ext, cy, layer)
    add_line(c, cx, cy - r - ext, cx, cy + r + ext, layer)


def add_leader_callout(msp, target_pt, knee_pt, shelf_end_x, lines):
    """TCVN leader callout with solid arrowhead -> angled leader -> horizontal text shelf."""
    tx, ty = target_pt
    kx, ky = knee_pt
    add_line(msp, tx, ty, kx, ky, "OBJ_THIN")
    add_line(msp, kx, ky, shelf_end_x, ky, "OBJ_THIN")

    dx, dy = tx - kx, ty - ky
    length = (dx * dx + dy * dy) ** 0.5 or 1.0
    ux, uy = dx / length, dy / length
    px, py = -uy, ux
    alen, awid = 8.5, 2.8
    b1 = (tx - ux * alen + px * awid, ty - uy * alen + py * awid)
    b2 = (tx - ux * alen - px * awid, ty - uy * alen - py * awid)
    msp.add_solid([target_pt, b1, b2], dxfattribs={"layer": "OBJ_THIN"})

    text_x = 0.5 * (kx + shelf_end_x)
    for idx, (txt, h, bld) in enumerate(reversed(lines)):
        add_text(msp, txt, text_x, ky + 3.5 + idx * (h + 4.0), h, "TEXT",
                 TextEntityAlignment.BOTTOM_CENTER, bold=bld)


def define_cad_blocks(doc):
    """Standard AutoCAD BLOCKs in exact 1:1 mm dimensions."""
    blk = doc.blocks.new("LIMIT_SW_ROLLER")
    add_rect(blk, -14, -8, 14, 8, "OBJ_THICK")
    blk.add_circle((-8, 0), 1.8, dxfattribs={"layer": "OBJ_THIN"})
    blk.add_circle((8, 0), 1.8, dxfattribs={"layer": "OBJ_THIN"})
    add_line(blk, 10, 6, 26, 13, "OBJ_THICK")
    blk.add_circle((27.5, 13.5), 3.8, dxfattribs={"layer": "OBJ_THICK"})

    blk = doc.blocks.new("IEC_MOTOR_DC")
    blk.add_circle((0, 0), 34.0, dxfattribs={"layer": "OBJ_THICK"})
    blk.add_circle((0, 0), 29.0, dxfattribs={"layer": "OBJ_THIN"})
    add_text(blk, "M", 0, 7.0, 18.0, "TEXT", TextEntityAlignment.MIDDLE_CENTER, bold=True)
    add_line(blk, -15, -11, 15, -11, "OBJ_THIN")
    add_line(blk, -15, -17, -6, -17, "OBJ_THIN")
    add_line(blk, -3, -17, 6, -17, "OBJ_THIN")
    add_line(blk, 9, -17, 15, -17, "OBJ_THIN")


def draw_working_board_1_1(msp):
    """Draw the pure 884 x 800 mm 1:1 working board (origin (0,0) to (884,800))."""
    # Outer Formex Cut / Frame Perimeter: exactly 884 x 800 mm
    add_rect(msp, FX0, FY0, FX1, FY1, "FRAME_OUTER")

    # 4 corner mounting hole centerlines (Ø6 mm inside the 15 mm corner band)
    for hx, hy in [(FX0 + 7.5, FY0 + 7.5), (FX1 - 7.5, FY0 + 7.5),
                   (FX0 + 7.5, FY1 - 7.5), (FX1 - 7.5, FY1 - 7.5)]:
        msp.add_circle((hx, hy), 3.0, dxfattribs={"layer": "OBJ_THIN"})
        add_crosshair(msp, hx, hy, 3.0, ext=2.5, layer="CENTER")

    # =========================================================================
    # PART 1: BẢNG TÊN ĐỀ TÀI (854 x 120 mm, x=15..869, y=665..785)
    # =========================================================================
    add_rect(msp, P1_X0, P1_Y0, P1_X1, P1_Y1, "FRAME_OUTER")
    add_rect(msp, P1_X0 + 5, P1_Y0 + 5, P1_X1 - 5, P1_Y1 - 5, "OBJ_THIN")
    for rx, ry in [(P1_X0 + 11, P1_Y0 + 11), (P1_X1 - 11, P1_Y0 + 11),
                   (P1_X0 + 11, P1_Y1 - 11), (P1_X1 - 11, P1_Y1 - 11)]:
        msp.add_circle((rx, ry), 2.2, dxfattribs={"layer": "OBJ_THIN"})

    p1_cx = 0.5 * (P1_X0 + P1_X1)  # 442.0
    add_text(msp, "ĐỒ ÁN TỐT NGHIỆP", p1_cx, P1_Y0 + 92.0, 22.0, "TEXT",
             TextEntityAlignment.MIDDLE_CENTER, bold=True)
    add_text(msp, "Đề Tài: Thiết Kế Và Chế Tạo Mô Hình Điều Khiển Nâng Hạ Kính Trên Cơ Sở Xe Ford Territory",
             p1_cx, P1_Y0 + 56.0, 12.8, "TEXT", TextEntityAlignment.MIDDLE_CENTER, bold=True)
    add_text(msp, "GVHD: Nguyễn Thành Tâm", P1_X0 + 217.0, P1_Y0 + 21.0, 13.5, "TEXT",
             TextEntityAlignment.MIDDLE_CENTER, bold=True)
    add_text(msp, "SVTH: Nguyễn Minh Toàn", P1_X1 - 217.0, P1_Y0 + 21.0, 13.5, "TEXT",
             TextEntityAlignment.MIDDLE_CENTER, bold=True)

    # =========================================================================
    # PART 2: VÙNG CƠ KHÍ HOẠT ĐỘNG CỦA KÍNH (570 x 635 mm, x=15..585, y=15..650)
    # Real 1:1 Single-Rail Cable Regulator:
    # - Bare rail exact length = 550 mm (y = 34 .. 584)
    # - Demo Mica / Compact Glass = 420 x 230 mm (shown at lower-mid y = 210..440)
    # - Effective stroke = 270 mm (clamp y = 112..382 -> glass top max y = 612 < 650!)
    # =========================================================================
    add_rect(msp, P2_X0, P2_Y0, P2_X1, P2_Y1, "FRAME_OUTER")
    p2_cx = 0.5 * (P2_X0 + P2_X1)  # 300.0
    add_text(msp, "VÙNG CƠ KHÍ HOẠT ĐỘNG CỦA KÍNH (570 × 635 mm)", p2_cx, P2_Y1 - 15.0, 10.0,
             "TEXT", TextEntityAlignment.MIDDLE_CENTER, bold=True)

    XR = 275.0  # Single central rail axis (x = 275 mm)
    RAIL_Y0, RAIL_Y1 = 34.0, 584.0  # Exact 550 mm bare rail length!
    GLASS_Y0, GLASS_Y1 = 210.0, 440.0  # 230 mm tall demo mica/glass in lower-mid working position

    # 1. Single Central Rail (L = 550 mm): solid where visible (34..210 & 440..584), HIDDEN behind glass (210..440)
    add_poly(msp, [(XR - 14, GLASS_Y0), (XR - 14, RAIL_Y0), (XR + 14, RAIL_Y0), (XR + 14, GLASS_Y0)], "OBJ_THICK")
    add_poly(msp, [(XR - 14, GLASS_Y1), (XR - 14, RAIL_Y1), (XR + 14, RAIL_Y1), (XR + 14, GLASS_Y1)], "OBJ_THICK")
    add_line(msp, XR - 14, GLASS_Y0, XR - 14, GLASS_Y1, "HIDDEN")
    add_line(msp, XR + 14, GLASS_Y0, XR + 14, GLASS_Y1, "HIDDEN")
    add_line(msp, XR, RAIL_Y0 - 10.0, XR, RAIL_Y1 + 10.0, "CENTER")

    # Top & Bottom rail mounting brackets (64 x 12 mm) with M6 mounting bolts
    add_rect(msp, XR - 32, RAIL_Y1 - 12, XR + 32, RAIL_Y1, "OBJ_THIN")
    add_rect(msp, XR - 32, RAIL_Y0, XR + 32, RAIL_Y0 + 12, "OBJ_THIN")
    for bx, by in [(XR - 23, RAIL_Y1 - 6), (XR + 23, RAIL_Y1 - 6),
                   (XR - 23, RAIL_Y0 + 6), (XR + 23, RAIL_Y0 + 6)]:
        msp.add_circle((bx, by), 2.5, dxfattribs={"layer": "OBJ_THIN"})

    # Upper & Lower Cable Guide Pulleys (Ø28 mm at y=564 and y=54 -> center distance = 510 mm)
    for py in (564.0, 54.0):
        msp.add_circle((XR, py), 14.0, dxfattribs={"layer": "OBJ_THICK"})
        msp.add_circle((XR, py), 4.5, dxfattribs={"layer": "OBJ_THIN"})
        add_crosshair(msp, XR, py, 14.0, ext=4.0, layer="CENTER")

    # Slider Carriage (Con trượt: 56 x 44 mm at y=184..228, hidden upper section behind glass)
    add_poly(msp, [(XR - 28, GLASS_Y0), (XR - 28, 184), (XR + 28, 184), (XR + 28, GLASS_Y0)], "OBJ_THICK")
    add_poly(msp, [(XR - 28, GLASS_Y0), (XR - 28, 228), (XR + 28, 228), (XR + 28, GLASS_Y0)], "HIDDEN")
    msp.add_circle((XR, 206), 5.0, dxfattribs={"layer": "HIDDEN"})

    # Glass Clamp Bracket (Ngàm kẹp kính) at bottom edge of glass (y=198..216)
    add_rect(msp, XR - 55, 198, XR + 55, 216, "OBJ_THICK")

    # Compact Demo Window Glass / Mica (420 x 230 mm, y = 210 .. 440)
    glass_poly = [(75, GLASS_Y0), (495, GLASS_Y0), (470, GLASS_Y1), (75, GLASS_Y1)]
    add_poly(msp, glass_poly, "OBJ_THICK", close=True)
    # Reflection lines & Glass title strictly in clean LEFT wing (x = 75..256) so zero lines cross text!
    add_line(msp, 106, 384, 142, 420, "HATCH")
    add_line(msp, 124, 382, 153, 411, "HATCH")
    add_text(msp, "KÍNH MÔ PHỎNG", 168, 344, 13.5, "TEXT", TextEntityAlignment.MIDDLE_CENTER, bold=True)
    add_text(msp, "Mica 420 × 230 mm", 168, 316, 10.0, "TEXT", TextEntityAlignment.MIDDLE_CENTER)
    add_text(msp, "(Xe Ford Territory)", 168, 294, 8.5, "TEXT", TextEntityAlignment.MIDDLE_CENTER)

    # PHANTOM Safe Top Limit Position of Glass (y = 382 .. 612, 270 mm stroke, safely below 650!)
    # Draw clean horizontal PHANTOM top limit bar & angled upper corners showing max glass rise (y = 612)
    add_poly(msp, [(75, 588), (75, 612), (448, 612), (451, 588)], "PHANTOM", close=False)
    add_text(msp, "ĐỈNH HÀNH TRÌNH AN TOÀN (y_max = 612 · Hành trình 270 mm)",
             270, 598, 7.6, "TEXT", TextEntityAlignment.MIDDLE_CENTER)

    # Continuous Single-Cable Bowden Loops (550 mm rail: upper pulley y=564, lower pulley y=54 -> drum)
    # Upper cable from slider (y=228) up behind glass to top pulley (564), then down-right to drum (406, 148)
    add_line(msp, XR - 8, 228, XR - 8, GLASS_Y1, "HIDDEN")
    add_poly(msp, [(XR - 8, GLASS_Y1), (XR - 8, 564), (XR, 574), (XR + 10, 564), (313, 440)], "OBJ_THICK")
    add_line(msp, 313, 440, 368, 210, "HIDDEN")
    add_poly(msp, [(368, 210), (386, 174), (406, 148)], "OBJ_THICK")
    # Bowden sheath outer sleeve on visible lower approach & upper exit
    add_poly(msp, [(302, 480), (318, 440)], "OBJ_THIN")
    add_poly(msp, [(360, 210), (380, 178), (398, 156)], "OBJ_THIN")

    # Lower cable from slider (y=184) down to bottom pulley (54), then up-right to drum (406, 114)
    lower_cable = [
        (XR - 8, 184), (XR - 8, 54), (XR, 44), (XR + 10, 54),
        (318, 86), (362, 104), (406, 114),
    ]
    add_poly(msp, lower_cable, "OBJ_THICK")
    add_poly(msp, [(304, 72), (348, 96), (394, 110)], "OBJ_THIN")
    add_poly(msp, [(314, 82), (358, 102), (402, 114)], "OBJ_THIN")

    # Off-center Cable Drum Housing + DC Motor 12V (-M1) cleanly below glass (y = 96..164)
    add_rect(msp, 406, 104, 434, 156, "OBJ_THICK")
    msp.add_blockref("IEC_MOTOR_DC", (470, 130), dxfattribs={"layer": "OBJ_THICK"})
    add_line(msp, 400, 130, 512, 130, "CENTER")
    add_line(msp, 470, 92, 470, 170, "CENTER")
    add_text(msp, "MOTOR -M1 (12V)", 470, 79, 9.5, "TEXT", TextEntityAlignment.MIDDLE_CENTER, bold=True)
    add_text(msp, "Cơ cấu cáp đơn", 470, 64, 8.0, "TEXT", TextEntityAlignment.MIDDLE_CENTER)

    # Upper Limit Switch (-S3 LIMIT_TOP · GPIO8) mounted cleanly at upper rail stop zone (y = 542)
    msp.add_blockref("LIMIT_SW_ROLLER", (232, 542), dxfattribs={"layer": "OBJ_THICK"})
    add_text(msp, "CÔNG TẮC GIỚI HẠN TRÊN (-S3)", 210, 547, 7.8, "TEXT",
             TextEntityAlignment.MIDDLE_RIGHT, bold=True)
    add_text(msp, "LIMIT_TOP · GPIO8", 210, 533, 7.0, "TEXT", TextEntityAlignment.MIDDLE_RIGHT)

    # Lower Limit Switch (-S4 LIMIT_BOTTOM · GPIO9) at bottom-left of rail (y = 96, clamp stops at y=112)
    msp.add_blockref("LIMIT_SW_ROLLER", (228, 96), dxfattribs={"layer": "OBJ_THICK"})
    add_text(msp, "CÔNG TẮC GIỚI HẠN DƯỚI (-S4)", 206, 101, 7.8, "TEXT",
             TextEntityAlignment.MIDDLE_RIGHT, bold=True)
    add_text(msp, "LIMIT_BOTTOM · GPIO9", 206, 87, 7.0, "TEXT", TextEntityAlignment.MIDDLE_RIGHT)

    # Clear TCVN Leader Callouts showing exact 550 mm rail & components (ZERO overlaps!)
    add_leader_callout(msp, (289, 564), (350, 550), 545, [("Puli trên & ray L = 550 mm", 7.8, True)])
    add_leader_callout(msp, (330, 204), (360, 191), 458, [("Ngàm kẹp kính", 7.8, True)])
    add_leader_callout(msp, (386, 173), (424, 172), 564, [("Cáp đơn & vỏ Bowden", 7.8, True)])
    add_leader_callout(msp, (247, 192), (206, 178), 64, [("Con trượt nâng kính", 7.8, True)])
    add_leader_callout(msp, (261, 144), (206, 144), 60, [("Thanh ray đơn (550 mm)", 7.6, True)])
    add_leader_callout(msp, (289, 54), (318, 32), 426, [("Puli dẫn hướng dưới", 7.6, True)])

    # =========================================================================
    # PART 3: VÙNG HỆ THỐNG ĐIỆN (269 x 635 mm, x=600..869, y=15..650)
    # TCVN 7284-2 Compliant Text Heights: >= 7.0 mm everywhere (no white greeking boxes!)
    # =========================================================================
    add_rect(msp, P3_X0, P3_Y0, P3_X1, P3_Y1, "FRAME_OUTER")
    p3_cx = 0.5 * (P3_X0 + P3_X1)  # 734.5
    add_text(msp, "VÙNG HỆ THỐNG ĐIỆN (269 × 635 mm)", p3_cx, P3_Y1 - 15.0, 9.0,
             "TEXT", TextEntityAlignment.MIDDLE_CENTER, bold=True)

    EX0, EX1 = P3_X0 + 12.0, P3_X1 - 12.0  # 612.0 .. 857.0 (245 mm usable width)
    C_L, C_R = 674.0, 798.0

    # -------------------------------------------------------------------------
    # Cụm 1: CỤM XỬ LÝ VÀ VI ĐIỀU KHIỂN (y = 429 .. 617, H = 188 mm)
    # -------------------------------------------------------------------------
    add_rect(msp, EX0, 429, EX1, 617, "ENCLOSURE")
    add_text(msp, "CỤM XỬ LÝ VÀ VI ĐIỀU KHIỂN", p3_cx, 603, 9.0, "TEXT",
             TextEntityAlignment.MIDDLE_CENTER, bold=True)

    # 1a. ESP32 - S3 (-A1): real PCB 69 x 28 mm
    add_rect(msp, C_L - 34.5, 554, C_L + 34.5, 582, "OBJ_THICK")
    add_rect(msp, C_L - 34.5, 559, C_L - 20.5, 577, "OBJ_THIN")
    add_rect(msp, C_L + 28.5, 563, C_L + 35.5, 573, "OBJ_THIN")
    for px in range(int(C_L - 18), int(C_L + 27), 4):
        msp.add_circle((px, 557), 0.9, dxfattribs={"layer": "OBJ_THIN"})
        msp.add_circle((px, 579), 0.9, dxfattribs={"layer": "OBJ_THIN"})
    add_text(msp, "ESP32 - S3", C_L, 538, 8.2, "TEXT", TextEntityAlignment.MIDDLE_CENTER, bold=True)
    add_text(msp, "(-A1 · Vi điều khiển)", C_L, 524, 7.0, "TEXT", TextEntityAlignment.MIDDLE_CENTER)

    # 1b. BTS 7960 (-A2): real PCB 50 x 50 mm
    add_rect(msp, C_R - 25.0, 536, C_R + 25.0, 586, "OBJ_THICK")
    add_rect(msp, C_R - 20.0, 548, C_R + 20.0, 580, "OBJ_THIN")
    for hx in range(int(C_R - 16), int(C_R + 19), 5):
        add_line(msp, hx, 548, hx, 580, "OBJ_THIN")
    add_rect(msp, C_R - 16.0, 537, C_R + 16.0, 545, "OBJ_THIN")
    add_text(msp, "BTS 7960", C_R, 523, 8.2, "TEXT", TextEntityAlignment.MIDDLE_CENTER, bold=True)
    add_text(msp, "(-A2 · Cầu H 43A)", C_R, 510, 7.0, "TEXT", TextEntityAlignment.MIDDLE_CENTER)

    # 1c. LM2596 (-T1): real PCB 43 x 21 mm
    add_rect(msp, C_L - 21.5, 469, C_L + 21.5, 490, "OBJ_THICK")
    add_rect(msp, C_L - 6.0, 473, C_L + 6.0, 485, "OBJ_THIN")
    msp.add_circle((C_L - 14.0, 479.5), 4.2, dxfattribs={"layer": "OBJ_THIN"})
    msp.add_circle((C_L + 14.0, 479.5), 4.2, dxfattribs={"layer": "OBJ_THIN"})
    add_text(msp, "LM2596", C_L, 453, 8.2, "TEXT", TextEntityAlignment.MIDDLE_CENTER, bold=True)
    add_text(msp, "(-T1 · Buck 12V→5V)", C_L, 440, 7.0, "TEXT", TextEntityAlignment.MIDDLE_CENTER)

    # 1d. ACS712 20A (-B1): real PCB 31 x 14 mm
    add_rect(msp, C_R - 15.5, 472, C_R + 15.5, 486, "OBJ_THICK")
    add_rect(msp, C_R - 14.5, 474, C_R - 5.5, 484, "OBJ_THIN")
    add_rect(msp, C_R - 1.5, 476, C_R + 5.5, 482, "OBJ_THIN")
    add_text(msp, "ACS712 20A", C_R, 453, 8.2, "TEXT", TextEntityAlignment.MIDDLE_CENTER, bold=True)
    add_text(msp, "(-B1 · Cảm biến dòng)", C_R, 440, 7.0, "TEXT", TextEntityAlignment.MIDDLE_CENTER)

    # -------------------------------------------------------------------------
    # Cụm 2: CỤM NHẬN DẠNG & PHẢN HỒI GIỌNG NÓI (y = 279 .. 415, H = 136 mm)
    # -------------------------------------------------------------------------
    add_rect(msp, EX0, 279, EX1, 415, "ENCLOSURE")
    add_text(msp, "CỤM NHẬN DẠNG & PHẢN HỒI GIỌNG NÓI", p3_cx, 401, 8.2, "TEXT",
             TextEntityAlignment.MIDDLE_CENTER, bold=True)

    msp.add_circle((649, 351), 7.0, dxfattribs={"layer": "OBJ_THICK"})
    msp.add_circle((649, 351), 2.0, dxfattribs={"layer": "OBJ_THIN"})
    add_crosshair(msp, 649, 351, 7.0, ext=3.0, layer="CENTER")
    add_text(msp, "INMP441", 649, 310, 7.8, "TEXT", TextEntityAlignment.MIDDLE_CENTER, bold=True)
    add_text(msp, "(-B2 · Mic)", 649, 295, 7.0, "TEXT", TextEntityAlignment.MIDDLE_CENTER)

    add_rect(msp, 716.5, 342, 735.5, 360, "OBJ_THICK")
    add_rect(msp, 722.5, 348, 729.5, 354, "OBJ_THIN")
    add_text(msp, "MAX98357A", 726, 310, 7.6, "TEXT", TextEntityAlignment.MIDDLE_CENTER, bold=True)
    add_text(msp, "(-A3 · Amp I2S)", 726, 295, 7.0, "TEXT", TextEntityAlignment.MIDDLE_CENTER)

    msp.add_circle((812, 351), 26.0, dxfattribs={"layer": "OBJ_THICK"})
    msp.add_circle((812, 351), 19.0, dxfattribs={"layer": "OBJ_THIN"})
    msp.add_circle((812, 351), 8.0, dxfattribs={"layer": "OBJ_THIN"})
    add_crosshair(msp, 812, 351, 26.0, ext=4.0, layer="CENTER")
    add_text(msp, "LOA (-H1)", 812, 310, 7.8, "TEXT", TextEntityAlignment.MIDDLE_CENTER, bold=True)
    add_text(msp, "(4Ω · 3W)", 812, 295, 7.0, "TEXT", TextEntityAlignment.MIDDLE_CENTER)

    # -------------------------------------------------------------------------
    # Cụm 3: CỤM THAO TÁC VẬN HÀNH (y = 141 .. 265, H = 124 mm)
    # -------------------------------------------------------------------------
    add_rect(msp, EX0, 141, EX1, 265, "ENCLOSURE")
    add_text(msp, "CỤM THAO TÁC VẬN HÀNH", p3_cx, 251, 9.0, "TEXT",
             TextEntityAlignment.MIDDLE_CENTER, bold=True)

    add_rect(msp, 634, 190, 702, 226, "OBJ_THICK")
    add_rect(msp, 648, 196, 688, 220, "OBJ_THIN")
    add_line(msp, 668, 196, 668, 220, "CENTER")
    add_text(msp, "CÔNG TẮC NÂNG", 668, 170, 7.2, "TEXT", TextEntityAlignment.MIDDLE_CENTER, bold=True)
    add_text(msp, "HẠ KÍNH (-S2)", 668, 156, 7.2, "TEXT", TextEntityAlignment.MIDDLE_CENTER, bold=True)

    msp.add_circle((796, 208), 11.0, dxfattribs={"layer": "OBJ_THICK"})
    msp.add_circle((796, 208), 7.5, dxfattribs={"layer": "OBJ_THIN"})
    add_crosshair(msp, 796, 208, 11.0, ext=4.0, layer="CENTER")
    add_text(msp, "CÔNG TẮC ĐÁNH THỨC", 796, 170, 7.0, "TEXT", TextEntityAlignment.MIDDLE_CENTER, bold=True)
    add_text(msp, "GIỌNG NÓI (-S5)", 796, 156, 7.0, "TEXT", TextEntityAlignment.MIDDLE_CENTER, bold=True)

    # -------------------------------------------------------------------------
    # Cụm 4: CỤM CẤP NGUỒN VÀ BẢO VỆ (y = 29 .. 127, H = 98 mm)
    # -------------------------------------------------------------------------
    add_rect(msp, EX0, 29, EX1, 127, "ENCLOSURE")
    add_text(msp, "CỤM CẤP NGUỒN & BẢO VỆ", p3_cx, 114, 9.0, "TEXT",
             TextEntityAlignment.MIDDLE_CENTER, bold=True)

    add_rect(msp, 637, 68, 661, 86, "OBJ_THICK")
    msp.add_circle((644, 77), 3.0, dxfattribs={"layer": "OBJ_THIN"})
    msp.add_circle((654, 77), 3.0, dxfattribs={"layer": "OBJ_THIN"})
    add_text(msp, "NGUỒN 12V", 649, 52, 7.2, "TEXT", TextEntityAlignment.MIDDLE_CENTER, bold=True)
    add_text(msp, "(-X1)", 649, 38, 7.0, "TEXT", TextEntityAlignment.MIDDLE_CENTER)

    add_rect(msp, 709, 69, 747, 85, "OBJ_THICK")
    add_line(msp, 703, 77, 753, 77, "OBJ_THIN")
    add_text(msp, "CẦU CHÌ", 728, 52, 7.2, "TEXT", TextEntityAlignment.MIDDLE_CENTER, bold=True)
    add_text(msp, "(-F1)", 728, 38, 7.0, "TEXT", TextEntityAlignment.MIDDLE_CENTER)

    msp.add_circle((814, 77), 13.0, dxfattribs={"layer": "OBJ_THICK"})
    msp.add_circle((814, 77), 8.5, dxfattribs={"layer": "OBJ_THIN"})
    add_rect(msp, 812.5, 71, 815.5, 83, "OBJ_THIN")
    add_crosshair(msp, 814, 77, 13.0, ext=3.5, layer="CENTER")
    add_text(msp, "KHÓA ĐIỆN", 814, 52, 7.2, "TEXT", TextEntityAlignment.MIDDLE_CENTER, bold=True)
    add_text(msp, "(-S1)", 814, 38, 7.0, "TEXT", TextEntityAlignment.MIDDLE_CENTER)


def add_linear_dim_tcvn(msp, p1, p2, base, angle=0.0, text_override=None, text_shift=None):
    dim = msp.add_linear_dim(
        base=base,
        p1=p1,
        p2=p2,
        angle=angle,
        dimstyle="TCVN_1_1",
        text=text_override if text_override is not None else "<>",
        dxfattribs={"layer": "DIM"},
    )
    if text_shift is not None:
        dim.shift_text(text_shift[0], text_shift[1])
    dim.render()
    return dim


def draw_exterior_dimensions_1_1(msp):
    """
    Exact 1:1 associative AutoCAD DIMENSION chains per TCVN 7583-1 / TCVN 5705,
    placed strictly OUTSIDE the 884 x 800 mm Formex board on layer DIM,
    plus an internal DIM for the exact 550 mm regulator rail length!
    """
    # Bottom Horizontal Chain 1 (y = -40): 15 | 570 | 15 | 269 | 15
    add_linear_dim_tcvn(msp, (FX0, FY0), (P2_X0, FY0), (7.5, -40.0), 0, text_shift=(-26.0, 0.0))
    add_linear_dim_tcvn(msp, (P2_X0, P2_Y0), (P2_X1, P2_Y0), (300.0, -40.0), 0)
    add_linear_dim_tcvn(msp, (P2_X1, P2_Y0), (P3_X0, P3_Y0), (592.5, -40.0), 0, text_shift=(0.0, -32.0))
    add_linear_dim_tcvn(msp, (P3_X0, P3_Y0), (P3_X1, P3_Y0), (734.5, -40.0), 0)
    add_linear_dim_tcvn(msp, (P3_X1, FY0), (FX1, FY0), (876.5, -40.0), 0, text_shift=(26.0, 0.0))

    # Bottom Horizontal Chain 2 (y = -104): Overall Width = 884 mm
    add_linear_dim_tcvn(msp, (FX0, FY0), (FX1, FY0), (442.0, -104.0), 0)

    # Top Horizontal Dimension (y = 844): Inner Part 1 Width = 854 mm
    add_linear_dim_tcvn(msp, (P1_X0, P1_Y1), (P1_X1, P1_Y1), (442.0, 844.0), 0)

    # Left Vertical Chain 1 (x = -42): 15 | 635 | 15 | 120 | 15
    add_linear_dim_tcvn(msp, (FX0, FY0), (FX0, P2_Y0), (-42.0, 7.5), 90, text_shift=(-26.0, 0.0))
    add_linear_dim_tcvn(msp, (P2_X0, P2_Y0), (P2_X0, P2_Y1), (-42.0, 332.5), 90)
    add_linear_dim_tcvn(msp, (P2_X0, P2_Y1), (P1_X0, P1_Y0), (-42.0, 657.5), 90, text_shift=(0.0, 30.0))
    add_linear_dim_tcvn(msp, (P1_X0, P1_Y0), (P1_X0, P1_Y1), (-42.0, 725.0), 90)
    add_linear_dim_tcvn(msp, (FX0, P1_Y1), (FX0, FY1), (-42.0, 792.5), 90, text_shift=(26.0, 0.0))

    # Left Vertical Chain 2 (x = -106): Overall Height = 800 mm
    add_linear_dim_tcvn(msp, (FX0, FY0), (FX0, FY1), (-106.0, 400.0), 90)

    # Right Vertical Dimension (x = 928): Part 3 Height = 635 mm
    add_linear_dim_tcvn(msp, (P3_X1, P3_Y0), (P3_X1, P3_Y1), (928.0, 332.5), 90)

    # Internal Vertical Rail Dimension on layer DIM (x = 42): exact 550 mm bare rail length!
    add_linear_dim_tcvn(msp, (243.0, 34.0), (243.0, 584.0), (42.0, 309.0), 90)


def main():
    doc = setup_document()
    define_cad_blocks(doc)
    msp = doc.modelspace()

    draw_working_board_1_1(msp)
    draw_exterior_dimensions_1_1(msp)

    doc.set_modelspace_vport(height=1060, center=(417, 370))
    out_dir = Path(__file__).resolve().parent
    out_dxf = out_dir / "ford-territory-working-frame-1-1.dxf"
    doc.saveas(str(out_dxf))
    print(f"Generated Pure 1:1 884x800 (120mm Title / 550mm Rail) DXF: {out_dxf}")


if __name__ == "__main__":
    main()
