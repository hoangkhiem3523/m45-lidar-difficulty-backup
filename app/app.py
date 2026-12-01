"""
M45 — Khung App Demo J4.1 (Streamlit + Plotly 3D)
Chức năng:
- Sidebar: chọn sample mẫu, lọc Tier (Đỏ / Vàng / Xanh), nút gạt 1-sweep / 5-sweep, chọn vật thể.
- Màn hình chính 2 cột:
    + Trái: Ảnh Camera 2D (mock sẵn sàng thay bằng ảnh CAM_FRONT thật ở J4.2) + Info chi tiết vật thể.
    + Phải: Plotly 3D Point Cloud + 3D Bounding Box xoay 360° & zoom mượt.
"""

import math
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from PIL import Image, ImageDraw

st.set_page_config(
    page_title="M45 — Demo Cảnh Báo Sai Hướng (Yaw) 3D LiDAR",
    page_icon="🚗",
    layout="wide",
)

# Bảng màu & nhãn chuẩn cho 3 Tier
TIER_STYLES = {
    "Đỏ": {"label": "🔴 Đỏ (Rủi ro cao)", "hex": "#ef4444", "rgb": (239, 68, 68)},
    "Vàng": {"label": "🟡 Vàng (Cần lưu ý)", "hex": "#f59e0b", "rgb": (245, 158, 11)},
    "Xanh": {"label": "🟢 Xanh (An toàn)", "hex": "#22c55e", "rgb": (34, 197, 94)},
}


def compute_tier_and_score(num_pts: int, dist: float, extent_l: float, has_l_shape: bool):
    """Tính Risk Score (0-100), phân loại Tier (Đỏ/Vàng/Xanh) và lý do cảnh báo."""
    pts_risk = max(0.0, min(1.0, (35.0 - num_pts) / 30.0))
    dist_risk = max(0.0, min(1.0, (dist - 15.0) / 45.0))
    geom_risk = 1.0 - extent_l
    score = int(round((0.45 * pts_risk + 0.25 * dist_risk + 0.30 * geom_risk) * 100))

    if score >= 70 or num_pts < 12:
        tier = "Đỏ"
        reasons = []
        if num_pts < 15:
            reasons.append(f"rất ít điểm ({num_pts} điểm)")
        if not has_l_shape:
            reasons.append("chỉ bám 1 cạnh (mất hình chữ L)")
        if dist > 38:
            reasons.append(f"ở xa ({dist:.1f}m)")
        reason = (
            "Nguy cơ cao vẽ ngược 180° / lệch yaw do "
            + ", ".join(reasons)
            + ". Đề xuất bật 5-sweep hoặc đối chiếu ảnh Camera 2D."
        )
    elif score >= 40:
        tier = "Vàng"
        reason = (
            f"Điểm hơi thưa ({num_pts} điểm, phủ {int(extent_l * 100)}% chiều dài) "
            "-> Reviewer nên kiểm tra nhanh hướng đầu/đuôi."
        )
    else:
        tier = "Xanh"
        reason = (
            f"Điểm dày ({num_pts} điểm), rõ hình chữ L (phủ {int(extent_l * 100)}% chiều dài) "
            "-> Dễ xác định chính xác góc yaw."
        )
    return score, tier, reason


@st.cache_data
def load_sample_data(sample_id: int, use_5_sweep: bool):
    """
    Sinh dữ liệu mẫu cho J4.1 (2-3 sample).
    TODO (J4.2): Thay hàm này bằng dữ liệu thật đọc từ objects.csv + point cloud nuScenes.
    """
    rng = np.random.default_rng(seed=100 + sample_id * 31)

    # 1. Tạo điểm mặt đường (ground points)
    n_ground = 1600 if use_5_sweep else 700
    r = rng.uniform(3.5, 62.0, n_ground)
    theta = rng.uniform(0, 2 * np.pi, n_ground)
    ground_pts = np.column_stack(
        [r * np.cos(theta), r * np.sin(theta), rng.normal(-1.7, 0.04, n_ground)]
    )

    # 2. Danh sách vật thể mẫu: (class, x, y, l, w, h, yaw_deg, pts_1sweep, one_side_1sweep)
    specs = [
        ("Car", 12.0, -3.2, 4.5, 1.9, 1.5, 4, 130, False),
        ("Car", 19.5, 4.0, 4.6, 1.9, 1.5, 178, 84, False),
        ("Truck", 26.0, -6.5, 7.6, 2.5, 3.0, 2, 95, False),
        ("Car", 32.0, 2.8, 4.4, 1.85, 1.5, -6, 26, False),
        ("Car", 38.0, -9.5, 4.5, 1.9, 1.5, 10, 17, True),
        ("Cyclist", 23.0, 8.2, 1.8, 0.7, 1.6, 174, 14, True),
        ("Car", 45.5, 3.6, 4.6, 1.9, 1.5, 180, 9, True),
        ("Car", 52.0, -4.2, 4.5, 1.9, 1.5, 1, 6, True),
        ("Truck", 49.5, 10.5, 7.5, 2.4, 3.0, -175, 11, True),
        ("Car", 57.0, 1.0, 4.5, 1.85, 1.5, 5, 4, True),
    ]

    obj_pts_all = []
    rows = []

    for idx, (cls, x, y, l, w, h, yaw_deg, pts_1s, one_side_1s) in enumerate(specs, start=1):
        x_f = x + rng.uniform(-1.8, 1.8)
        y_f = y + rng.uniform(-0.7, 0.7)
        z_f = -1.7 + h / 2.0
        yaw_rad = math.radians(yaw_deg + rng.uniform(-3, 3))
        dist = float(math.hypot(x_f, y_f))

        # Mô phỏng hiệu ứng 1-sweep vs 5-sweep:
        # Gộp 5 sweep giúp số điểm tăng ~3.5-4.5x và nhiều ca khó hiện rõ lại hình chữ L
        pts_1sweep = max(3, int(pts_1s + rng.integers(-2, 3)))
        pts_5sweep = int(round(pts_1sweep * rng.uniform(3.6, 4.5)))

        extent_1s = round(float(rng.uniform(0.15, 0.28) if one_side_1s else rng.uniform(0.65, 0.92)), 2)
        extent_5s = round(min(0.95, extent_1s + (0.42 if one_side_1s else 0.08)), 2)
        l_shape_5s = True if pts_5sweep >= 25 else (not one_side_1s)

        # Tính cả 2 chế độ để so sánh "Rescued" (cứu được ca Đỏ nhờ 5-sweep)
        score_1s, tier_1s, reason_1s = compute_tier_and_score(pts_1sweep, dist, extent_1s, not one_side_1s)
        score_5s, tier_5s, reason_5s = compute_tier_and_score(pts_5sweep, dist, extent_5s, l_shape_5s)

        if use_5_sweep:
            n_pts, extent_cur, has_l_cur = pts_5sweep, extent_5s, l_shape_5s
            score_cur, tier_cur, reason_cur = score_5s, tier_5s, reason_5s
        else:
            n_pts, extent_cur, has_l_cur = pts_1sweep, extent_1s, not one_side_1s
            score_cur, tier_cur, reason_cur = score_1s, tier_1s, reason_1s

        # Sinh cụm điểm LiDAR cục bộ bên trong box
        if not has_l_cur:
            lx = rng.uniform(-l / 2, -l / 2 + l * 0.25, n_pts)
            ly = rng.uniform(-w / 2, w / 2, n_pts)
        else:
            n1 = n_pts // 2
            n2 = n_pts - n1
            lx = np.concatenate(
                [rng.uniform(-l / 2, l / 2, n1), np.full(n2, -l / 2) + rng.normal(0, 0.05, n2)]
            )
            ly = np.concatenate(
                [np.full(n1, -w / 2) + rng.normal(0, 0.05, n1), rng.uniform(-w / 2, w / 2, n2)]
            )
        lz = rng.uniform(-h / 2 + 0.1, h / 2, n_pts)

        # Xoay từ hệ cục bộ box ra hệ tọa độ LiDAR
        c, s = math.cos(yaw_rad), math.sin(yaw_rad)
        wx = c * lx - s * ly + x_f
        wy = s * lx + c * ly + y_f
        wz = lz + z_f
        obj_pts_all.append(np.column_stack([wx, wy, wz]))

        rescued = (tier_1s == "Đỏ") and (tier_5s != "Đỏ")

        rows.append(
            {
                "obj_id": f"S{sample_id:02d}_OBJ{idx:02d}",
                "class": cls,
                "tier": tier_cur,
                "tier_1sweep": tier_1s,
                "tier_5sweep": tier_5s,
                "rescued_by_5sweep": rescued,
                "risk_score": score_cur,
                "num_points": n_pts,
                "pts_1sweep": pts_1sweep,
                "pts_5sweep": pts_5sweep,
                "distance_m": round(dist, 1),
                "extent_ratio": extent_cur,
                "has_l_shape": has_l_cur,
                "x": round(x_f, 2),
                "y": round(y_f, 2),
                "z": round(z_f, 2),
                "l": l,
                "w": w,
                "h": h,
                "yaw_rad": yaw_rad,
                "yaw_deg": round(math.degrees(yaw_rad), 1),
                "reason": reason_cur,
            }
        )

    return ground_pts, np.vstack(obj_pts_all), pd.DataFrame(rows)


def render_mock_camera_2d(row: pd.Series, sample_id: int, use_5_sweep: bool) -> Image.Image:
    """
    Tạo ảnh Camera 2D minh họa (mock cho J4.1).
    TODO (J4.2): Thay bằng ảnh thật CAM_FRONT từ nuScenes + chiếu 3D box lên 2D.
    """
    W, H = 720, 405
    img = Image.new("RGB", (W, H), (22, 30, 46))
    draw = ImageDraw.Draw(img)

    # Bầu trời & mặt đường phối cảnh đơn giản
    draw.rectangle([0, 0, W, 175], fill=(30, 41, 59))
    draw.polygon([(0, H), (W, H), (465, 175), (255, 175)], fill=(51, 65, 85))
    # Vạch kẻ đường giữa
    for y_start in range(185, H, 45):
        draw.line([(W // 2, y_start), (W // 2, min(H, y_start + 22))], fill=(148, 163, 184), width=3)

    # Vị trí & kích thước 2D box tỉ lệ nghịch với khoảng cách
    scale = max(0.32, min(1.0, 22.0 / max(10.0, row["distance_m"])))
    bw = int(190 * scale)
    bh = int(115 * scale)
    cx = int(W // 2 - row["y"] * 12)
    cx = max(bw // 2 + 20, min(W - bw // 2 - 20, cx))
    cy = int(205 + (1.0 - min(1.0, row["distance_m"] / 60.0)) * 95)

    x1, y1, x2, y2 = cx - bw // 2, cy - bh // 2, cx + bw // 2, cy + bh // 2
    tier_rgb = TIER_STYLES[row["tier"]]["rgb"]

    # Vẽ thân xe giả lập bên trong box
    draw.rectangle([x1 + 8, y1 + int(bh * 0.35), x2 - 8, y2 - 6], fill=(71, 85, 105), outline=(203, 213, 225), width=2)
    draw.rectangle([x1 + int(bw * 0.18), y1 + 8, x2 - int(bw * 0.18), y1 + int(bh * 0.38)], fill=(100, 116, 139))

    # Vẽ 2D Bounding Box tô màu theo Tier
    draw.rectangle([x1, y1, x2, y2], outline=tier_rgb, width=4)

    # Nhãn trên đầu box
    tag = f"{row['obj_id']} | {row['class']} | Tier {row['tier']} ({row['risk_score']})"
    draw.rectangle([x1, max(0, y1 - 24), min(W, x1 + len(tag) * 7 + 16), y1], fill=tier_rgb)
    draw.text((x1 + 6, max(2, y1 - 20)), tag, fill=(255, 255, 255))

    # Header góc trên ảnh
    sweep_txt = "5-SWEEP" if use_5_sweep else "1-SWEEP"
    draw.rectangle([0, 0, W, 30], fill=(15, 23, 42))
    draw.text(
        (12, 8),
        f"CAM_FRONT (Mock 2D - Sample #{sample_id:02d}) | Mode: {sweep_txt} | Dist: {row['distance_m']}m | Yaw: {row['yaw_deg']} deg",
        fill=(226, 232, 240),
    )
    return img


def box_wireframe_coords(row: pd.Series):
    """Tính 12 cạnh khung 3D Bounding Box và đường chỉ hướng đầu xe (yaw)."""
    l, w, h = row["l"], row["w"], row["h"]
    c, s = math.cos(row["yaw_rad"]), math.sin(row["yaw_rad"])

    corners_local = np.array(
        [
            [l / 2, w / 2, -h / 2],
            [l / 2, -w / 2, -h / 2],
            [-l / 2, -w / 2, -h / 2],
            [-l / 2, w / 2, -h / 2],
            [l / 2, w / 2, h / 2],
            [l / 2, -w / 2, h / 2],
            [-l / 2, -w / 2, h / 2],
            [-l / 2, w / 2, h / 2],
        ]
    )
    rot = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
    corners = corners_local @ rot.T + np.array([row["x"], row["y"], row["z"]])

    edges = [
        (0, 1), (1, 2), (2, 3), (3, 0),
        (4, 5), (5, 6), (6, 7), (7, 4),
        (0, 4), (1, 5), (2, 6), (3, 7),
    ]
    xs, ys, zs = [], [], []
    for i, j in edges:
        xs.extend([corners[i, 0], corners[j, 0], None])
        ys.extend([corners[i, 1], corners[j, 1], None])
        zs.extend([corners[i, 2], corners[j, 2], None])

    front_x = row["x"] + c * (l * 0.78)
    front_y = row["y"] + s * (l * 0.78)
    arrow = ([row["x"], front_x], [row["y"], front_y], [row["z"], row["z"]])
    return xs, ys, zs, arrow


# ===================== SIDEBAR =====================
st.sidebar.title("⚙️ Bộ lọc Demo M45")

sample_id = st.sidebar.selectbox(
    "Chọn Sample mẫu",
    options=[1, 2, 3],
    format_func=lambda i: {
        1: "Sample #01 — Ngã tư nhiều xe",
        2: "Sample #02 — Xe ở xa (điểm thưa)",
        3: "Sample #03 — Khuất tầm nhìn",
    }[i],
)

st.sidebar.markdown("---")
st.sidebar.subheader("🔄 Chế độ LiDAR Sweep")
use_5_sweep = st.sidebar.toggle(
    "Bật chế độ 5-sweep (tắt = 1-sweep)",
    value=False,
    help="Gạt để so sánh độ thưa điểm giữa 1-sweep gốc và 5-sweep gộp nhiều frame.",
)
st.sidebar.info("Đang xem: **5-SWEEP (gộp 5 frame)**" if use_5_sweep else "Đang xem: **1-SWEEP (gốc)**")

st.sidebar.markdown("---")
st.sidebar.subheader("🚦 Lọc theo Tier rủi ro")
selected_tiers = st.sidebar.multiselect(
    "Chọn Tier hiển thị",
    options=["Đỏ", "Vàng", "Xanh"],
    default=["Đỏ", "Vàng", "Xanh"],
    format_func=lambda t: TIER_STYLES[t]["label"],
)

show_ground = st.sidebar.checkbox("Hiển thị điểm mặt đường", value=True)

# Tải dữ liệu theo sample và chế độ sweep
ground_pts, obj_pts, df = load_sample_data(sample_id, use_5_sweep)
filtered_df = df[df["tier"].isin(selected_tiers)].sort_values("risk_score", ascending=False).reset_index(drop=True)

# Chọn vật thể để soi chi tiết ở cột trái
st.sidebar.markdown("---")
if len(filtered_df) > 0:
    focus_obj_id = st.sidebar.selectbox(
        "🎯 Chọn vật thể xem chi tiết",
        options=filtered_df["obj_id"].tolist(),
        format_func=lambda oid: (
            f"{oid} — {filtered_df.loc[filtered_df['obj_id'] == oid, 'class'].values[0]} "
            f"[{filtered_df.loc[filtered_df['obj_id'] == oid, 'tier'].values[0]}]"
        ),
    )
else:
    focus_obj_id = None


# ===================== HEADER & KPI =====================
st.title("🚗 M45 — Cảnh báo sớm vật thể 3D LiDAR dễ vẽ sai hướng (Yaw)")
st.caption(
    "Khung App Demo **J4.1** (Streamlit + Plotly 3D) — dùng dữ liệu mẫu trước, sẵn sàng cắm dữ liệu thật `nuScenes` ở J4.2."
)

n_red = int((df["tier"] == "Đỏ").sum())
n_yellow = int((df["tier"] == "Vàng").sum())
n_green = int((df["tier"] == "Xanh").sum())
n_red_1s = int((df["tier_1sweep"] == "Đỏ").sum())
n_rescued = int(df["rescued_by_5sweep"].sum())

k1, k2, k3, k4 = st.columns(4)
k1.metric("Tổng vật thể trong frame", len(df))
k2.metric(
    "🔴 Tier Đỏ (Rủi ro cao)",
    n_red,
    delta=f"{n_red - n_red_1s} ca so với 1-sweep" if use_5_sweep else None,
    delta_color="inverse",
)
k3.metric("🟡 Tier Vàng (Cần lưu ý)", n_yellow)
k4.metric(
    "🟢 Tier Xanh (An toàn)",
    n_green,
    delta=f"Cứu được {n_rescued}/{n_red_1s} ca Đỏ" if (use_5_sweep and n_red_1s > 0) else None,
)

st.divider()

# ===================== MÀN HÌNH CHÍNH 2 CỘT =====================
if len(filtered_df) == 0:
    st.warning("Không có vật thể nào thuộc Tier bạn đã chọn. Hãy chọn ít nhất 1 Tier ở Sidebar.")
else:
    focus_row = filtered_df[filtered_df["obj_id"] == focus_obj_id].iloc[0]
    left_col, right_col = st.columns([1.0, 1.35], gap="large")

    # ---------- CỘT TRÁI: ẢNH CAMERA 2D + INFO ----------
    with left_col:
        st.subheader("📷 Ảnh Camera 2D & Thông tin vật thể")

        cam_img = render_mock_camera_2d(focus_row, sample_id, use_5_sweep)
        st.image(cam_img, use_container_width=True)

        st.markdown(f"#### Chi tiết: `{focus_row['obj_id']}` ({focus_row['class']})")
        c1, c2, c3 = st.columns(3)
        c1.metric("Risk Score", f"{focus_row['risk_score']} / 100")
        c2.metric(
            "Số điểm LiDAR",
            f"{focus_row['num_points']}",
            delta=f"+{focus_row['pts_5sweep'] - focus_row['pts_1sweep']} (5-sweep)" if use_5_sweep else None,
        )
        c3.metric("Khoảng cách", f"{focus_row['distance_m']} m")

        info_table = pd.DataFrame(
            [
                ("Tier hiện tại", TIER_STYLES[focus_row["tier"]]["label"]),
                ("Chuyển biến Tier (1 → 5 sweep)", f"{focus_row['tier_1sweep']} → {focus_row['tier_5sweep']}"),
                ("Số điểm (1-sweep → 5-sweep)", f"{focus_row['pts_1sweep']} → {focus_row['pts_5sweep']} điểm"),
                ("Độ phủ chiều dài box", f"{int(focus_row['extent_ratio'] * 100)}%"),
                ("Có hình chữ L rõ ràng", "Có ✅" if focus_row["has_l_shape"] else "Không (chỉ 1 cạnh) ❌"),
                ("Góc hướng (Yaw)", f"{focus_row['yaw_deg']}°"),
            ],
            columns=["Chỉ số", "Giá trị"],
        )
        st.dataframe(info_table, use_container_width=True, hide_index=True)

        if focus_row["tier"] == "Đỏ":
            st.error(f"**Cảnh báo:** {focus_row['reason']}")
        elif focus_row["tier"] == "Vàng":
            st.warning(f"**Lưu ý:** {focus_row['reason']}")
        else:
            st.success(f"**Đánh giá:** {focus_row['reason']}")

    # ---------- CỘT PHẢI: PLOTLY 3D POINT CLOUD XOAY ĐƯỢC ----------
    with right_col:
        mode_badge = "5-Sweep (Gộp 5 frame)" if use_5_sweep else "1-Sweep (Gốc)"
        st.subheader(f"🌐 Plotly 3D Point Cloud — {mode_badge}")

        fig3d = go.Figure()

        if show_ground:
            fig3d.add_trace(
                go.Scatter3d(
                    x=ground_pts[:, 0],
                    y=ground_pts[:, 1],
                    z=ground_pts[:, 2],
                    mode="markers",
                    marker=dict(size=1.4, color="rgba(148, 163, 184, 0.30)"),
                    name="Mặt đường",
                    hoverinfo="skip",
                )
            )

        fig3d.add_trace(
            go.Scatter3d(
                x=obj_pts[:, 0],
                y=obj_pts[:, 1],
                z=obj_pts[:, 2],
                mode="markers",
                marker=dict(size=2.4, color="#38bdf8"),
                name="Điểm LiDAR vật thể",
                hoverinfo="skip",
            )
        )

        # Vị trí xe Ego (gắn LiDAR)
        fig3d.add_trace(
            go.Scatter3d(
                x=[0],
                y=[0],
                z=[0],
                mode="markers+text",
                marker=dict(size=6, color="#ffffff", symbol="diamond"),
                text=["EGO (LiDAR)"],
                textposition="top center",
                name="Xe Ego",
            )
        )

        # Vẽ 3D Bounding Box + mũi tên hướng Yaw cho từng vật thể đã lọc
        for _, row in filtered_df.iterrows():
            xs, ys, zs, arrow = box_wireframe_coords(row)
            c_hex = TIER_STYLES[row["tier"]]["hex"]
            is_focus = row["obj_id"] == focus_obj_id
            line_width = 7 if is_focus else 3.5

            hover_txt = (
                f"<b>{row['obj_id']} ({row['class']})</b><br>"
                f"Tier: <b>{row['tier']}</b> | Score: <b>{row['risk_score']}/100</b><br>"
                f"Điểm LiDAR: {row['num_points']} | Cách: {row['distance_m']}m<br>"
                f"Phủ chiều dài: {int(row['extent_ratio'] * 100)}% | Yaw: {row['yaw_deg']}°"
            )
            fig3d.add_trace(
                go.Scatter3d(
                    x=xs,
                    y=ys,
                    z=zs,
                    mode="lines",
                    line=dict(color=c_hex, width=line_width),
                    hovertext=hover_txt,
                    hoverinfo="text",
                    showlegend=False,
                )
            )
            # Mũi tên chỉ hướng đầu xe (yaw)
            fig3d.add_trace(
                go.Scatter3d(
                    x=arrow[0],
                    y=arrow[1],
                    z=arrow[2],
                    mode="lines",
                    line=dict(color="#fde047", width=6 if is_focus else 4),
                    hoverinfo="skip",
                    showlegend=False,
                )
            )

        fig3d.update_layout(
            height=620,
            margin=dict(l=0, r=0, t=10, b=0),
            scene=dict(
                xaxis_title="X — Phía trước (m)",
                yaxis_title="Y — Trái/Phải (m)",
                zaxis_title="Z — Độ cao (m)",
                aspectmode="data",
                bgcolor="#0f172a",
            ),
            paper_bgcolor="#0f172a",
            font=dict(color="white"),
            legend=dict(orientation="h", yanchor="bottom", y=0.01, x=0.01),
        )
        st.plotly_chart(fig3d, use_container_width=True)
        st.caption(
            "💡 Kéo chuột trái để xoay 360°, cuộn để zoom. Box nét đậm là vật thể đang chọn ở cột trái; đường màu vàng chỉ hướng đầu xe (yaw)."
        )

    # ===================== BẢNG TỔNG HỢP PHÍA DƯỚI =====================
    st.divider()
    st.subheader("📋 Bảng vật thể trong frame (Sắp xếp theo Risk Score giảm dần)")
    cols_show = [
        "obj_id",
        "class",
        "tier",
        "risk_score",
        "num_points",
        "distance_m",
        "extent_ratio",
        "yaw_deg",
        "reason",
    ]
    st.dataframe(filtered_df[cols_show], use_container_width=True, hide_index=True)
