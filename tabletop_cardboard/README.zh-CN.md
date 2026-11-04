# 桌面 explicit-contact 瓦楞纸 AprilTag

两种纸板统一使用 **tag36h11，黑色外框边长 80 mm，含白边整张 100×100 mm**。
每侧白边 10 mm。检测器的 `tag_size` 填 **0.08 m**，打印后用实测黑框边长替换名义值。
黑框尺寸定义见 [AprilTag 官方说明](https://github.com/AprilRobotics/apriltag#pose-estimation)。

此尺寸依据当前约 0.6–0.9 m 工作距离和外部 D435 彩色内参 fx≈609 px 选择：
正视时黑框约占 54–81 px；45° 倾斜时缩短方向约 38–57 px。这是几何估算，不是实测识别率。
沿用现有 tag36h11 字典和腕部标签的 80 mm 尺度，四角布置可增加位姿估计的空间跨度，
并允许手遮挡部分标签。实验时尽量让至少两个间隔较远的标签持续可见。

## 打印和贴装

- 打印文件：[四页 A4 PDF](apriltag/generated/cardboard_tag36h11_tag80mm_A4.pdf)，每页两张。
- 单张标签另有矢量 SVG 和 1000×1000 PNG（254 dpi）。优先打印 PDF。
- 选择“实际大小 / 100%”，关闭适合页面、缩小超大页面。打印后核对页脚 100 mm 标尺及黑框边长 80 mm。
- 每张标签外沿已加完整黑色细线（0.2 mm），沿最外圈黑线裁切，保留 100×100 mm 标签和内部白边；不要沿 80 mm 识别黑框裁切。
- 使用哑光纸，平整薄贴在上表面，避免翘边、皱折和反光覆膜。
- 标签不要覆盖手指接触或滑动路径；否则接触材料变成标签纸，会改变本实验的摩擦条件。
- 每个 ID 在同一画面只出现一次。备用打印件不放在相机视野内。

| 纸板 | 长边 X × 短边 Y | 左上 / 右上 / 右下 / 左下 ID | 标签中心 (X,Y)，mm |
|---|---|---|---|
| cardboard30x60 | 600×300 mm | 100 / 101 / 102 / 103 | (-250,+100), (+250,+100), (+250,-100), (-250,-100) |
| cardboard40x80 | 800×400 mm | 104 / 105 / 106 / 107 | (-350,+150), (+350,+150), (+350,-150), (-350,-150) |

坐标原点是**贴标上表面的中心**，不是纸板厚度方向的几何中心；+X 沿长边向右，+Y 沿短边向上，+Z 离开纸面。
标签贴在四角，白色标签外沿与纸板相邻两边**齐平（间隙 0）**；全部标签按 PDF 原方向贴，图案上边朝 +Y。
示意图：[30×60 cm](apriltag/generated/cardboard30x60_layout.svg)、[40×80 cm](apriltag/generated/cardboard40x80_layout.svg)。
示意图用于定位，单张标签打印应使用 A4 PDF。

ID 100–107 与本仓库的方块 0–5、圆柱 6–7、腕部 10、方块多标签 20–73、现有标定板 0–34 分开。
用户 2026-10-14 告知：标签已按四角齐平贴装（未逐张实测位置）；表中为名义中心，贴装偏差待测。

## 位姿配置

[cardboard_tag_layout.yaml](apriltag/generated/cardboard_tag_layout.yaml) 保存两块纸板的名义尺寸、编号、标签中心和 `T_board_tag_nominal`。
AprilTag 检测器标签坐标的 x 向图案右、y 向图案下、z 指向纸面内；因此图案按上面方向贴装时，
相对于纸板坐标的名义旋转为 `diag(1,-1,-1)`。

生成的配置是 `attached_flush_not_measured`。`T_board_tag_measured`、实际纸板尺寸和实测黑框边长留空；测量后填写，不能把名义值直接标为实测。
名义标签原点在纸板顶面，忽略标签纸厚；需要更高精度时计入实测纸厚。
多标签融合还假定这片区域近似平面刚体；若瓦楞纸明显弯曲，标签间不一致可能来自变形。

## 重新生成与检查

在 robot-assets 根目录执行：

```bash
/home/chenwh/anaconda3/envs/mjlab/bin/python \
  tabletop_cardboard/apriltag/generate_cardboard_apriltags.py
```

依赖：NumPy、OpenCV aruco、Pillow、ReportLab、PyYAML、pupil_apriltags，以及 `pdftoppm`。
生成器沿用本仓库官方朝向约定（OpenCV 图案旋转 180°），逐一验证八个标签的 ID、零纠错解码及朝向；
再将最终 PDF 以 150 dpi 栅格化，复核四页所有标签及约 80 mm 的黑框尺寸。
结果保存在 [validation.json](apriltag/generated/validation.json)。这些检查验证数字文件，不替代打印后的尺量和相机检查。
