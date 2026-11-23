# Điều khiển Robot Di động trong Môi trường có Nhiễu và Bất định (Chủ đề 4)

**Học phần:** Kỹ thuật Robot (Robotics Engineering)  
**Nhóm sinh viên thực hiện:** **Huỳnh Minh Thuận** (`106220236`) & **Trần Viết Thắng** — Lớp: `22KTMT1` (Khoa Kỹ thuật Máy tính & Điện tử / ĐH Bách Khoa - ĐH Đà Nẵng)  
**Phương pháp đề xuất:** **Extended Kalman Filter (EKF) + Bộ điều khiển PID (Filtered D + Anti-windup)**  
**Đề tài ứng dụng:** *Nghiên cứu và Thiết kế Hệ thống Điều khiển Bám Quỹ đạo cho Robot Di động Vi sai 2 Bánh (AGV) trong Nhà xưởng dưới Tác động của Nhiễu Cảm biến, Nhiễu Gai Đột biến, Trôi Encoder và Trượt Bánh.*  
**Repository GitHub:** https://github.com/HuynhMinhThuan1310/robot-22ktmt1

---

> [!IMPORTANT]
> **Dành cho Antigravity AI / Phiên làm việc mới (AI Agent Handoff Notice):**  
> Tài liệu `README.md` này được biên soạn chi tiết làm **Single Source of Truth (SSOT)** để bất kỳ phiên **Antigravity** nào trên máy khác khi clone repository này về đều nắm bắt được **100% bối cảnh học phần, mô hình toán học, thông số code MATLAB/Simulink, kịch bản mô phỏng, bảng số liệu kết quả, cấu trúc báo cáo cuối kỳ (5 chương) và lịch sử Git** mà không cần đọc lại toàn bộ lịch sử hội thoại cũ. Xem chi tiết tại **[Mục 9: Hướng dẫn Bàn giao Context cho Antigravity Khác](#-9-ai--antigravity-handoff-guide-dành-cho-antigravity-ở-máy-khác)**.

---

## 1. Yêu cầu Phần mềm & Phụ thuộc (Dependencies)

- **Nền tảng chính:** MATLAB **R2024a** (tương thích hoàn toàn với MATLAB R2021b trở lên).
- **Toolbox sử dụng:** Chỉ sử dụng **MATLAB & Simulink cơ bản** (**không phụ thuộc toolbox trả phí bên thứ 3** — toàn bộ bộ lọc Standard KF, Extended KF, phép biến đổi hệ tọa độ $\text{SE}(2)$ và bộ điều khiển P / PID đều được lập trình tường minh để dễ dàng kiểm chứng và tái lập trên mọi máy tính).
- **Python (Tùy chọn):** Python 3.x + `matplotlib` nếu muốn chạy lại script `generate_diagrams.py` để xuất 3 sơ đồ khối kiến trúc/lưu đồ thuật toán (đã được xuất sẵn 300 DPI trong `results/`).

---

## 2. Cấu trúc Thư mục & Chức năng Từng File trong Repository

```text
Topic4_RobustMobileRobotControl/
├── run_all_simulations.m                 # [MATLAB Script chính - 900 dòng] Chạy 3 kịch bản, xuất CSV, vẽ Fig 1-5 & Live 2D Animation (Fig 6)
├── build_simulink_model.m                # [MATLAB Script - 280 dòng] Tự động lắp ráp, chạy sim() kiểm chứng & mở sl_robust_mobile_robot.slx (xuất Fig 6 & Fig 7)
├── sl_robust_mobile_robot.slx            # [Simulink Model] Sơ đồ khối Simulink hoàn chỉnh (Kiến trúc EKF + PID + Subsystem Robot vi sai 2 bánh)
├── generate_diagrams.py                  # [Python Script] Vẽ 3 sơ đồ kiến trúc hệ thống & lưu đồ thuật toán chuẩn học thuật (300 DPI)
├── Topic4_RobustMobileRobotControl.prj   # [MATLAB Project] File cấu hình project MATLAB
├── results/                              # [Thư mục Kết quả] Chứa 10 ảnh PNG (300 DPI) và 1 bảng số liệu CSV
│   ├── diagram_1_system_architecture.png # Sơ đồ kiến trúc tổng thể hệ thống điều khiển kín EKF + PID
│   ├── diagram_2_ekf_flowchart.png       # Lưu đồ thuật toán EKF tích hợp kiểm tra ngưỡng đổi mới chống gai đột biến (Innovation Gating)
│   ├── diagram_3_pid_control_loop.png    # Sơ đồ cấu trúc bộ điều khiển PID bám quỹ đạo (Feedforward + P + I Anti-windup + Filtered D)
│   ├── fig1_trajectory_figure8.png       # Đồ thị quỹ đạo XY hình số 8 (Lemniscate) đối sánh 4 mô hình & phóng to vùng trượt bánh + gai nhiễu
│   ├── fig2_tracking_errors.png          # Đồ thị đáp ứng sai số vị trí Euclid ||e_p(t)||, sai số lệch ngang e_y(t) và sai số góc e_theta(t)
│   ├── fig3_control_inputs_and_slip.png  # Đồ thị vận tốc điều khiển v(t), omega(t), sai số ước lượng KF vs EKF và độ trôi Odometry / trượt bánh
│   ├── fig4_lane_change_rvc3.png         # Đồ thị Kịch bản 2: Bám đường thẳng RVC3 (x - 2y + 4 = 0) khi có trượt bánh ngang liên tục
│   ├── fig5_robustness_bar_chart.png     # Biểu đồ cột so sánh RMSE/MAE/Max và đường cong phân tích độ nhạy (Sensitivity 50% -> 200% nhiễu)
│   ├── fig6_simulink_diagram.png         # Ảnh chụp trực tiếp sơ đồ khối Simulink sl_robust_mobile_robot.slx
│   ├── fig7_simulink_verification.png    # Đồ thị kết quả chạy kiểm chứng trực tiếp từ Simulink (RMSE = 0.1419 m)
│   └── simulation_metrics_table.csv      # Bảng dữ liệu định lượng 6 chỉ số đánh giá của 4 mô hình (Scenario 1)
└── README.md                             # Tài liệu tổng quan dự án & hướng dẫn bàn giao Context cho Antigravity
```

### Hướng dẫn Chạy Nhanh trên MATLAB:
1. Mở **MATLAB**, trỏ **Current Folder** về thư mục `Topic4_RobustMobileRobotControl`.
2. Chạy toàn bộ 3 kịch bản mô phỏng, xuất bảng CSV, lưu 5 đồ thị 300 DPI và mở cửa sổ hoạt ảnh 2D (Live 2D AGV Animation):
   ```matlab
   run_all_simulations
   ```
3. Tự động dựng lại mô hình Simulink, chạy kiểm chứng `sim('sl_robust_mobile_robot')` và bật cửa sổ Simulink + Scope:
   ```matlab
   build_simulink_model
   ```

---

## 3. Cơ sở Toán học, Mô hình Động học & 4 Loại Nhiễu Thực tế

### 3.1. Mô hình Động học Robot Vi sai 2 Bánh có Trượt bánh & Quán tính Cơ cấu chấp hành
Đối tượng nghiên cứu là **Robot di động vi sai 2 bánh chủ động (Differential Drive / Unicycle Mobile Robot - AGV)** chuyển động trên mặt phẳng 2D với tư thế $q(t) = [x(t), y(t), \theta(t)]^T \in \text{SE}(2)$:

$$\begin{bmatrix} \dot{x}(t) \\ \dot{y}(t) \\ \dot{\theta}(t) \end{bmatrix} = \begin{bmatrix} \cos\theta(t) & 0 \\ \sin\theta(t) & 0 \\ 0 & 1 \end{bmatrix} \begin{bmatrix} v_{\text{act}}(t) \\ \omega_{\text{act}}(t) \end{bmatrix} + \begin{bmatrix} -\sin\theta(t) \\ \cos\theta(t) \\ 0 \end{bmatrix} v_{y,\text{slip}}(t)$$

- **Quan hệ vận tốc bánh phải ($\omega_R$) và bánh trái ($\omega_L$):**
  $$v_{\text{wheel}} = \frac{r_0}{2}(\omega_R + \omega_L), \qquad \omega_{\text{wheel}} = \frac{r_0}{b_0}(\omega_R - \omega_L)$$
- **Động lực học quán tính cơ cấu chấp hành bậc 1 (Actuator Lag) kết hợp nhiễu trượt dọc $d_v(t)$ và trượt xoay $d_\omega(t)$:**
  $$\tau_v \dot{v}_{\text{act}}(t) + v_{\text{act}}(t) = v_{\text{wheel}}(t) + d_v(t), \qquad \tau_\omega \dot{\omega}_{\text{act}}(t) + \omega_{\text{act}}(t) = \omega_{\text{wheel}}(t) + d_\omega(t)$$

**Bảng thông số vật lý của Robot trong `run_all_simulations.m`:**
- Chu kỳ lấy mẫu: $\Delta t = 0.02\,\text{s}$ (tần số $50\,\text{Hz}$), tổng thời gian mô phỏng $T = 40.0\,\text{s}$ ($N = 2001$ mẫu), cố định `rng(42)`.
- Bán kính bánh xe danh định: $r_0 = 0.08\,\text{m}$.
- Khoảng cách giữa 2 bánh xe (Wheelbase): $b_0 = 0.35\,\text{m}$.
- Hằng số thời gian quán tính động cơ: $\tau_v = 0.10\,\text{s}$, $\tau_\omega = 0.08\,\text{s}$.
- Giới hạn bão hòa cơ cấu chấp hành: $|v_{\text{cmd}}| \le 1.8\,\text{m/s}$, $|\omega_{\text{cmd}}| \le 3.0\,\text{rad/s}$.

### 3.2. Bốn (04) Loại Nhiễu và Bất định Tham gia Mô phỏng Đồng thời
1. **Nhiễu cảm biến Gaussian (Gaussian Sensor Noise):** Nhiễu trắng cộng vào phép đo vị trí toàn cục (UWB/Indoor GPS) và góc hướng (IMU):
   $$\sigma_{xy} = 0.06\,\text{m}, \qquad \sigma_\theta = 2.5^\circ \approx 0.0436\,\text{rad}$$
2. **Nhiễu gai đột biến (Sensor Outliers / Spikes):** Xảy ra tại 4 thời điểm rời rạc $t \in \{7.0, 16.0, 24.0, 33.0\}\,\text{s}$ (mỗi gai kéo dài 3 chu kỳ lấy mẫu $\approx 60\,\text{ms}$) do hiện tượng phản xạ đa đường (multipath) trong nhà xưởng, gây nhảy số đột ngột:
   $$\Delta x_{\text{spike}} = \pm 0.38\,\text{m}, \qquad \Delta y_{\text{spike}} = \mp 0.304\,\text{m}, \qquad \Delta \theta_{\text{spike}} = \pm 14.0^\circ$$
3. **Nhiễu Encoder & Trôi Odometry (Encoder Noise & Systematic Drift):** Cảm biến vận tốc góc 2 bánh chịu nhiễu trắng $\sigma_{\text{enc}} = 0.04\,\text{rad/s}$ kèm sai lệch hệ thống cố định (`enc_bias_R = +0.22 rad/s`, `enc_bias_L = -0.16 rad/s`), khiến phép tích phân Dead-reckoning thuần túy bị trôi lệch hoàn toàn khỏi quỹ đạo thực.
4. **Trượt bánh dọc và ngang (Longitudinal & Lateral Wheel Slip):** Robot đi qua 2 vùng sàn nhà xưởng dính dầu trơn trượt cực đại quanh $t = 12\,\text{s}$ ($t \in [9, 15]\,\text{s}$) và $t = 28\,\text{s}$ ($t \in [25, 31]\,\text{s}$):
   $$\text{slip\_zone}(t) = \exp\left(-\frac{(t-12.0)^2}{2\cdot 2.2^2}\right) + 0.80\exp\left(-\frac{(t-28.0)^2}{2\cdot 2.4^2}\right)$$
   $$d_v(t) = -0.18\,v_{\text{wheel}}(t)\,\text{slip\_zone}(t) - 0.14, \quad v_{y,\text{slip}}(t) = -0.10\,v_{\text{act}}(t)\omega_{\text{act}}(t) - 0.10\,\text{slip\_zone}(t), \quad d_\omega(t) = -0.16\,\text{slip\_zone}(t)\cos(1.1t) - 0.12$$

---

## 4. Kiến trúc Thuật toán Đề xuất (EKF + PID) & 4 Mô hình Đối sánh

![Sơ đồ kiến trúc tổng thể hệ thống](results/diagram_1_system_architecture.png)

### 4.1. Phép biến đổi Sai số sang Hệ tọa độ Thân xe $\{B\}$ (Chương 1 RVC3)
Từ trạng thái tham chiếu $q_r(k) = [x_r(k), y_r(k), \theta_r(k)]^T$ và trạng thái phản hồi $\hat{q}(k) = [\hat{x}(k), \hat{y}(k), \hat{\theta}(k)]^T$, vector sai số trong hệ tọa độ gắn trên thân robot $\{B\}$ được tính bằng phép quay $\mathbf{R}^T(\hat{\theta}) \in \text{SO}(2)$:

$$\begin{bmatrix} e_x(k) \\ e_y(k) \\ e_\theta(k) \end{bmatrix} = \begin{bmatrix} \cos\hat{\theta}(k) & \sin\hat{\theta}(k) & 0 \\ -\sin\hat{\theta}(k) & \cos\hat{\theta}(k) & 0 \\ 0 & 0 & 1 \end{bmatrix} \begin{bmatrix} x_r(k) - \hat{x}(k) \\ y_r(k) - \hat{y}(k) \\ \text{wrapToPi}(\theta_r(k) - \hat{\theta}(k)) \end{bmatrix}$$

### 4.2. Bộ lọc Kalman Mở rộng (EKF) tích hợp Chống Gai Đột biến $3\sigma$ (Chương 4 RVC3)

![Lưu đồ thuật toán EKF](results/diagram_2_ekf_flowchart.png)

- **Bước Dự đoán Phi tuyến (Prediction):** Sử dụng vận tốc Odometry $(v_{\text{odom}}, \omega_{\text{odom}})$ và tuyến tính hóa quanh góc hướng ước lượng tức thời $\hat{\theta}_{k-1}$ bằng ma trận Jacobian $\mathbf{F}_k = \left.\frac{\partial \mathbf{f}}{\partial \mathbf{x}}\right|_{\hat{\mathbf{x}}_{k-1}}$:
  $$\hat{\mathbf{x}}_{k|k-1} = \begin{bmatrix} \hat{x}_{k-1} + \Delta t\,v_{\text{odom}}\cos\hat{\theta}_{k-1} \\ \hat{y}_{k-1} + \Delta t\,v_{\text{odom}}\sin\hat{\theta}_{k-1} \\ \text{wrapToPi}(\hat{\theta}_{k-1} + \Delta t\,\omega_{\text{odom}}) \end{bmatrix}, \qquad \mathbf{F}_k = \begin{bmatrix} 1 & 0 & -\Delta t\,v_{\text{odom}}\sin\hat{\theta}_{k-1} \\ 0 & 1 & \Delta t\,v_{\text{odom}}\cos\hat{\theta}_{k-1} \\ 0 & 0 & 1 \end{bmatrix}$$
  $$\mathbf{P}_{k|k-1} = \mathbf{F}_k \mathbf{P}_{k-1} \mathbf{F}_k^T + \mathbf{Q}, \qquad \mathbf{Q} = \text{diag}(0.0004, 0.0004, 0.0002)$$
- **Bước Kiểm tra Ngưỡng Đổi mới (Innovation Gating) & Cập nhật (Update):**
  $$\tilde{\mathbf{y}}_k = \mathbf{z}_k - \hat{\mathbf{x}}_{k|k-1}, \qquad \mathbf{R}_{\text{adapt}} = \begin{cases} 25.0\,\mathbf{R} & \text{nếu } \|\tilde{\mathbf{y}}_{k,xy}\|_2 > 3\sigma_{xy} \text{ (Phát hiện gai đột biến Outlier)} \\ \mathbf{R} & \text{nếu } \|\tilde{\mathbf{y}}_{k,xy}\|_2 \le 3\sigma_{xy} \text{ (Phép đo bình thường)} \end{cases}$$
  $$\mathbf{K}_k = \mathbf{P}_{k|k-1}(\mathbf{P}_{k|k-1} + \mathbf{R}_{\text{adapt}})^{-1}, \qquad \hat{\mathbf{x}}_k = \hat{\mathbf{x}}_{k|k-1} + \mathbf{K}_k \tilde{\mathbf{y}}_k, \qquad \mathbf{P}_k = (\mathbf{I} - \mathbf{K}_k)\mathbf{P}_{k|k-1}$$

### 4.3. Bộ điều khiển PID Bám Quỹ đạo có Lọc Thông thấp Khâu D & Anti-windup (Chương 3 RVC3)

![Sơ đồ bộ điều khiển PID](results/diagram_3_pid_control_loop.png)

Luật điều khiển kết hợp bù tiến động học (**Feedforward** $v_r\cos e_\theta, \omega_r$) và hồi tiếp **PID** trên cả 3 thành phần sai số $(e_x, e_y, e_\theta)$:
$$v_{\text{raw}}(k) = v_r(k)\cos e_\theta(k) + K_{p,v} e_x(k) + K_{i,v} I_x(k) + K_{d,v} d_{f,x}(k)$$
$$\omega_{\text{raw}}(k) = \omega_r(k) + v_r(k)\Big(K_{p,y} e_y(k) + K_{i,y} I_y(k) + K_{d,y} d_{f,y}(k)\Big) + K_{p,\omega} e_\theta(k) + K_{i,\omega} I_\theta(k) + K_{d,\omega} d_{f,\theta}(k)$$
- **Tích phân có cắt bão hòa (Anti-windup Clamping):** $I_m(k) = \text{sat}_{[-1.2, +1.2]}\big(I_m(k-1) + e_m(k)\Delta t\big)$, $m \in \{x, y, \theta\}$.
- **Đạo hàm qua bộ lọc thông thấp bậc 1 (Filtered Derivative - RVC3 Ch.3 Part 2 Slide 45):**
  $$d_{f,m}(k) = (1 - \alpha_d)d_{f,m}(k-1) + \alpha_d \frac{e_m(k) - e_m(k-1)}{\Delta t}, \qquad \alpha_d = 0.22$$
- **Bộ thông số PID (`KF_PID` và `EKF_PID`):**
  - Nhánh dọc $v$: $K_{p,v} = 2.8, \; K_{i,v} = 2.40, \; K_{d,v} = 0.15$.
  - Nhánh ngang $y$: $K_{p,y} = 5.5, \; K_{i,y} = 2.80, \; K_{d,y} = 0.20$.
  - Nhánh góc $\theta$: $K_{p,\omega} = 3.8, \; K_{i,\omega} = 2.10, \; K_{d,\omega} = 0.18$.

### 4.4. Bảng Tóm tắt 4 Mô hình Đối sánh trong Nghiên cứu

| STT | Mã Mô hình | Cấu trúc Kỹ thuật | Mục đích Đối sánh & Chứng minh Lý thuyết |
| :-: | :--- | :--- | :--- |
| **1** | **`PID_Raw`** *(Chỉ có PID)* | PID nhận trực tiếp cảm biến thô $\mathbf{z}_k$ (không có bộ lọc Kalman) | Chứng minh khi gặp nhiễu Gaussian & gai đột biến, **khâu đạo hàm D khuếch đại nhiễu tần số cao** làm vận tốc góc điều khiển $\omega(t)$ giật dữ dội ($\text{TV}_\omega = 36.11\,\text{rad/s}$). |
| **2** | **`EKF_P`** *(Chỉ có EKF)* | Bộ lọc EKF + Bộ điều khiển tỷ lệ P cơ bản ($K_{p,v}=1.25, K_{p,y}=1.95, K_{p,\theta}=1.65$, thiếu khâu I) | Chứng minh EKF lọc mượt nhiễu cảm biến ($\text{TV}_\omega = 1.41\,\text{rad/s}$), nhưng vì **thiếu khâu tích phân I** nên khi bị **trượt bánh** xe bị sai số xác lập lớn ($\text{RMSE}_p = 0.2159\,\text{m}$). |
| **3** | **`KF_PID`** *(Standard KF + PID)* | Bộ lọc Kalman tuyến tính chuẩn (cố định hướng danh định $\theta_0$, không cập nhật Jacobian $\mathbf{F}_k(\hat{\theta}_k)$) + PID | Chứng minh KF tuyến tính không bắt kịp sự xoay hướng phi tuyến $(\cos\theta, \sin\theta)$ khi robot vào cua liên tục trên đường số 8 và bị kéo lệch bởi gai đột biến. |
| **4** | **`EKF_PID`** *(Extended KF + PID - Đề xuất)* | **Extended Kalman Filter** (tuyến tính hóa Jacobian $\mathbf{F}_k(\hat{\theta}_k)$ + Innovation Gating $3\sigma$) + **PID** (Filtered D + Anti-windup) | **Tốt nhất toàn diện:** Đạt sai số nhỏ nhất trên cả $\text{RMSE}_p$, $\text{MAE}_p$, $\text{Max}\|e_p\|$, $\text{IAE}_p$ và giữ tín hiệu điều khiển mượt mà ($\text{TV}_\omega = 2.87\,\text{rad/s}$). |

---

## 5. Kết quả Đánh giá Định lượng & Hệ thống Đồ thị (3 Kịch bản + Simulink)

### 5.1. Kịch bản 1: Bám Quỹ đạo Hình số 8 (Lemniscate) dưới 4 Loại Nhiễu Đồng thời
- **Phương trình quỹ đạo tham chiếu (Chương 2 RVC3):**
  $$x_r(t) = 3.5\sin\left(\frac{2\pi}{32}t\right), \qquad y_r(t) = 2.2\sin\left(\frac{4\pi}{32}t\right)$$
- **Vị trí xuất phát lệch ban đầu:** $q(0) = [0.40\,\text{m}, \; -0.45\,\text{m}, \; \theta_r(0) - 0.30\,\text{rad}]^T$.
- **Bảng số liệu định lượng** (tính tại trạng thái xác lập $t \ge 3.0\,\text{s}$, trích xuất từ [`results/simulation_metrics_table.csv`](results/simulation_metrics_table.csv)):

| Mô hình Điều khiển & Lọc nhiễu | $\text{RMSE}_p$ [m] | $\text{MAE}_p$ [m] | $\text{Max}\|e_p\|$ [m] | $\text{RMSE}_\theta$ [deg] | $\text{IAE}_p$ [m$\cdot$s] | Độ giật $\text{TV}_\omega$ [rad/s] |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **1. Chỉ có PID (`PID_Raw`)** | `0.1393` | `0.1015` | `0.3998` | `5.2415` | `3.7549` | `36.11` *(Rất giật)* |
| **2. Chỉ có EKF (`EKF_P`)** | `0.2159` | `0.2013` | `0.4526` | `4.3802` | `7.4488` | `1.41` *(Lệch tĩnh)* |
| **3. Standard KF + PID (`KF_PID`)** | `0.1433` | `0.1114` | `0.4143` | `7.0287` | `4.1241` | `3.08` |
| **4. Extended KF + PID (`EKF_PID`)** | **`0.1253`** | **`0.0920`** | **`0.3648`** | `6.8902` | **`3.4049`** | **`2.87`** *(Mượt & Chính xác)* |

**Phân tích kỹ thuật từ bảng số liệu:**
1. **So với Chỉ có PID (`PID_Raw`):** Phương pháp đề xuất **Extended KF + PID** giảm **$92.1\%$ độ giật tín hiệu điều khiển** ($\text{TV}_\omega$ giảm từ `36.11` xuống `2.87 rad/s`), giảm $10.1\%$ $\text{RMSE}_p$ (`0.1393 m` xuống `0.1253 m`) và giảm sai số cực đại $\text{Max}\|e_p\|$ từ `0.3998 m` xuống `0.3648 m`.
2. **So với Chỉ có EKF (`EKF_P`):** Việc bổ sung khâu tích phân **I** của PID giúp giảm **$42.0\%$ sai số $\text{RMSE}_p$** (`0.2159 m` xuống `0.1253 m`) và giảm **$54.3\%$ diện tích sai số tích lũy $\text{IAE}_p$** (`7.4488` xuống `3.4049 m·s`).
3. **So với Standard KF + PID (`KF_PID`):** **Extended KF + PID** giảm **$12.6\%$ sai số $\text{RMSE}_p$** (`0.1433 m` xuống `0.1253 m`) và giảm **$17.4\%$ $\text{MAE}_p$** (`0.1114 m` xuống `0.0920 m`) nhờ cập nhật ma trận Jacobian $\mathbf{F}_k(\hat{\theta}_k)$ tại các khúc cua hình số 8 và loại bỏ gai đột biến bằng ngưỡng $3\sigma$ (sai số ước lượng bộ lọc giảm từ `0.095 m` của Standard KF xuống `0.038 m` của EKF, trong khi cảm biến thô là `0.096 m`).

![Fig 1 - Quỹ đạo Figure-8](results/fig1_trajectory_figure8.png)
![Fig 2 - Sai số bám theo thời gian](results/fig2_tracking_errors.png)
![Fig 3 - Tín hiệu điều khiển và ước lượng EKF](results/fig3_control_inputs_and_slip.png)

### 5.2. Kịch bản 2: Bám Đường thẳng RVC3 (Section 3.1.4) dưới Trượt bánh Ngang Liên tục
- Mô phỏng bài toán bám đường thẳng $x - 2y + 4 = 0$ trong giáo trình Peter Corke (RVC3 Chương 3, Mục 3.1.4).
- Từ thời điểm $t = 8.0\,\text{s}$, robot đi vào mặt sàn nghiêng gây trượt ngang không đổi $v_{y,\text{slip}} = -0.14\,\text{m/s}$.
- **Kết quả:** Mô hình **Chỉ có EKF (`EKF_P`)** (chỉ dùng luật điều khiển P chuẩn của sách RVC3: $\omega = K_d d + K_h e_\theta$) bị **sai số xác lập vĩnh viễn $d(\infty) \approx -0.20\,\text{m}$**, trong khi **Extended KF + PID (`EKF_PID`)** nhờ khâu tích phân **I** tự động bù góc lái và kéo khoảng cách lệch đường thẳng $d(t) \to 0\,\text{m}$.

![Fig 4 - Bám đường thẳng RVC3 có trượt ngang](results/fig4_lane_change_rvc3.png)

### 5.3. Kịch bản 3: Phân tích Độ nhạy (Robustness Sensitivity Analysis 50% $\rightarrow$ 200%)
- Khi nhân hệ số cường độ toàn bộ 4 nguồn nhiễu từ $50\%$ lên $200\%$, đường cong $\text{RMSE}_p$ của **Extended KF + PID (`EKF_PID`)** luôn nằm thấp nhất và có độ dốc thoải nhất, chứng minh tính bền vững (robustness) vượt trội.

![Fig 5 - Biểu đồ cột & Phân tích độ nhạy](results/fig5_robustness_bar_chart.png)

### 5.4. Mô hình Kiểm chứng Trực tiếp trên Simulink (`sl_robust_mobile_robot.slx`)
- Được khởi tạo tự động và kiểm chứng bằng script [`build_simulink_model.m`](build_simulink_model.m) (Solver: `ode4` Runge-Kutta bậc 4, Fixed-step $\Delta t = 0.02\,\text{s}$, StopTime $= 40.0\,\text{s}$).
- Động học Robot được đóng gói gọn thành khối Subsystem **`Differential Drive Robot Model`** (nhận 2 đầu vào $v, \omega$ và xuất vector trạng thái $\mathbf{q}_{\text{true}} = [x, y, \theta]^T$).
- Sử dụng 2 khối **`PID Controller`** chuẩn của Simulink (`PID_Linear_v`: $P=2.5, I=1.35, D=0.12, N=15$; `PID_Angular_w`: $P=3.4, I=1.25, D=0.15, N=15$), khối nhiễu trượt bánh `Wheel_Slip_Disturbance`, khối nhiễu cảm biến `Sensor_Gaussian_Noise` và khối lọc `EKF_State_Estimator`.
- **Kết quả chạy Simulink (`fig7_simulink_verification.png`):** Robot xuất phát lệch tại $(0.40, -0.45)$ nhanh chóng hội tụ vào quỹ đạo hình số 8 với **$\text{RMSE}_p = 0.1419\,\text{m}$** ($t \ge 3\,\text{s}$).

![Fig 6 - Sơ đồ khối Simulink](results/fig6_simulink_diagram.png)
![Fig 7 - Kết quả kiểm chứng trên Simulink](results/fig7_simulink_verification.png)

---

## 6. Minh bạch Học thuật: Phân biệt Phần Kế thừa và Phần Tự thực hiện

| Hạng mục | Nội dung Kế thừa / Tham khảo | Nội dung Sinh viên Tự thiết kế & Mở rộng |
| :--- | :--- | :--- |
| **Mô hình Robot** | Phương trình động học xe vi sai 2 bánh từ tài liệu MathWorks [1], [2] và giáo trình RVC3 Chương 3 [5]. | Bổ sung quán tính cơ cấu chấp hành bậc 1 ($\tau_v, \tau_\omega$) và mô hình hóa đồng thời trượt dọc $d_v(t)$, trượt xoay $d_\omega(t)$ và trượt ngang $v_{y,\text{slip}}(t)$. |
| **Bộ lọc Kalman** | Lý thuyết nền tảng Kalman Filter và EKF từ MathWorks [3], PythonRobotics [4], RVC3 Chương 4 [5] và Alex Becker [6]. | Lập trình đối sánh trực tiếp **Standard Linear KF** và **Extended KF** (tích hợp kiểm tra ngưỡng đổi mới $3\sigma$ Innovation Gating chống gai đột biến Outliers) hợp nhất Encoder bị trôi với cảm biến vị trí/IMU. |
| **Bộ điều khiển PID** | Nguyên lý P, PI, PD, PID và lọc thông thấp khâu D từ bài giảng RVC3 Chương 3 Part 2 [5]. | Thiết kế bộ điều khiển PID bám quỹ đạo đa biến trong hệ tọa độ thân xe $\{B\}$ kết hợp bù tiến (Feedforward), lọc thông thấp đạo hàm (Filtered D, $\alpha_d=0.22$) và chống bão hòa tích phân (Anti-windup). |
| **Thực nghiệm & Kiểm chứng** | Bài toán bám đường thẳng RVC3 Section 3.1.4 [5]. | Xây dựng 3 kịch bản kiểm chứng (Figure-8 dưới 4 loại nhiễu, Bám đường thẳng có trượt ngang, Phân tích độ nhạy 50%–200%), tự động dựng sơ đồ khối Simulink `sl_robust_mobile_robot.slx` và hoạt ảnh 2D trực quan. |

---

## 7. Tài liệu Tham khảo (Chuẩn IEEE)

- **[1]** MathWorks, *"Path Following for a Differential Drive Robot,"* MATLAB Documentation. [Online]. Available: https://www.mathworks.com/help/robotics/examples/path-following-for-a-differential-drive-robot.html. Accessed: 18-Nov-2026.
- **[2]** MathWorks, *"differentialDriveKinematics - Differential-drive vehicle kinematic model,"* MATLAB Documentation. [Online]. Available: https://www.mathworks.com/help/robotics/ref/differentialdrivekinematics.html. Accessed: 18-Nov-2026.
- **[3]** MathWorks, *"Localization Algorithms in Navigation Toolbox,"* MATLAB Documentation. [Online]. Available: https://www.mathworks.com/help/nav/localization-algorithms.html. Accessed: 18-Nov-2026.
- **[4]** A. Sakai et al., *"PythonRobotics: Extended Kalman Filter Localization,"* GitHub repository. [Online]. Available: https://github.com/AtsushiSakai/PythonRobotics/blob/master/Localization/extended_kalman_filter/extended_kalman_filter.py. Accessed: 18-Nov-2026.
- **[5]** P. Corke, *Robotics, Vision and Control: Fundamental Algorithms in MATLAB*, 3rd ed. Cham, Switzerland: Springer, 2023.
- **[6]** A. Becker, *Kalman Filter from the Ground Up*, 2023.

---

## 🤖 9. AI / Antigravity Handoff Guide (Dành cho Antigravity ở Máy Khác)

Nếu bạn là một **Antigravity AI Agent** trên máy tính khác đang đọc repository này để hỗ trợ người dùng viết tiếp báo cáo, chỉnh sửa slide thuyết trình, hoặc tinh chỉnh mô phỏng MATLAB/Simulink, dưới đây là toàn bộ thông tin nội bộ bạn cần biết:

### 9.1. Ánh xạ Dự án với Slide Bài giảng Học phần Kỹ thuật Robot
Toàn bộ đồ án này được thiết kế bám sát 4 chương slide bài giảng trên lớp (dựa theo giáo trình *Robotics, Vision and Control 3rd Edition - RVC3* của Peter Corke và *Kalman Filter from the Ground Up* của Alex Becker):
1. **Chapter 1 (`Representing position and orientation`):** Phép biểu diễn tư thế 2D $\xi \in \text{SE}(2)$, ma trận quay $\mathbf{R}(\theta) \in \text{SO}(2)$ dùng để chuyển sai số bám quỹ đạo từ hệ quy chiếu toàn cục $\{0\}$ về hệ quy chiếu thân xe $\{B\}$ (dòng 235–251 trong `run_all_simulations.m`).
2. **Chapter 2 (`Time and Motion`):** Quy hoạch quỹ đạo tham chiếu mượt theo thời gian $x_r(t), y_r(t), \dot{x}_r(t), \dot{y}_r(t), \ddot{x}_r(t), \ddot{y}_r(t)$ và tính vận tốc tham chiếu $v_r(t), \omega_r(t)$ (hàm `generate_reference_trajectory`, dòng 159–170 trong `run_all_simulations.m`).
3. **Chapter 3 Part 1 & Part 2 (`Mobile Robots & Control` + `PID Control`):**
   - *Part 1:* Động học xe di động phi holonomic (Differential Drive / Unicycle) và bài toán bám đường thẳng *Section 3.1.4 Driving Along a Line* $x - 2y + 4 = 0$ (hàm `simulate_rvc3_line_following`, dòng 464–530).
   - *Part 2:* Lý thuyết điều khiển P, PI, PD, PID, hiện tượng khâu D khuếch đại nhiễu tần số cao cần bộ lọc thông thấp đạo hàm (Filtered Derivative), và tác dụng của khâu I trong việc triệt tiêu sai số xác lập do nhiễu tải/trượt bánh (dòng 257–320).
4. **Chapter 4 Part 1 (`Localization & Mapping - Kalman Filter & EKF`):** So sánh trực tiếp giữa **Multivariate Linear Kalman Filter (`KF_PID`)** và **Extended Kalman Filter (`EKF_PID`)** sử dụng ma trận Jacobian $\mathbf{F}_k = \frac{\partial \mathbf{f}}{\partial \mathbf{x}}$ để hợp nhất dữ liệu Odometry bị trôi (Encoder drift) với cảm biến vị trí/góc hướng có nhiễu Gaussian và gai đột biến (dòng 370–429).

### 9.2. Cấu trúc Chuẩn của Báo cáo Cuối kỳ (Theo File Hướng dẫn & Rubric Đánh giá của Học phần)
Nếu người dùng yêu cầu chỉnh sửa hoặc xuất lại báo cáo Word (`.docx`) hay làm slide thuyết trình, hãy tuân thủ đúng **Cấu trúc 5 Chương** theo quy định của giảng viên:
- **Chương 1. GIỚI THIỆU (2–3 trang):** 1.1. Giới thiệu chủ đề & bối cảnh AGV trong nhà xưởng; 1.2. Mục tiêu chung & cụ thể; 1.3. Phạm vi thực hiện; 1.4. Cấu trúc báo cáo.
- **Chương 2. CƠ SỞ LÝ THUYẾT (4–6 trang):** 2.1. Tổng quan vấn đề; 2.2. Động học Robot vi sai 2 bánh & 4 loại nhiễu thực tế; 2.3. Lý thuyết điều khiển PID (Filtered D, Anti-windup) & Bộ lọc Kalman (Standard KF vs. EKF).
- **Chương 3. NỘI DUNG NGHIÊN CỨU VÀ THIẾT KẾ HỆ THỐNG (5–8 trang):** 3.1. Phát biểu bài toán, giả thiết, ràng buộc & 6 chỉ số đánh giá ($\text{RMSE}_p, \text{MAE}_p, \text{Max}\|e_p\|, \text{RMSE}_\theta, \text{IAE}_p, \text{TV}_\omega$); 3.2. Phương pháp tiếp cận & sơ đồ kiến trúc `diagram_1_system_architecture.png`; 3.3. Thiết kế chi tiết thuật toán EKF (`diagram_2_ekf_flowchart.png`) và PID (`diagram_3_pid_control_loop.png`); 3.4. Công cụ, bảng thông số & sơ đồ khối Simulink (`fig6_simulink_diagram.png`).
- **Chương 4. KẾT QUẢ VÀ THẢO LUẬN (4–6 trang):** 4.1. Kết quả Kịch bản 1 (`fig1`, `fig2`, `fig3` + Bảng CSV); 4.2. Kết quả Kịch bản 2 (`fig4`) & Kịch bản 3 (`fig5`); 4.3. Kết quả kiểm chứng trên Simulink (`fig7`); 4.4. Thảo luận ưu/nhược điểm và giới hạn thực tế.
- **Chương 5. KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN (1–2 trang):** 5.1. Kết luận định lượng; 5.2. Hướng phát triển (triển khai HIL/ROS 2, Adaptive EKF, MPC).
- **TÀI LIỆU THAM KHẢO & PHỤ LỤC:** Danh mục 6 tài liệu chuẩn IEEE + Bảng phân biệt rõ phần kế thừa/tự thực hiện + Ghi nhận minh bạch sử dụng AI.

### 9.3. Mẹo Khôi phục Script Tạo Báo cáo Word (`.docx`) từ Lịch sử Git (Nếu Cần)
Trong commit `66a6f8d`, các file báo cáo Word (`.docx`) và script sinh báo cáo tự động bằng Python (`generate_report_docx.py` cho bản Tiếng Việt và `generate_report_docx_en.py` cho bản Tiếng Anh) đã được dọn khỏi nhánh `main` để giữ repository chỉ chứa mã nguồn mô phỏng sạch.  
👉 **Nếu người dùng yêu cầu lấy lại hoặc chỉnh sửa file báo cáo Word (`.docx`) trên máy mới**, Antigravity chỉ cần chạy lệnh Git sau để khôi phục ngay lập tức từ commit `f378477`:
```bash
git checkout f378477 -- generate_report_docx.py generate_report_docx_en.py
python generate_report_docx.py
python generate_report_docx_en.py
```
*(Lệnh trên sẽ khôi phục đầy đủ script tạo báo cáo Word 5 chương chuẩn định dạng Times New Roman, công thức toán STIX 350 DPI và nhúng toàn bộ 10 hình ảnh trong `results/`).*
