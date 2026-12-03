"""
M45 — J4.3: Xuất bộ biểu đồ EDA báo cáo chuẩn 300 DPI (PNG)
Đọc trực tiếp outputs/reports/density_by_dist.csv & density_by_class.csv
Xuất ra outputs/figures/ với bảng màu đồng bộ Xanh / Vàng / Đỏ và font lớn dễ đọc trên slide.
"""

import csv
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import yaml

ROOT = Path(__file__).resolve().parent.parent
CONFIG_PATH = ROOT / "configs" / "thresholds.yaml"
REPORTS_DIR = ROOT / "outputs" / "reports"
FIGURES_DIR = ROOT / "outputs" / "figures"
FIGURES_DIR.mkdir(parents=True, exist_ok=True)


def load_pilot_density_thresholds(config_path: Path = CONFIG_PATH) -> tuple[float, float]:
    """Đọc ngưỡng Pilot mật độ từ configs/thresholds.yaml (không hard-code)."""
    with config_path.open("r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    pilot = cfg["pilot"]
    return float(pilot["red_max_density"]), float(pilot["yellow_max_density"])


# Ngưỡng Pilot chuẩn đọc trực tiếp từ configs/thresholds.yaml
RED_MAX_DENSITY, YELLOW_MAX_DENSITY = load_pilot_density_thresholds()

# Bảng màu đồng bộ toàn dự án M45 (Xanh / Vàng / Đỏ)
COLOR_RED = "#DC2626"
COLOR_RED_DARK = "#991B1B"
COLOR_RED_BG = "#FEE2E2"
COLOR_YELLOW = "#D97706"
COLOR_YELLOW_BG = "#FEF3C7"
COLOR_GREEN = "#16A34A"
COLOR_GREEN_BG = "#DCFCE7"
COLOR_TEXT = "#0F172A"
COLOR_MUTED = "#475569"
COLOR_GRID = "#E2E8F0"
COLOR_PANEL = "#F8FAFC"
COLOR_BORDER = "#CBD5E1"

CLASS_SHORT_NAMES = {
    "vehicle.car": "Car",
    "human.pedestrian.adult": "Pedestrian",
    "movable_object.barrier": "Barrier",
    "movable_object.trafficcone": "Traffic Cone",
    "vehicle.truck": "Truck",
    "vehicle.motorcycle": "Motorcycle",
    "vehicle.bus.rigid": "Bus (Rigid)",
    "vehicle.bicycle": "Bicycle",
    "vehicle.construction": "Construction",
    "human.pedestrian.construction_worker": "Worker",
}


def load_font(size: int, bold: bool = False):
    """Tải font TrueType hỗ trợ đầy đủ tiếng Việt trên Windows/Linux/Mac."""
    candidates = (
        [
            "C:/Windows/Fonts/segoeuib.ttf",
            "C:/Windows/Fonts/arialbd.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        ]
        if bold
        else [
            "C:/Windows/Fonts/segoeui.ttf",
            "C:/Windows/Fonts/arial.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        ]
    )
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()


def draw_dashed_line(draw: ImageDraw.ImageDraw, p1, p2, fill, width=4, dash=18, gap=12):
    """Vẽ đường nét đứt sắc nét cho các đường ngưỡng Pilot."""
    x1, y1 = p1
    x2, y2 = p2
    total = math.hypot(x2 - x1, y2 - y1)
    if total == 0:
        return
    dx, dy = (x2 - x1) / total, (y2 - y1) / total
    pos = 0.0
    while pos < total:
        end = min(total, pos + dash)
        draw.line(
            [(x1 + dx * pos, y1 + dy * pos), (x1 + dx * end, y1 + dy * end)],
            fill=fill,
            width=width,
        )
        pos += dash + gap


def tier_color_by_density(val: float) -> str:
    if val <= RED_MAX_DENSITY:
        return COLOR_RED
    if val <= YELLOW_MAX_DENSITY:
        return COLOR_YELLOW
    return COLOR_GREEN


def tier_bg_by_density(val: float) -> str:
    if val <= RED_MAX_DENSITY:
        return COLOR_RED_BG
    if val <= YELLOW_MAX_DENSITY:
        return COLOR_YELLOW_BG
    return COLOR_GREEN_BG


def read_csv_rows(path: Path):
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def plot_fig01_density_by_distance():
    """Biểu đồ 1/6: Mật độ LiDAR & tỷ lệ vật thể ≤ 2 điểm theo khoảng cách (300 DPI)."""
    rows = read_csv_rows(REPORTS_DIR / "density_by_dist.csv")

    W, H = 3600, 1850
    img = Image.new("RGB", (W, H), "#FFFFFF")
    draw = ImageDraw.Draw(img)

    f_title = load_font(62, bold=True)
    f_sub = load_font(36, bold=False)
    f_panel = load_font(44, bold=True)
    f_axis = load_font(34, bold=True)
    f_tick = load_font(32, bold=False)
    f_val = load_font(36, bold=True)
    f_small = load_font(28, bold=False)
    f_legend = load_font(30, bold=True)

    # Tiêu đề chính nêu rõ kết luận (DoD J4.3)
    draw.text(
        (110, 65),
        "Trên 30m, mật độ LiDAR sụt giảm mạnh — 59%–84% vật thể chỉ còn ≤ 2 điểm",
        fill=COLOR_TEXT,
        font=f_title,
    )
    draw.text(
        (110, 155),
        (
            f"Phân tích 18,538 vật thể 3D trên nuScenes v1.0-mini (404 samples)  |  "
            f"Ngưỡng Pilot: Đỏ ≤ {RED_MAX_DENSITY:g}  ·  Vàng {RED_MAX_DENSITY:g}–{YELLOW_MAX_DENSITY:g}  ·  Xanh > {YELLOW_MAX_DENSITY:g} pts/m²"
        ),
        fill=COLOR_MUTED,
        font=f_sub,
    )

    # ================= PANEL TRÁI: MẬT ĐỘ TRUNG VỊ (LOG1P) =================
    p1_x0, p1_y0, p1_x1, p1_y1 = 230, 360, 1730, 1520
    draw.text((p1_x0, 265), "A. Mật độ trung vị (Median pts/m²) theo khoảng cách", fill=COLOR_TEXT, font=f_panel)
    draw.rectangle([p1_x0, p1_y0, p1_x1, p1_y1], fill=COLOR_PANEL, outline=COLOR_BORDER, width=3)

    # Thang log10(1 + x), max = 60 pts/m^2
    max_log = math.log10(1.0 + 60.0)

    def y_for_density(val: float) -> int:
        frac = math.log10(1.0 + max(0.0, val)) / max_log
        return int(p1_y1 - frac * (p1_y1 - p1_y0))

    # Vẽ vùng nền mờ cho 3 tầng Đỏ / Vàng / Xanh
    y_red = y_for_density(RED_MAX_DENSITY)
    y_yel = y_for_density(YELLOW_MAX_DENSITY)
    draw.rectangle([p1_x0 + 2, y_red, p1_x1 - 2, p1_y1 - 2], fill="#FEF2F2")
    draw.rectangle([p1_x0 + 2, y_yel, p1_x1 - 2, y_red], fill="#FFFBEB")

    # Grid ngang & nhãn trục Y
    for tick in [0, 0.5, 2, 5, 15, 40]:
        yt = y_for_density(tick)
        draw.line([(p1_x0, yt), (p1_x1, yt)], fill=COLOR_GRID, width=2)
        lbl = f"{tick:g}"
        bbox = draw.textbbox((0, 0), lbl, font=f_tick)
        draw.text((p1_x0 - 25 - (bbox[2] - bbox[0]), yt - 20), lbl, fill=COLOR_MUTED, font=f_tick)

    # 2 đường ngưỡng Pilot nét đứt
    draw_dashed_line(draw, (p1_x0, y_red), (p1_x1, y_red), fill=COLOR_RED, width=5)
    draw_dashed_line(draw, (p1_x0, y_yel), (p1_x1, y_yel), fill=COLOR_YELLOW, width=5)
    draw.text((p1_x1 - 360, y_red - 44), f"Ngưỡng Đỏ ({RED_MAX_DENSITY:g})", fill=COLOR_RED, font=f_legend)
    draw.text((p1_x1 - 385, y_yel - 44), f"Ngưỡng Vàng ({YELLOW_MAX_DENSITY:g})", fill=COLOR_YELLOW, font=f_legend)

    # Vẽ 4 cột khoảng cách
    slot_w = (p1_x1 - p1_x0) / len(rows)
    bar_w = int(slot_w * 0.48)
    for i, r in enumerate(rows):
        cx = int(p1_x0 + slot_w * (i + 0.5))
        med = float(r["density_median"])
        p75 = float(r["density_p75"])
        cnt = int(float(r["count"]))
        pct = float(r["pct_objects"])

        color = tier_color_by_density(med)
        y_top = y_for_density(med)
        # Cột tối thiểu cao 14px khi median = 0 để dễ thấy màu Đỏ
        y_bar_top = min(p1_y1 - 14, y_top)
        draw.rectangle([cx - bar_w // 2, y_bar_top, cx + bar_w // 2, p1_y1], fill=color, outline=COLOR_TEXT, width=2)

        # Ghi giá trị trên đầu cột
        val_txt = f"{med:.2f}"
        vb = draw.textbbox((0, 0), val_txt, font=f_val)
        draw.text((cx - (vb[2] - vb[0]) // 2, y_bar_top - 58), val_txt, fill=color, font=f_val)

        # Ghi thêm P75 nhỏ phía trên
        p75_txt = f"(P75: {p75:.1f})"
        pb = draw.textbbox((0, 0), p75_txt, font=f_small)
        draw.text((cx - (pb[2] - pb[0]) // 2, y_bar_top - 98), p75_txt, fill=COLOR_MUTED, font=f_small)

        # Nhãn trục X (bin + số lượng)
        bin_txt = r["dist_bin"]
        bb = draw.textbbox((0, 0), bin_txt, font=f_axis)
        draw.text((cx - (bb[2] - bb[0]) // 2, p1_y1 + 24), bin_txt, fill=COLOR_TEXT, font=f_axis)

        sub_txt = f"n={cnt:,} ({pct:.1f}%)"
        sb = draw.textbbox((0, 0), sub_txt, font=f_small)
        draw.text((cx - (sb[2] - sb[0]) // 2, p1_y1 + 74), sub_txt, fill=COLOR_MUTED, font=f_small)

    # Nhãn trục Y trái
    draw.text((85, 315), "pts/m²\n(log)", fill=COLOR_MUTED, font=f_small)

    # ================= PANEL PHẢI: TỶ LỆ THIẾU ĐIỂM (%) =================
    p2_x0, p2_y0, p2_x1, p2_y1 = 2000, 360, 3490, 1520
    draw.text((p2_x0, 265), "B. Tỷ lệ vật thể thiếu điểm LiDAR (%)", fill=COLOR_TEXT, font=f_panel)
    draw.rectangle([p2_x0, p2_y0, p2_x1, p2_y1], fill=COLOR_PANEL, outline=COLOR_BORDER, width=3)

    def y_for_pct(pct_val: float) -> int:
        return int(p2_y1 - (pct_val / 100.0) * (p2_y1 - p2_y0))

    for tick in [0, 20, 40, 60, 80, 100]:
        yt = y_for_pct(tick)
        draw.line([(p2_x0, yt), (p2_x1, yt)], fill=COLOR_GRID, width=2)
        lbl = f"{tick}%"
        bbox = draw.textbbox((0, 0), lbl, font=f_tick)
        draw.text((p2_x0 - 25 - (bbox[2] - bbox[0]), yt - 20), lbl, fill=COLOR_MUTED, font=f_tick)

    # Legend gọn bên trong góc trên trái Panel B
    draw.rectangle([p2_x0 + 35, p2_y0 + 30, p2_x0 + 860, p2_y0 + 150], fill="#FFFFFF", outline=COLOR_BORDER, width=2)
    draw.rectangle([p2_x0 + 60, p2_y0 + 52, p2_x0 + 100, p2_y0 + 84], fill=COLOR_RED)
    draw.text((p2_x0 + 118, p2_y0 + 48), "≤ 2 điểm (Bỏ qua PCA → Gắn thẳng Tier Đỏ)", fill=COLOR_TEXT, font=f_legend)
    draw.rectangle([p2_x0 + 60, p2_y0 + 102, p2_x0 + 100, p2_y0 + 134], fill=COLOR_RED_DARK)
    draw.text((p2_x0 + 118, p2_y0 + 98), "0 điểm (Mù LiDAR hoàn toàn)", fill=COLOR_TEXT, font=f_legend)

    slot_w2 = (p2_x1 - p2_x0) / len(rows)
    sub_bw = int(slot_w2 * 0.30)
    gap_b = 14
    for i, r in enumerate(rows):
        cx = int(p2_x0 + slot_w2 * (i + 0.5))
        le2_pct = float(r["le2_pts_ratio"]) * 100.0
        zero_pct = float(r["zero_pts_ratio"]) * 100.0

        # Cột trái: ≤ 2 điểm
        x_l0, x_l1 = cx - gap_b // 2 - sub_bw, cx - gap_b // 2
        y_l = y_for_pct(le2_pct)
        draw.rectangle([x_l0, y_l, x_l1, p2_y1], fill=COLOR_RED, outline=COLOR_TEXT, width=2)
        t1 = f"{le2_pct:.1f}%"
        tb1 = draw.textbbox((0, 0), t1, font=f_val)
        draw.text(((x_l0 + x_l1) // 2 - (tb1[2] - tb1[0]) // 2, y_l - 52), t1, fill=COLOR_RED, font=f_val)

        # Cột phải: 0 điểm
        x_r0, x_r1 = cx + gap_b // 2, cx + gap_b // 2 + sub_bw
        y_r = y_for_pct(zero_pct)
        draw.rectangle([x_r0, y_r, x_r1, p2_y1], fill=COLOR_RED_DARK, outline=COLOR_TEXT, width=2)
        t2 = f"{zero_pct:.1f}%"
        tb2 = draw.textbbox((0, 0), t2, font=f_val)
        draw.text(((x_r0 + x_r1) // 2 - (tb2[2] - tb2[0]) // 2, y_r - 52), t2, fill=COLOR_RED_DARK, font=f_val)

        # Nhãn trục X
        bin_txt = r["dist_bin"]
        bb = draw.textbbox((0, 0), bin_txt, font=f_axis)
        draw.text((cx - (bb[2] - bb[0]) // 2, p2_y1 + 24), bin_txt, fill=COLOR_TEXT, font=f_axis)

    # Footer
    draw.line([(110, 1735), (3490, 1735)], fill=COLOR_GRID, width=3)
    draw.text(
        (110, 1758),
        "Nguồn: outputs/reports/density_by_dist.csv (J1.1 EDA)  |  Dự án M45 — Nhóm A-058  |  Xuất chuẩn 300 DPI",
        fill=COLOR_MUTED,
        font=f_small,
    )

    out_path = FIGURES_DIR / "fig01_density_by_distance.png"
    img.save(out_path, dpi=(300, 300))
    return out_path


def plot_fig02_density_by_class():
    """Biểu đồ 2/6: Boxplot mật độ (P25-Median-P75) & tỷ lệ ≤ 2 điểm theo Top 10 Class (300 DPI)."""
    rows = read_csv_rows(REPORTS_DIR / "density_by_class.csv")
    # Lấy Top 10 class phổ biến nhất (>98% dữ liệu) rồi sắp theo mật độ trung vị tăng dần (rủi ro cao ở trên)
    top10 = sorted(rows, key=lambda r: float(r["count"]), reverse=True)[:10]
    top10.sort(key=lambda r: float(r["density_median"]))

    W, H = 3600, 2150
    img = Image.new("RGB", (W, H), "#FFFFFF")
    draw = ImageDraw.Draw(img)

    f_title = load_font(60, bold=True)
    f_sub = load_font(35, bold=False)
    f_panel = load_font(42, bold=True)
    f_label = load_font(34, bold=True)
    f_tick = load_font(30, bold=False)
    f_val = load_font(32, bold=True)
    f_small = load_font(28, bold=False)
    f_legend = load_font(29, bold=True)

    # Tiêu đề chính nêu rõ kết luận
    draw.text(
        (110, 60),
        "Car chiếm 41.1% dữ liệu nhưng mật độ trung vị chỉ 0.49 pts/m² (ngưỡng Đỏ)",
        fill=COLOR_TEXT,
        font=f_title,
    )
    draw.text(
        (110, 148),
        "Top 10 loại vật thể phổ biến nhất (chiếm 98.1% tổng 18,538 vật thể, nuScenes v1.0-mini) — sắp xếp theo mật độ trung vị tăng dần",
        fill=COLOR_MUTED,
        font=f_sub,
    )

    # Bố cục 2 panel ngang dùng chung trục Y
    y_top, y_bot = 365, 1890
    p1_x0, p1_x1 = 620, 2240
    p2_x0, p2_x1 = 2380, 3490

    draw.text((p1_x0, 255), "A. Phân bố mật độ điểm IQR (P25 – Median – P75, pts/m²)", fill=COLOR_TEXT, font=f_panel)
    draw.text((p2_x0, 255), "B. Tỷ lệ ≤ 2 điểm (Gắn thẳng Tier Đỏ)", fill=COLOR_TEXT, font=f_panel)

    draw.rectangle([p1_x0, y_top, p1_x1, y_bot], fill=COLOR_PANEL, outline=COLOR_BORDER, width=3)
    draw.rectangle([p2_x0, y_top, p2_x1, y_bot], fill=COLOR_PANEL, outline=COLOR_BORDER, width=3)

    # Thang log10(1 + x) cho Panel A (max = 85 pts/m^2 để nhãn IQR nằm gọn 100% trong khung)
    max_log = math.log10(1.0 + 85.0)

    def x_for_density(val: float) -> int:
        frac = math.log10(1.0 + max(0.0, val)) / max_log
        return int(p1_x0 + frac * (p1_x1 - p1_x0))

    # Vùng màu nền ngưỡng Đỏ / Vàng trong Panel A
    x_red = x_for_density(RED_MAX_DENSITY)
    x_yel = x_for_density(YELLOW_MAX_DENSITY)
    draw.rectangle([p1_x0 + 2, y_top + 2, x_red, y_bot - 2], fill="#FEF2F2")
    draw.rectangle([x_red, y_top + 2, x_yel, y_bot - 2], fill="#FFFBEB")

    # Grid dọc Panel A
    for tick in [0, 0.5, 2, 5, 10, 20, 50]:
        xt = x_for_density(tick)
        draw.line([(xt, y_top), (xt, y_bot)], fill=COLOR_GRID, width=2)
        lbl = f"{tick:g}"
        tb = draw.textbbox((0, 0), lbl, font=f_tick)
        draw.text((xt - (tb[2] - tb[0]) // 2, y_bot + 18), lbl, fill=COLOR_MUTED, font=f_tick)

    draw_dashed_line(draw, (x_red, y_top), (x_red, y_bot), fill=COLOR_RED, width=5)
    draw_dashed_line(draw, (x_yel, y_top), (x_yel, y_bot), fill=COLOR_YELLOW, width=5)
    draw.text((x_red - 55, y_top - 42), "Đỏ (0.5)", fill=COLOR_RED, font=f_legend)
    draw.text((x_yel - 45, y_top - 42), "Vàng (2.0)", fill=COLOR_YELLOW, font=f_legend)

    # Grid dọc Panel B (0% -> 85%)
    def x_for_pct(pct_val: float) -> int:
        return int(p2_x0 + (pct_val / 85.0) * (p2_x1 - p2_x0))

    for tick in [0, 20, 40, 60, 80]:
        xt = x_for_pct(tick)
        draw.line([(xt, y_top), (xt, y_bot)], fill=COLOR_GRID, width=2)
        lbl = f"{tick}%"
        tb = draw.textbbox((0, 0), lbl, font=f_tick)
        draw.text((xt - (tb[2] - tb[0]) // 2, y_bot + 18), lbl, fill=COLOR_MUTED, font=f_tick)

    # Legend gọn cho Panel B (tông đỏ đơn sắc theo mức độ, không trùng bảng màu Tier của Panel A)
    draw.rectangle([p2_x0, y_top - 44, p2_x0 + 28, y_top - 16], fill=COLOR_RED, outline=COLOR_TEXT, width=2)
    draw.text((p2_x0 + 38, y_top - 46), "≥ 40% (Rất cao)", fill=COLOR_TEXT, font=f_legend)
    draw.rectangle([p2_x0 + 340, y_top - 44, p2_x0 + 368, y_top - 16], fill="#F87171", outline=COLOR_TEXT, width=2)
    draw.text((p2_x0 + 378, y_top - 46), "< 40%", fill=COLOR_TEXT, font=f_legend)

    # Vẽ từng dòng class
    row_h = (y_bot - y_top) / len(top10)
    box_half = int(row_h * 0.25)

    for i, r in enumerate(top10):
        cy = int(y_top + row_h * (i + 0.5))
        # Đường phân cách ngang mảnh
        if i > 0:
            y_sep = int(y_top + row_h * i)
            draw.line([(p1_x0, y_sep), (p1_x1, y_sep)], fill=COLOR_GRID, width=1)
            draw.line([(p2_x0, y_sep), (p2_x1, y_sep)], fill=COLOR_GRID, width=1)

        cls_raw = r["class"]
        short_name = CLASS_SHORT_NAMES.get(cls_raw, cls_raw.split(".")[-1].title())
        cnt = int(float(r["count"]))
        pct_obj = float(r["pct_objects"])

        # Nhãn tên class bên trái
        lbl_main = f"{short_name}"
        lbl_sub = f"n={cnt:,} ({pct_obj:.1f}%)"
        mb = draw.textbbox((0, 0), lbl_main, font=f_label)
        sb = draw.textbbox((0, 0), lbl_sub, font=f_small)
        draw.text((p1_x0 - 30 - (mb[2] - mb[0]), cy - 38), lbl_main, fill=COLOR_TEXT, font=f_label)
        draw.text((p1_x0 - 30 - (sb[2] - sb[0]), cy + 6), lbl_sub, fill=COLOR_MUTED, font=f_small)

        # ---- Panel A: Boxplot IQR (P25 - Median - P75) ----
        p25 = float(r["density_p25"])
        med = float(r["density_median"])
        p75 = float(r["density_p75"])

        c_tier = tier_color_by_density(med)
        c_bg = tier_bg_by_density(med)

        x25 = x_for_density(p25)
        xmed = x_for_density(med)
        x75 = x_for_density(p75)

        # Hộp P25 -> P75
        draw.rectangle([x25, cy - box_half, max(x25 + 10, x75), cy + box_half], fill=c_bg, outline=c_tier, width=4)
        # Vạch đậm Median + chấm tròn
        draw.line([(xmed, cy - box_half - 6), (xmed, cy + box_half + 6)], fill=c_tier, width=7)
        draw.ellipse([xmed - 11, cy - 11, xmed + 11, cy + 11], fill=c_tier, outline="#FFFFFF", width=2)

        # Chú thích số Median ngay bên phải hộp
        med_txt = f"{med:.2f} (IQR: {p25:.1f}–{p75:.1f})"
        draw.text((max(x75, xmed) + 18, cy - 20), med_txt, fill=c_tier, font=f_val)

        # ---- Panel B: Thanh ngang % ≤ 2 điểm (tông đỏ theo mức độ) ----
        le2_pct = float(r["le2_pts_ratio"]) * 100.0
        bar_c = COLOR_RED if le2_pct >= 40.0 else "#F87171"
        txt_c = COLOR_RED_DARK if le2_pct >= 40.0 else COLOR_MUTED
        x_end = x_for_pct(le2_pct)
        draw.rectangle([p2_x0, cy - box_half, x_end, cy + box_half], fill=bar_c, outline=COLOR_TEXT, width=2)
        draw.text((x_end + 16, cy - 20), f"{le2_pct:.1f}%", fill=txt_c, font=f_val)

    # Chú thích trục X & Legend dưới cùng
    draw.text((p1_x0 + 540, y_bot + 65), "Mật độ điểm LiDAR (pts/m², thang log)", fill=COLOR_MUTED, font=f_label)
    draw.text((p2_x0 + 260, y_bot + 65), "Tỷ lệ vật thể có ≤ 2 điểm (%)", fill=COLOR_MUTED, font=f_label)

    # Footer
    draw.line([(110, 2035), (3490, 2035)], fill=COLOR_GRID, width=3)
    draw.text(
        (110, 2058),
        "Nguồn: outputs/reports/density_by_class.csv (J1.1 EDA)  |  Dự án M45 — Nhóm A-058  |  Xuất chuẩn 300 DPI",
        fill=COLOR_MUTED,
        font=f_small,
    )

    out_path = FIGURES_DIR / "fig02_density_by_class.png"
    img.save(out_path, dpi=(300, 300))
    return out_path


def main():
    p1 = plot_fig01_density_by_distance()
    p2 = plot_fig02_density_by_class()
    print(f"Saved: {p1}")
    print(f"Saved: {p2}")


if __name__ == "__main__":
    main()
