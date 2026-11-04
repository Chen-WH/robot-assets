# robot-assets
A unified robot asset repository, covering robot descriptions, geometric resources and simulation resources

## Franka Emika Panda

- franka_panda: This package contains a simplified robot description of the [Franka Emika Panda](https://www.franka.de/) developed by [Franka Emika](https://www.franka.de/company). It is derived from the [publicly available URDF description](https://github.com/frankaemika/franka_ros/tree/develop/franka_description/robots/panda).
- The robot uses a torque controller (to match the real hardware controller).

## Chin CRB7

- chin_crb7: This package contains a simplified robot description of the Chin CRB7 developed by Chin Robot. It is derived from the URDF description provided by hmbai
- The robot uses a torque controller (to match the real hardware controller).

## UR10

- ur10: This package contains a simplified robot description of the [UR10](https://www.universal-robots.com/products/ur10-robot/) developed by [Universal Robots](https://www.universal-robots.com/). It is derived from the [publicly available URDF description](https://github.com/ros-industrial/universal_robot/tree/noetic-devel/ur_description/urdf).
- The robot uses a position controller (to match the real hardware controller), and the PD parameters are manually specified and not tuned.

## JAKA Zu 12

- jaka_zu12: This package contains a simplified robot description of the [JAKA Zu 12](https://www.jaka.com/en/productDetails/JAKA_Zu_12) developed by [JAKA Robotics](https://www.jaka.com/en/index). It is derived from the [publicly available URDF description](https://github.com/JakaCobot/jaka_robot/tree/main/jaka_robot_v2.2/src/jaka_description/urdf).
- The robot uses a position controller (to match the real hardware controller), and the PD parameters are manually specified and not tuned.

## Robotiq 2F-85

- robotiq_2f85: This package contains a simplified robot description (MJCF) of the [Robotiq 85mm 2-Finger Adaptive Gripper](https://robotiq.com/products/2f85-140-adaptive-robot-gripper) developed by [Robotiq](https://robotiq.com/). It is derived from the [publicly available URDF description](https://github.com/ros-industrial/robotiq/tree/kinetic-devel/robotiq_2f_85_gripper_visualization).

## Wuji Hand

- wuji_hand: Left- and right-hand URDF and MJCF assets for the 20-DoF [Wuji Hand](https://github.com/wuji-technology/wuji-description), with repository-relative mesh paths.

## Sharpa Wave

- sharpa_wave: Left- and right-hand URDF and MJCF assets for the 22-DoF [Sharpa Wave](https://github.com/sharpa-robotics/sharpa-urdf-usd-xml), including bare-hand, flange, and wrist variants.

## Stanford TidyBot

- stanford_tidybot: This package contains a Stanford TidyBot-style mobile manipulator description with MJCF assets from MuJoCo Menagerie and a lightweight URDF for TetraPGA/GA-OCP. The URDF uses a 3-DoF planar mobile base represented by serial x, y, and yaw joints, followed by a 7-DoF Kinova Gen3 arm.

## Intel RealSense D435i

- realsense_d435i: This package contains a simplified robot description (MJCF) of the [Realsense D435i](https://www.intelrealsense.com/depth-camera-d435i/) camera developed by Intel. It is derived from the [publicly available URDF description](https://github.com/IntelRealSense/realsense-ros/blob/ros2-development/realsense2_description/urdf/_d435i.urdf.xacro) with modifications by [Binit Shah](https://www.linkedin.com/in/binit-shah) to include colors.

## Azure Kinect DK

- kinect_dk: This package contains a simplified robot description (MJCF) of the [Azure Kinect DK](https://azure.microsoft.com/zh-cn/products/kinect-dk) camera developed by Microsoft. It is derived from the [publicly available URDF description](https://github.com/microsoft/Azure_Kinect_ROS_Driver/blob/melodic/urdf/azure_kinect.urdf.xacro).

## Reorientation Objects

- reorientation_cube: Cube MJCF and tag36h11 print/physical-layout assets for 50, 60, and 70 mm pine cubes.
- reorientation_cylinder: 60 mm diameter by 100 mm cylinder (118.65 g) MJCF and proposed top/bottom tag36h11 assets.

## Tabletop Cardboard

- [tabletop_cardboard](tabletop_cardboard/README.zh-CN.md): 300 x 600 mm and 400 x 800 mm cardboard AprilTag print assets for explicit-contact tabletop experiments; tag36h11 IDs 100-107, 80 mm black square / 100 mm full label, A4 PDF, SVG/PNG, and planned corner layouts.
