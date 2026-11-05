# 2026-11-05 真机视觉标定：PIP–DIP、侧摆、拇指 CMR

本文汇总 2026-11-05 在实验台左手 DexHand 021 上，用大恒 MER2-301 相机和动捕靶球完成的独立测量。各项结论，以及项目中受影响的代码位置，都列在下面。**代码、MJCF/URDF、论文都还没有按这些结论修改**，改动范围待用户决定。

- 采集与分析代码：[`experiments/wp1_sparse_calibration/hardware_pipdip/`](../../experiments/wp1_sparse_calibration/hardware_pipdip/README.md)，其中包括相机朝向标定 `daheng_extrinsic/`
- 拟合结果与逐点数据：[`results/wp1_hardware_vision_v1/`](../../results/wp1_hardware_vision_v1/README.md)
- 原始数据（不进 git）：`hardware_runs/{pipdip_vision_v1,pipdip_vision_middle_v1,splay_vision_v1,cmr_vision_v1,daheng_extrinsic_20261105}/`

## 1. 测量方法

- 每个指节贴一个直径 8 mm 的动捕球。用亚像素圆拟合求球心，静止时单帧抖动为 0.02–0.08 px。每个点用视觉判断稳定后再采 10 帧。
- 相机朝向：UR 只做纯平移，由靶球轨迹的消失点定出 R_cam_base，精度约 0.05°，不需要 tag。PIP 实验时，屈曲面相对像面倾斜 2.44°；侧摆实验时为 2.3°。由此带来的角度误差约为 α²/4，即约 0.03°。
- 拇指 CMR：CMR 轴与光轴约成 30°，图像点按严格透视反投影到垂直于该轴的平面上，再拟合圆求转角。转轴初值取自模型，经圆拟合精修，与模型相差 2.1°。

## 2. 结论

### 2.1 PIP→DIP：当前资产的方向反了

- SDK 的 `*_dip` 读数就是 PIP 转角：视觉 PIP 对 SDK 的斜率，食指 0.998、中指 0.991，残差 0.3–0.4°。
- 被动 DIP 是 PIP 的上凸函数，DIP ≥ PIP：局部斜率从低角度的约 1.3 降到 50–70° 的约 0.74。
- 厂商 CSV 读法：**leader 列是 PIP，follower 列是 DIP**（用户已把源文件表头改为 `Y=PIP, X=DIP`）。项目原先把它读成 DIP(PIP) 的反函数，与实测相差 RMS 9.0° / 9.6°，最大 13°。robot-assets 里 MJCF 用的多项式与实测相差 RMS 12.2° / 12.6°，最大 16.6°。
- 按修正后的读法，厂商曲线在 PIP 50° 以内与实测相差 1–2°；超过 55° 后，实测 DIP 比厂商曲线低 2–5°。食指和中指在 55–65° 处相差约 2°。
- 7 点稀疏拟合，其余 87 点留出检验（实机数据，即论文的标定协议）：

| | Freudenstein | 四次多项式 | Bernstein-5 |
|---|---|---|---|
| 食指 | 0.52° | 0.50° | 0.45° |
| 中指 | 0.27° | 0.23° | 0.25° |

  误差下限由往返迟滞决定：全部点拟合四次多项式的残差为 0.44° / 0.20°。
- DIP 的绝对零位**沿用厂商零位**。2026-09-15 用量角器测得零位姿态下 DIP 为 −10°，这个零位约定问题尚未解决。

### 2.2 侧摆：SDK `ff_spr` 不是食指侧摆角

- 测量了水平姿态（重力落在侧摆平面内）和手指朝下 70°（重力力矩降为 0.34 倍）两种情况。SDK 0–30° 全程可达，没有碰到机械限位。上行时 SDK 约 2.4–2.8° 以下是空程；手指朝下时，下行能回到静止位。
- 斜率：**食指 / SDK 0.50，小指 / SDK 0.94**（外推到零重力约 0.99），无名指 / 食指 0.99（零重力外推约 1.0），小指 / 食指 1.87（二次曲线，残差 0.17°）。小指（食指）关系与厂商曲线相差 RMS 0.22°，与 MJCF 现用多项式相差 RMS 0.72°。
- 论文 Fig. 5 中，外展模块唯一的角度传感器画在小指一侧，与"SDK 读数约等于小指侧摆角"一致。但空程段里，SDK 读数会跳 ±1° 而手指不动，所以传感器不在手指关节上，而在驱动侧（连杆间隙之前）。
- 迟滞：食指 0.7–0.85°，无名指约 1.3°，小指 1.6–1.9°，不随重力变化，说明来自驱动间隙。
- 水平姿态下，无名指被重力压低约 6%，小指与食指的比值几乎不受重力影响。

### 2.3 拇指 CMR（`th_rot`）

- 实测转角对 SDK 读数的斜率为 1.001，比例准确。
- 存在可重复的约 ±1° 非线性（3 轮形状一致，40–50° 之间有约 −1.4° 的台阶）。用上行、下行两张残差查找表修正后，留一轮交叉检验的误差 RMS 从 0.60° 降到 0.23°。
- 迟滞：3–40° 时 ≤0.4°，50–80° 时 1.1–2.4°。
- MCP 和 PIP 都为 0 时，SDK 约 106° 拇指就停住了（URDF 上限 126°）。
- robot-assets 中 `th_rot` 的 "slope 1.07 / offset −7.6°" 是指令与反馈之间的比较，不是关节真实转角。

### 2.4 实验中发现的执行器行为

- 指令低于机械静止角时，PID 积分饱和，手指会先不动、再以 50–64°/s 冲出去（PIP 实验 pilot_001/002）。之后各实验的最低设定点都放在静止角之上。
- 起步死区：PIP 和 CMR 约 1.2°，侧摆约 2.5°。
- 经用户批准，以下设置只在对应实验中生效：rf/lf 跟踪限 8°（PIP 实验让三指弯曲作背景）；`ff_spr` 跟踪限 4°、电流 40 mA（侧摆）；`th_rot` 跟踪限 3°（CMR）。

## 3. 受影响的位置（未修改）

| 位置 | 用法 | 影响 |
|---|---|---|
| `experiments/wp6_tabletop/models.py:34–57` | `calibration_samples` 把 `pip_from_dip_*` 的两列对调，当作 DIP(PIP) | 方向反了；桌面、侧推、抓取、离线对照（wp2/wp3）的 proposed / affine 及仿真参考都由它派生 |
| `experiments/wp5_simulation_ik/scripts/run_wp5_retargeting.py:318,344` | `pip_from_dip_excel__constrained_bernstein5` | 同上 |
| `experiments/representation_controls/fits.py:21`、`experiments/contact_response/scripts/analyze_response.py:44` | `pip_from_dip_excel` 的 7 点样本 | 同上 |
| robot-assets `dexrobot_021` 的 MJCF 多项式 `q4(q3)` 和 URDF mimic | DIP < PIP | 与实测差约 12°（RMS）；armhand-mjlab 等项目也在用 |
| `experiments/wp7_hardware_validation/official_sdk_convention.py:20` | `ff_spr` = (2_1, 4_1, 5_1) 三者的均值；`*_dip` = PIP 与 DIP 的均值 | 与实测不符（SDK `*_dip` = PIP，`ff_spr` ≈ 小指） |
| `experiments/wp7_hardware_validation/scripts/plan_grasp_approach.py:280` | `ff_spr` → `l_f_joint2_1`，1:1 | 食指侧摆实际只有 SDK 读数的约 0.5 倍，模型中的侧摆被放大约 2 倍 |
| `experiments/wp5_simulation_ik/scripts/run_wp5_retargeting.py:42` | `ff_spr` → `f_joint2_1` | 同上 |
| `experiments/wp7_hardware_validation/grip/{solve_tripod,solve_box_pinch}.py` | 不求解 `ff_spr`，固定在已接受的指令值 | 侧摆本身不受影响，但模型里的食指、无名指、小指位置会偏 |
| WP1 清单 `manifests/dexrobot021_vendor_curves_v1.manifest.json`、`processed/dexrobot021_vendor_curves_v1.csv` | 记录的是旧哈希和旧列名 | 用户已修改源文件，需要重新生成 |

## 4. 建议的后续工作（待用户决定）

1. 用实测拟合（`results/wp1_hardware_vision_v1/fits.json`）替换 PIP→DIP 映射：逐指拟合，并说明迟滞和 DIP 零位约定。
2. 侧摆：硬件接口里用 SDK→食指的标定曲线（分上行和下行、扣除空程），替换现在的 1:1 映射；MJCF 中小指（食指）的联动可以保留。
3. 拇指 CMR：考虑在指令或反馈接口中加入查找表修正。
4. 重新评估受影响的真机实验（侧推、抓取）和论文中的相关图表。
