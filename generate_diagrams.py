# -*- coding: utf-8 -*-
"""
Script ve 3 so do khoi & luu do thuat toan chat luong cao (300 DPI)
phuc vu Bao cao Cuoi ky Hoc phan Ky thuat Robot (Chu de 4: EKF + PID)
"""
import os
import matplotlib.pyplot as plt
import matplotlib.patches as patches

plt.rcParams['font.family'] = 'Times New Roman'
plt.rcParams['mathtext.fontset'] = 'stix'
plt.rcParams['axes.unicode_minus'] = False

OUT_DIR = r'c:\robot\Topic4_RobustMobileRobotControl\results'
os.makedirs(OUT_DIR, exist_ok=True)


def draw_box(ax, x, y, w, h, text, facecolor='#E8F1FA', edgecolor='#1F4E79',
             fontsize=11.5, fontweight='normal', style='round,pad=0.02', text_color='#000000', linespacing=1.35):
    box = patches.FancyBboxPatch(
        (x, y), w, h, boxstyle=style,
        facecolor=facecolor, edgecolor=edgecolor, linewidth=1.8, zorder=3
    )
    ax.add_patch(box)
    ax.text(x + w / 2, y + h / 2, text, ha='center', va='center',
            fontsize=fontsize, fontweight=fontweight, color=text_color, linespacing=linespacing, zorder=4)


def draw_diamond(ax, cx, cy, w, h, text, facecolor='#FFF2CC', edgecolor='#BF9000', fontsize=11.5, linespacing=1.45):
    pts = [(cx, cy + h/2), (cx + w/2, cy), (cx, cy - h/2), (cx - w/2, cy)]
    poly = patches.Polygon(pts, closed=True, facecolor=facecolor, edgecolor=edgecolor, linewidth=1.8, zorder=3)
    ax.add_patch(poly)
    ax.text(cx, cy, text, ha='center', va='center', fontsize=fontsize, fontweight='bold', color='#000000', linespacing=linespacing, zorder=4)


def draw_arrow(ax, x1, y1, x2, y2, label='', lx=None, ly=None, color='#111111', lw=1.8, rad=0.0, fontsize=11.5):
    ax.annotate(
        '', xy=(x2, y2), xytext=(x1, y1),
        arrowprops=dict(arrowstyle='-|>,head_length=0.65,head_width=0.38',
                        color=color, lw=lw, connectionstyle=f'arc3,rad={rad}'),
        zorder=5
    )
    if label:
        tx = lx if lx is not None else (x1 + x2) / 2
        ty = ly if ly is not None else (y1 + y2) / 2 + 0.02
        ax.text(tx, ty, label, ha='center', va='center', fontsize=fontsize,
                color=color, fontweight='bold',
                bbox=dict(boxstyle='round,pad=0.15', facecolor='white', edgecolor='none', alpha=0.90), zorder=6)


# =========================================================================
# HINH A: SO DO KIEN TRUC TONG THE HE THONG DIEU KHIEN EKF + PID
# =========================================================================
def _draw_system_architecture(lang='vn'):
    fig, ax = plt.subplots(figsize=(13.2, 6.8), dpi=400)
    ax.set_xlim(0, 13.2)
    ax.set_ylim(0, 6.8)
    ax.axis('off')

    if lang == 'vn':
        title = 'SƠ ĐỒ KIẾN TRÚC TỔNG THỂ HỆ THỐNG ĐIỀU KHIỂN ROBOT DI ĐỘNG (EKF + PID)'
        b_ref = 'Quỹ đạo tham chiếu\n(Reference Generator)\n$x_r, y_r, \\theta_r, v_r, \\omega_r$'
        b_tf  = 'Chuyển đổi Hệ tọa độ\nThân xe {B}\n$e_x, e_y, e_\\theta$'
        b_pid = 'Bộ điều khiển PID\n(Feedforward + P + I\n+ Filtered D + Anti-windup)'
        b_rob = 'Mô hình Robot Vi sai 2 Bánh\n(Differential Drive / Unicycle)\n+ Quán tính động cơ ($\\tau_v, \\tau_\\omega$)'
        b_slp = 'Nhiễu (4): Trượt bánh dọc & ngang\n$d_v(t),\\; d_\\omega(t),\\; v_{y,\\mathrm{slip}}(t)$'
        b_sen = 'Cảm biến Vị trí & Góc (UWB/IMU)\n+ Nhiễu (1) Gaussian\n+ Nhiễu (2) Gai đột biến (Outliers)'
        b_enc = 'Encoder 2 Bánh xe (Odometry)\n+ Nhiễu (3) Encoder & Trôi (Drift)'
        b_ekf = 'Bộ lọc Kalman Mở rộng (EKF)\n• Dự đoán phi tuyến + Jacobian $F_k(\\hat{\\theta}_k)$\n• Chống gai đột biến $3\\sigma$ (Innovation Gating)'
        lbl_ff = 'Feedforward ($v_r, \\omega_r$)'
        lbl_zk = '$z_k$ (nhiễu)'
        fname = 'diagram_1_system_architecture.png'
    else:
        title = 'OVERALL CLOSED-LOOP SYSTEM ARCHITECTURE FOR MOBILE ROBOT CONTROL (EKF + PID)'
        b_ref = 'Reference Trajectory\nGenerator\n$x_r, y_r, \\theta_r, v_r, \\omega_r$'
        b_tf  = 'Body-Frame {B}\nError Transform\n$e_x, e_y, e_\\theta$'
        b_pid = 'PID Controller\n(Feedforward + P + I\n+ Filtered D + Anti-windup)'
        b_rob = 'Differential-Drive Robot\n(Unicycle Kinematics)\n+ Actuator Dynamics ($\\tau_v, \\tau_\\omega$)'
        b_slp = 'Noise (4): Wheel Slip (Long. & Lat.)\n$d_v(t),\\; d_\\omega(t),\\; v_{y,\\mathrm{slip}}(t)$'
        b_sen = 'Position & Heading Sensors (UWB/IMU)\n+ Noise (1) Gaussian\n+ Noise (2) Sensor Spikes (Outliers)'
        b_enc = 'Wheel Encoders (Odometry)\n+ Noise (3) White Noise & Drift'
        b_ekf = 'Extended Kalman Filter (EKF)\n• Nonlinear Predict + Jacobian $F_k(\\hat{\\theta}_k)$\n• $3\\sigma$ Outlier Rejection (Innovation Gating)'
        lbl_ff = 'Feedforward ($v_r, \\omega_r$)'
        lbl_zk = '$z_k$ (noisy)'
        fname = 'diagram_1_system_architecture_en.png'

    ax.text(6.60, 6.48, title, ha='center', va='center', fontsize=14.2, fontweight='bold', color='#1B365D')

    # Forward Path
    draw_box(ax, 0.25, 3.65, 2.15, 1.25, b_ref,
             facecolor='#E2EFDA', edgecolor='#385723', fontsize=10.8, fontweight='bold', linespacing=1.30)

    draw_box(ax, 2.95, 3.65, 2.15, 1.25, b_tf,
             facecolor='#DDEBF7', edgecolor='#1F4E79', fontsize=10.8, fontweight='bold', linespacing=1.30)

    draw_box(ax, 5.65, 3.65, 2.65, 1.25, b_pid,
             facecolor='#D9E1F2', edgecolor='#203764', fontsize=10.8, fontweight='bold', linespacing=1.30)

    draw_box(ax, 9.10, 3.65, 3.05, 1.25, b_rob,
             facecolor='#FCE4D6', edgecolor='#C55A11', fontsize=10.8, fontweight='bold', linespacing=1.30)

    # Feedforward (v_r, w_r) branch
    ff_color = '#385723'
    ax.plot([1.32, 1.32], [4.92, 5.58], color=ff_color, lw=1.9, zorder=5)
    ax.plot([1.32, 6.98], [5.58, 5.58], color=ff_color, lw=1.9, zorder=5)
    draw_arrow(ax, 6.98, 5.58, 6.98, 4.92, lbl_ff, lx=4.15, ly=5.86, color=ff_color, lw=1.9, fontsize=11.5)

    # Wheel Slip disturbance
    draw_box(ax, 9.20, 5.30, 2.85, 0.68, b_slp,
             facecolor='#F8CBAD', edgecolor='#C00000', fontsize=10.3, fontweight='bold', text_color='#800000', linespacing=1.25)
    draw_arrow(ax, 10.62, 5.28, 10.62, 4.92, color='#C00000', lw=1.8)

    # Forward arrows
    draw_arrow(ax, 2.42, 4.28, 2.93, 4.28)
    draw_arrow(ax, 5.12, 4.28, 5.63, 4.28, '$e_B$', lx=5.38, ly=4.56, fontsize=11.5)
    draw_arrow(ax, 8.32, 4.28, 9.08, 4.28, '$v_{\\mathrm{cmd}}, \\omega_{\\mathrm{cmd}}$', lx=8.70, ly=4.58, fontsize=11.0)

    # True state output
    ax.plot([12.17, 12.82], [4.28, 4.28], color='#111111', lw=1.8)
    ax.text(12.60, 4.68, '$q_{\\mathrm{true}}$\n$[x,y,\\theta]^T$', ha='center', va='center', fontsize=11.0, fontweight='bold')

    # Feedback Path
    draw_box(ax, 9.05, 1.55, 3.10, 1.20, b_sen,
             facecolor='#FFF2CC', edgecolor='#BF9000', fontsize=10.5, fontweight='bold', linespacing=1.30)

    draw_box(ax, 5.65, 0.25, 2.75, 1.00, b_enc,
             facecolor='#FFF2CC', edgecolor='#BF9000', fontsize=10.5, fontweight='bold', linespacing=1.30)

    draw_box(ax, 3.15, 1.50, 4.15, 1.25, b_ekf,
             facecolor='#E2EFDA', edgecolor='#2E75B6', fontsize=10.6, fontweight='bold', linespacing=1.32)

    # Feedback connections
    ax.plot([12.58, 12.58], [4.28, 2.15], color='#111111', lw=1.7)
    draw_arrow(ax, 12.58, 2.15, 12.17, 2.15)

    draw_arrow(ax, 9.03, 2.15, 7.32, 2.15, lbl_zk, lx=8.18, ly=2.42, color='#B45F06', fontsize=11.2)

    ax.plot([8.70, 8.70], [4.28, 0.75], color='#444444', lw=1.5, ls='--')
    draw_arrow(ax, 8.70, 0.75, 8.42, 0.75, color='#444444', lw=1.5)
    ax.plot([5.63, 5.15], [0.75, 0.75], color='#444444', lw=1.5)
    draw_arrow(ax, 5.15, 0.75, 5.15, 1.48, '$v_{\\mathrm{odom}}, \\omega_{\\mathrm{odom}}$', lx=4.22, ly=0.96, color='#444444', lw=1.5, fontsize=11.0)

    ax.plot([3.13, 1.95], [2.15, 2.15], color='#1F4E79', lw=1.9)
    ax.plot([1.95, 1.95], [2.15, 3.18], color='#1F4E79', lw=1.9)
    ax.plot([1.95, 4.02], [3.18, 3.18], color='#1F4E79', lw=1.9)
    draw_arrow(ax, 4.02, 3.18, 4.02, 3.63, '$\\hat{q}_{\\mathrm{EKF}} = [\\hat{x}, \\hat{y}, \\hat{\\theta}]^T$',
               lx=2.95, ly=2.92, color='#1F4E79', lw=1.9, fontsize=11.2)

    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, fname), dpi=400, bbox_inches='tight', facecolor='white')
    plt.close(fig)


def make_system_architecture():
    _draw_system_architecture('vn')
    _draw_system_architecture('en')


# =========================================================================
# HINH B: LUU DO THUAT TOAN BO LOC KALMAN MO RONG (EKF) - NAM NGANG (VN & EN)
# =========================================================================
def _draw_ekf_horizontal(lang='vn'):
    fig, ax = plt.subplots(figsize=(14.6, 6.8), dpi=400)
    ax.set_xlim(0, 14.6)
    ax.set_ylim(0, 6.8)
    ax.axis('off')

    if lang == 'vn':
        title = 'LƯU ĐỒ THUẬT TOÁN BỘ LỌC KALMAN MỞ RỘNG (EKF) TÍCH HỢP CHỐNG GAI ĐỘT BIẾN (3$\\sigma$ GATING)'
        t_init = 'Khởi tạo trạng thái ban đầu\n$\\hat{x}_0 = z_0,\\; P_0 = \\mathrm{diag}(0.04, 0.04, 0.02)$\n$Q,\\; R$'
        t_step1 = (
            'BƯỚC 1: DỰ ĐOÁN PHI TUYẾN\n'
            'Đọc Encoder: $v_{\\mathrm{odom}}, \\omega_{\\mathrm{odom}}$\n'
            '$\\hat{x}_{k|k-1} = \\hat{x}_{k-1} + \\Delta t\\, v_{\\mathrm{odom}}\\cos\\hat{\\theta}_{k-1}$\n'
            '$\\hat{y}_{k|k-1} = \\hat{y}_{k-1} + \\Delta t\\, v_{\\mathrm{odom}}\\sin\\hat{\\theta}_{k-1}$\n'
            '$\\hat{\\theta}_{k|k-1} = \\hat{\\theta}_{k-1} + \\Delta t\\, \\omega_{\\mathrm{odom}}$\n'
            'Jacobian $F_k = \\partial f/\\partial x|_{\\hat{\\theta}_{k-1}}$\n'
            '$P_{k|k-1} = F_k P_{k-1} F_k^T + Q$'
        )
        t_step2 = (
            'BƯỚC 2: ĐỌC CẢM BIẾN & ĐỔI MỚI\n'
            'Đọc UWB/IMU: $z_k = [x_m, y_m, \\theta_m]^T$\n'
            'Innovation: $\\tilde{y}_k = z_k - \\hat{x}_{k|k-1}$\n'
            '(chuẩn hóa góc về $[-\\pi, \\pi]$)'
        )
        t_diam = 'Kiểm tra gai?\n$\\|\\tilde{y}_{k,xy}\\| > 3\\sigma_{xy}$'
        t_yes_lbl = 'Đúng (Outlier!)'
        t_no_lbl  = 'Sai (Bình thường)'
        t_out  = 'Phát hiện Gai đột biến:\nTăng phạt $R_{\\mathrm{adapt}} = 25\\,R$'
        t_norm = 'Phép đo bình thường:\nGiữ nguyên $R_{\\mathrm{adapt}} = R$'
        t_step3 = (
            'BƯỚC 3: CẬP NHẬT KALMAN\n'
            'Độ lợi Kalman:\n'
            '$K_k = P_{k|k-1}(P_{k|k-1} + R_{\\mathrm{adapt}})^{-1}$\n'
            'Cập nhật trạng thái & hiệp phương sai:\n'
            '$\\hat{x}_k = \\hat{x}_{k|k-1} + K_k \\tilde{y}_k$\n'
            '$P_k = (I_3 - K_k) P_{k|k-1}$'
        )
        t_loop = 'Bước kế tiếp: $k \\leftarrow k + 1$'
        fname = 'diagram_2_ekf_flowchart.png'
    else:
        title = 'EXTENDED KALMAN FILTER (EKF) ALGORITHM FLOWCHART WITH 3$\\sigma$ OUTLIER REJECTION'
        t_init = 'Initialization\n$\\hat{x}_0 = z_0,\\; P_0 = \\mathrm{diag}(0.04, 0.04, 0.02)$\n$Q,\\; R$'
        t_step1 = (
            'STEP 1: NONLINEAR PREDICTION\n'
            'Read Encoders: $v_{\\mathrm{odom}}, \\omega_{\\mathrm{odom}}$\n'
            '$\\hat{x}_{k|k-1} = \\hat{x}_{k-1} + \\Delta t\\, v_{\\mathrm{odom}}\\cos\\hat{\\theta}_{k-1}$\n'
            '$\\hat{y}_{k|k-1} = \\hat{y}_{k-1} + \\Delta t\\, v_{\\mathrm{odom}}\\sin\\hat{\\theta}_{k-1}$\n'
            '$\\hat{\\theta}_{k|k-1} = \\hat{\\theta}_{k-1} + \\Delta t\\, \\omega_{\\mathrm{odom}}$\n'
            'Jacobian $F_k = \\partial f/\\partial x|_{\\hat{\\theta}_{k-1}}$\n'
            '$P_{k|k-1} = F_k P_{k-1} F_k^T + Q$'
        )
        t_step2 = (
            'STEP 2: SENSORS & INNOVATION\n'
            'Read UWB/IMU: $z_k = [x_m, y_m, \\theta_m]^T$\n'
            'Innovation: $\\tilde{y}_k = z_k - \\hat{x}_{k|k-1}$\n'
            '(wrap heading angle to $[-\\pi, \\pi]$)'
        )
        t_diam = 'Outlier check?\n$\\|\\tilde{y}_{k,xy}\\| > 3\\sigma_{xy}$'
        t_yes_lbl = 'Yes (Outlier!)'
        t_no_lbl  = 'No (Normal)'
        t_out  = 'Outlier Detected:\nInflate $R_{\\mathrm{adapt}} = 25\\,R$'
        t_norm = 'Normal Measurement:\nKeep $R_{\\mathrm{adapt}} = R$'
        t_step3 = (
            'STEP 3: KALMAN UPDATE\n'
            'Kalman Gain:\n'
            '$K_k = P_{k|k-1}(P_{k|k-1} + R_{\\mathrm{adapt}})^{-1}$\n'
            'Update State & Covariance:\n'
            '$\\hat{x}_k = \\hat{x}_{k|k-1} + K_k \\tilde{y}_k$\n'
            '$P_k = (I_3 - K_k) P_{k|k-1}$'
        )
        t_loop = 'Next time step: $k \\leftarrow k + 1$'
        fname = 'diagram_2_ekf_flowchart_en.png'

    ax.text(7.30, 6.48, title, ha='center', va='center', fontsize=15.0, fontweight='bold', color='#1B365D')

    # Column 1: Init (top) -> Step 1 (bottom)
    draw_box(ax, 0.15, 4.90, 3.60, 1.15, t_init,
             facecolor='#E2EFDA', edgecolor='#385723', fontsize=11.5, fontweight='bold', style='round,pad=0.03', linespacing=1.40)
    draw_box(ax, 0.15, 1.15, 3.60, 3.30, t_step1,
             facecolor='#DDEBF7', edgecolor='#1F4E79', fontsize=11.2, fontweight='bold', linespacing=1.60)

    # Column 2: Step 2 (top) -> Diamond (bottom)
    draw_box(ax, 4.25, 4.55, 3.45, 1.50, t_step2,
             facecolor='#FFF2CC', edgecolor='#BF9000', fontsize=11.2, fontweight='bold', linespacing=1.45)
    draw_diamond(ax, 5.98, 2.55, 3.05, 1.75, t_diam,
                 facecolor='#FCE4D6', edgecolor='#C55A11', fontsize=11.5, linespacing=1.55)

    # Column 3: Outlier (top) & Normal (bottom)
    draw_box(ax, 8.20, 3.30, 2.35, 1.10, t_out,
             facecolor='#F8CBAD', edgecolor='#C00000', fontsize=11.2, fontweight='bold', text_color='#800000', linespacing=1.40)
    draw_box(ax, 8.20, 1.25, 2.35, 1.10, t_norm,
             facecolor='#E2EFDA', edgecolor='#385723', fontsize=11.2, fontweight='bold', linespacing=1.40)

    # Column 4: Step 3 Update (wider padding + clean arrow shaft)
    draw_box(ax, 11.20, 1.45, 3.25, 2.85, t_step3,
             facecolor='#D9E1F2', edgecolor='#203764', fontsize=11.0, fontweight='bold', linespacing=1.52)

    # --- Arrows ---
    # Init -> Step 1
    draw_arrow(ax, 1.95, 4.88, 1.95, 4.48)

    # Step 1 -> Step 2 (stepped right & up)
    ax.plot([3.77, 4.00], [2.88, 2.88], color='#111111', lw=1.8)
    ax.plot([4.00, 4.00], [2.88, 5.30], color='#111111', lw=1.8)
    draw_arrow(ax, 4.00, 5.30, 4.23, 5.30)

    # Step 2 -> Diamond
    draw_arrow(ax, 5.98, 4.53, 5.98, 3.40)

    # Diamond -> Outlier (Yes - right & up)
    ax.plot([7.46, 7.82], [2.55, 2.55], color='#C00000', lw=1.8)
    ax.plot([7.82, 7.82], [2.55, 3.85], color='#C00000', lw=1.8)
    draw_arrow(ax, 7.82, 3.85, 8.18, 3.85, t_yes_lbl, lx=7.12, ly=3.65, color='#C00000', fontsize=11.5)

    # Diamond -> Normal (No - down & right)
    ax.plot([5.98, 5.98], [1.72, 1.48], color='#385723', lw=1.8)
    draw_arrow(ax, 5.98, 1.48, 8.18, 1.48, t_no_lbl, lx=7.08, ly=1.18, color='#385723', fontsize=11.5)

    # Outlier & Normal -> Merge -> Step 3
    ax.plot([10.57, 10.82], [3.85, 3.85], color='#111111', lw=1.8)
    ax.plot([10.57, 10.82], [1.80, 1.80], color='#111111', lw=1.8)
    ax.plot([10.82, 10.82], [1.80, 3.85], color='#111111', lw=1.8)
    draw_arrow(ax, 10.82, 2.88, 11.18, 2.88)

    # Feedback loop: Step 3 -> Step 1 along bottom
    ax.plot([12.82, 12.82], [1.43, 0.45], color='#1F4E79', lw=1.9, ls='--')
    ax.plot([12.82, 1.95], [0.45, 0.45], color='#1F4E79', lw=1.9, ls='--')
    draw_arrow(ax, 1.95, 0.45, 1.95, 1.13, t_loop, lx=7.38, ly=0.45, color='#1F4E79', lw=1.9, fontsize=12.0)

    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, fname), dpi=400, bbox_inches='tight', facecolor='white')
    plt.close(fig)


def make_ekf_flowchart():
    _draw_ekf_horizontal('vn')
    _draw_ekf_horizontal('en')


# =========================================================================
# HINH C: SO DO KHOI BO DIEU KHIEN PID TRONG HE TOA DO THAN XE {B} (VN & EN)
# =========================================================================
def _draw_pid_flowchart(lang='vn'):
    fig, ax = plt.subplots(figsize=(13.2, 5.8), dpi=400)
    ax.set_xlim(0, 13.2)
    ax.set_ylim(0, 5.8)
    ax.axis('off')

    if lang == 'vn':
        title = 'SƠ ĐỒ CẤU TRÚC BỘ ĐIỀU KHIỂN PID BÁM QUỸ ĐẠO (FILTERED D + ANTI-WINDUP)'
        b_in  = 'Sai số trong hệ {B}\n(từ $\\hat{q}_{\\mathrm{EKF}}$ và $q_{\\mathrm{ref}}$):\n$e_x,\\; e_y,\\; e_\\theta$'
        b_p   = 'Khâu Tỷ lệ (P)\n$u_P = K_p \\cdot e(k)$\n(Tạo lực kéo nhanh về quỹ đạo)'
        b_i   = 'Khâu Tích phân (I) + Anti-windup\n$I(k) = \\mathrm{sat}(I(k-1) + e(k)\\Delta t,\\; \\pm 1.2)$\n(Triệt tiêu sai số tĩnh do trượt bánh)'
        b_d   = 'Khâu Đạo hàm (D) + Lọc thông thấp\n$d_f(k) = (1-\\alpha_d)d_f(k-1) + \\alpha_d\\frac{\\Delta e}{\\Delta t}$\n(Giảm vọt lố, không khuếch đại nhiễu)'
        b_ff  = 'Bù tiến (Feedforward)\n$v_r\\cos e_\\theta,\\; \\omega_r$'
        b_sat = 'Bão hòa vận tốc\n$|v| \\leq 1.8\\,\\mathrm{m/s}$\n$|\\omega| \\leq 3.0\\,\\mathrm{rad/s}$'
        b_out = 'Lệnh lái\n$v_{\\mathrm{cmd}}$\n$\\omega_{\\mathrm{cmd}}$'
        fname = 'diagram_3_pid_control_loop.png'
    else:
        title = 'TRAJECTORY-TRACKING PID CONTROLLER ARCHITECTURE (FILTERED D + ANTI-WINDUP)'
        b_in  = 'Body-Frame {B} Error\n(from $\\hat{q}_{\\mathrm{EKF}}$ & $q_{\\mathrm{ref}}$):\n$e_x,\\; e_y,\\; e_\\theta$'
        b_p   = 'Proportional Term (P)\n$u_P = K_p \\cdot e(k)$\n(Fast convergence to reference path)'
        b_i   = 'Integral Term (I) + Anti-windup\n$I(k) = \\mathrm{sat}(I(k-1) + e(k)\\Delta t,\\; \\pm 1.2)$\n(Eliminates steady-state slip offset)'
        b_d   = 'Derivative Term (D) + Low-Pass Filter\n$d_f(k) = (1-\\alpha_d)d_f(k-1) + \\alpha_d\\frac{\\Delta e}{\\Delta t}$\n(Damps oscillation, suppresses noise)'
        b_ff  = 'Feedforward Term\n$v_r\\cos e_\\theta,\\; \\omega_r$'
        b_sat = 'Actuator Saturation\n$|v| \\leq 1.8\\,\\mathrm{m/s}$\n$|\\omega| \\leq 3.0\\,\\mathrm{rad/s}$'
        b_out = 'Control Cmd\n$v_{\\mathrm{cmd}}$\n$\\omega_{\\mathrm{cmd}}$'
        fname = 'diagram_3_pid_control_loop_en.png'

    ax.text(6.60, 5.48, title, ha='center', va='center', fontsize=14.2, fontweight='bold', color='#1B365D')

    # Input
    draw_box(ax, 0.20, 2.05, 2.50, 1.50, b_in,
             facecolor='#E2EFDA', edgecolor='#385723', fontsize=11.0, fontweight='bold', linespacing=1.38)

    # 3 branches P, I, D
    draw_box(ax, 3.45, 3.85, 3.85, 1.15, b_p,
             facecolor='#DDEBF7', edgecolor='#1F4E79', fontsize=10.8, fontweight='bold', linespacing=1.32)

    draw_box(ax, 3.45, 2.22, 3.85, 1.20, b_i,
             facecolor='#FFF2CC', edgecolor='#BF9000', fontsize=10.8, fontweight='bold', linespacing=1.32)

    draw_box(ax, 3.45, 0.55, 3.85, 1.25, b_d,
             facecolor='#FCE4D6', edgecolor='#C55A11', fontsize=10.8, fontweight='bold', linespacing=1.32)

    # Sum node
    circle = patches.Circle((8.55, 2.82), 0.36, facecolor='#F2F2F2', edgecolor='#111111', lw=1.8, zorder=3)
    ax.add_patch(circle)
    ax.text(8.55, 2.82, '$\\Sigma$', ha='center', va='center', fontsize=17, fontweight='bold', zorder=4)

    # Feedforward
    draw_box(ax, 7.55, 4.22, 2.05, 0.80, b_ff,
             facecolor='#EDEDED', edgecolor='#595959', fontsize=10.6, fontweight='bold', linespacing=1.32)
    draw_arrow(ax, 8.55, 4.20, 8.55, 3.20)

    # Saturation
    draw_box(ax, 9.45, 2.15, 2.05, 1.35, b_sat,
             facecolor='#D9E1F2', edgecolor='#203764', fontsize=10.8, fontweight='bold', linespacing=1.35)

    # Output
    draw_box(ax, 11.88, 2.22, 1.12, 1.20, b_out,
             facecolor='#E2EFDA', edgecolor='#385723', fontsize=10.8, fontweight='bold', linespacing=1.35)

    # Connections
    ax.plot([2.72, 3.08], [2.82, 2.82], color='#111111', lw=1.8)
    ax.plot([3.08, 3.08], [1.18, 4.42], color='#111111', lw=1.8)
    draw_arrow(ax, 3.08, 4.42, 3.43, 4.42)
    draw_arrow(ax, 3.08, 2.82, 3.43, 2.82)
    draw_arrow(ax, 3.08, 1.18, 3.43, 1.18)

    ax.plot([7.32, 7.58], [4.02, 4.02], color='#111111', lw=1.7)
    draw_arrow(ax, 7.58, 4.02, 8.28, 3.09)
    draw_arrow(ax, 7.32, 2.82, 8.17, 2.82)
    ax.plot([7.32, 7.58], [1.18, 1.18], color='#111111', lw=1.7)
    draw_arrow(ax, 7.58, 1.18, 8.28, 2.55)

    draw_arrow(ax, 8.93, 2.82, 9.43, 2.82)
    draw_arrow(ax, 11.52, 2.82, 11.86, 2.82)

    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, fname), dpi=400, bbox_inches='tight', facecolor='white')
    plt.close(fig)


def make_pid_flowchart():
    _draw_pid_flowchart('vn')
    _draw_pid_flowchart('en')


if __name__ == '__main__':
    make_system_architecture()
    make_ekf_flowchart()
    make_pid_flowchart()
    print('Generated all 6 crisp Times New Roman (400 DPI) diagrams successfully!')
