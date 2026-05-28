# bngu-vision-recruitment

这是一个关于视觉考核的个人仓库，基于python实现

## 📋 目录

- [环境配置]
- [实验一：颜色分割]
- [实验二：多边形检测]
- [实验三：Tag识别与位姿解算]
- [AI辅助开发记录]

---

## 环境配置

### 系统环境

| 项目       | 配置                        |
|:-------- |:------------------------- |
| 操作系统     | Ubuntu 22.04 (虚拟机)        |
| 虚拟机软件    | VMware Workstation 17 Pro |
| IDE      | VS Code / PyCharm         |
| Python版本 | 3.11                      |
| 核心库      | opencv-python, numpy      |

环境验证截图
IDE运行视觉程序：<img width="1132" height="479" alt="Snipaste_2026-05-28_21-15-32" src="https://github.com/user-attachments/assets/05a6a788-e418-4cc2-b3a9-d6f3a60f9d21" />

虚拟机Ubuntu系统开启：<img width="751" height="479" alt="Snipaste_2026-05-28_21-04-57" src="https://github.com/user-attachments/assets/35062277-c673-479c-af76-620cd5f927f9" />



##实验一：颜色分割

###实验目标
使用OpenCV的HSV颜色空间，从图像中提取指定颜色的区域，并输出分割结果。

###代码实现
位于仓库中的Color segmentation experiment文件夹中

注意！！！其中bed_pic.png与color split.py文件均需放在程序运行目录

###运行结果
|上：原图 下：分割结果

<img width="641" height="466" alt="bed_pic" src="https://github.com/user-attachments/assets/89adda61-a416-4f14-add4-f3cf0b2ce559" />  

<img width="641" height="466" alt="颜色分割" src="https://github.com/user-attachments/assets/a4c9ff39-8d5a-45d8-8229-eb8dc6588e75" />

##实验二：多边形检测

###实验目标
对图像中的多边形目标进行检测，绘制最小外接矩形和拟合多边形。

###代码实现
位于仓库中的Polygon detection experiment文件夹中

注意！！！其中image.png与contour.py文件均需放在程序运行目录

###运行结果

|上：原图 下：最小外接矩形
<img width="756" height="636" alt="image" src="https://github.com/user-attachments/assets/193167ed-bd24-45d0-b4cd-88e4275c10ee" />

<img width="756" height="636" alt="框选" src="https://github.com/user-attachments/assets/53cb84b3-e095-4b77-a728-bc680f8c03be" />

##实验三：Tag识别与位姿解算

###实验目标
对摄像头进行标定，获取相机内参和畸变系数
识别目标物体的四个角点（使用红色矩形Tag）
使用solvePnP解算物体三维位姿
在图像上绘制3D坐标轴

###代码实现
位于仓库中的Tag recognition文件夹中

###运行结果

<img width="960" height="540" alt="Tag识别" src="https://github.com/user-attachments/assets/2bfc8416-476f-474b-92eb-2e598ad0a25c" />
