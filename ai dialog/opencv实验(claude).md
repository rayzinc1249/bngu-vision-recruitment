> From: https://claude.ai/chat/c4e7bea4-a21a-43c8-bb18-62952c4dcd48

# you asked

message time: 2026-05-22 09:13:43

OpenCV颜色分割

[图片]
颜色空间
颜色空间也称彩色模型（又称彩色空间或彩色系统）它的用途是在某些标准下用通常可接受的方式对彩色加以说明。计算机中常用的颜色空间为RGB颜色空间和HSV颜色空间
https://baike.baidu.com/item/%E9%A2%9C%E8%89%B2%E7%A9%BA%E9%97%B4
这是百度百科中的一个描述，比较抽象。用通俗的语言来说，颜色空间就是给每一个颜色设定了一个坐标，比如白色在RGB颜色空间中可以描述为(100%, 100%, 100%)，黑色可以描述为(0, 0, 0)，正红色为(100%, 0, 0)。
RGB颜色空间
[图片]
RGB颜色空间是面向硬件的颜色空间。
实际上图像传感器上的每个单元只能分辨亮度的强弱，并不能分辨色相（红色蓝色还是绿色）。为了让相机可以拍出彩色图片，就需要分别测量三原色的光照强度。1974年Bryce Bayer提出著名的Bayer阵列，其方法是将传感器单元四个为一组，其中两个采用绿色滤光片，另外两个分别采用红色和蓝色滤光片，如下图。
[图片]
这样就可以测量出图像上不同颜色的强度分布情况，通过插值算法（通过周围的像素估计没有直接测量的像素测量值），将其他区域的颜色补上，就可以得到每个像素单元的RGB光强度值了。绿色单元数量是2倍是因为人类的视力对绿色更为敏感，这样绿色的采样率更高，精度更好。在工程中也有采用其他阵列的情况，例如华为曾经搭载过采用RYYB阵列的传感器，原理上其实区别不大。
HSV颜色空间
[图片]
HSV颜色空间是面向用户的颜色空间。
HSV更符合人类对于色彩的理解，色相、饱和度、亮度。色相决定了颜色本身，饱和度决定了颜色的鲜艳程度，亮度决定了颜色的明亮程度。靖桥喜欢的莫兰迪色系就是属于低饱和度的颜色。
认识图像
图像分类
图像一般分为位图和矢量图。照相机拍出来的图片一般都是位图，其基本单位为像素。通过n个像素构建出整张图片。矢量图用几何关系描述图像，一般用于设计等领域，常见的矢量图如计算机里的文字，它通过矢量图存储，再转换为位图显示。矢量图典型的特征是其不受图像大小的影响，缩放图像不会导致失真。位图中包含的信息是一个定值，因此放大图像不会让图像显示更多的细节。视觉组研究的问题以位图为主
像素
像素是图像的基本单元，每个像素中的信息用于描述这一像素的特性，例如RGB值，HSV值。存储的信息取决于图像的格式，例如深度相机使用的RGBD图像中，就包含红色强度、绿色强度、蓝色强度、距离。
通道数
每个像素需要存储的信息类型决定了图像的通道数（图像是由不同的图层一层一层叠起来的），例如HSV图像为三通道，黑白图像为单通道，RGBD图像为四通道。原理上可以多个通道一起处理，但是一般我们会将多通道图像拆成多个单通道图像处理。
OpenCV的使用
本文采用python对颜色分割案例进行演示。请注意OpenCV因为历史原因，像素数据的存储顺序是BGR而不是RGB。
在python中使用OpenCV需要在程序的开始使用import指令引入OpenCV库。
import cv2
读取图像使用imread函数，这个函数的第一个参数为图像的存储位置，在使用相对路径的情况下，其根目录是程序运行目录，其详细解释见链接
img_bgr = cv2.imread("test.png")
https://docs.opencv.org/4.10.0/d4/da8/group__imgcodecs.html#gab32ee19e22660912565f8140d0f675a8
OpenCV提供了颜色空间转换函数cvtColor
img_hsv = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2HSV)
https://docs.opencv.org/4.10.0/d8/d01/group__imgproc__color__conversions.html#ga397ae87e1288a81d2363b61574eb8cab
此时图像是三通道的。这里使用split函数完成通道分离这一步操作
img_h, img_s, img_v = cv2.split(img_hsv)
https://docs.opencv.org/4.10.0/d2/de8/group__core__array.html#ga8027f9deee1e42716be8039e5863fbd9
现在img_h，img_s，img_v就是三个单通道图像。我们可以针对每个通道构建掩膜（白色区域表示完全通过，黑色区域表示完全遮挡），从而找到我们关注的部分，构建掩膜的方式是选择一定的数值范围。使用inRange函数
mask_h = cv2.inRange(img_h, 20, 30)
https://docs.opencv.org/4.10.0/d2/de8/group__core__array.html#ga48af0ab51e36436c5d04340e036ce981
对于每个通道，我们都可以得到我们关注的部分。这里要注意，通过单个通道就得到我们想分离出的物体，这种情况并不多见，更多的情况是通过多个通道各得到一部分，通过逻辑运算（与或非）得到我们的目标（本质上是集合运算）。所以每个通道只需要等到我们想要的效果就可以了，例如色相通道，背景中与目标同样色相的部分可以通过其他通道滤除，不必纠结于一点点的差异，过于严苛的条件会让程序的适应能力变差，太过相近的颜色不在本方法的讨论范围内。
通过bitwise_and/bitwise_or/bitwise_not可以对图像进行按像素的逻辑运算，这里我们通过bitwise_and对特征进行融合
mask_h_and_s = cv2.bitwise_and(mask_h, mask_s)
mask = cv2.bitwise_and(mask_h_and_s, mask_v)
https://docs.opencv.org/4.10.0/d2/de8/group__core__array.html#ga60b4d04b251ba5eb1392c34425497e14
最后通过掩膜将图像输出出来，imshow用于显示图像，imwrite用于保存图像，waitKey用于等待按键输入防止窗口直接关闭，设置为0表示无限等待直到有按键输入，其返回值为按键值，这里未使用。
img_out = cv2.bitwise_and(img_bgr, img_bgr, mask = mask)
cv2.imshow("img", img_out)
cv2.imwrite("img_out.png", img_out)
cv2.waitKey(0)
https://docs.opencv.org/4.10.0/d7/dfc/group__highgui.html#ga453d42fe4cb60e5723281a89973ee563
https://docs.opencv.org/4.10.0/d4/da8/group__imgcodecs.html#ga8ac397bd09e48851665edbe12aa28f25
https://docs.opencv.org/4.10.0/d7/dfc/group__highgui.html#ga5628525ad33f52eab17feebcfba38bd7
Tips：调试时可以通过某些截图软件方便的查看其各通道值，例如飞书截图，Ctrl+Shift+a
效果图：
[图片]

---

# claude response

收到！这是一个基于OpenCV HSV颜色空间的颜色分割实验。我来帮你复现。

现在生成完整的实验代码文件：

实验复现完成，流程图中的9个步骤对应文档的完整pipeline：

**实验流程说明：**

| 步骤 | 操作 | 说明 |
|------|------|------|
| ① | 读取原始BGR图像 | OpenCV默认BGR顺序 |
| ② ③ ④ | HSV通道分离 | `split()` 拆出 H / S / V |
| ⑤ ⑥ ⑦ | 各通道 `inRange` 构建掩膜 | 白色=通过，黑色=遮挡 |
| ⑧ | `bitwise_and` 三掩膜融合 | 取交集，去除干扰 |
| ⑨ | 应用掩膜输出结果 | 只保留橙色区域 |

**如果要换目标颜色，修改代码顶部的阈值即可：**
```python
H_LOW, H_HIGH = 10, 25    # 色相：橙色
# 红色约 0~10 或 170~179（跨越边界需分两段）
# 绿色约 35~85
# 蓝色约 100~130
# 黄色约 20~35
```

**Tips（来自文档）：** 调试时用飞书截图（Ctrl+Shift+A）可以直接查看鼠标所在像素的HSV值，方便快速确定阈值范围。

---

# you asked

message time: 2026-05-22 09:30:03

原图与处理后的图分别为上面两幅图，对其进行复现

---

# claude response

看到了——原图是Minecraft粉色床（带木腿、枕头），处理后只保留了粉色被子部分。让我分析一下粉色的HSV范围再复现。

复现完成！以下是关键分析结论：

**HSV阈值确定方法：** 直接读取 `img_out.png` 中非黑像素的HSV统计值（这就是目标区域），得到精确参数：

| 通道 | 阈值范围 | 作用 |
|------|---------|------|
| **H（色相）** | 165 ~ 175 | 锁定粉红/品红色系（接近180°） |
| **S（饱和度）** | 80 ~ 255 | 排除灰白色枕头（S < 80） |
| **V（亮度）** | 60 ~ 255 | 排除纯黑背景 |

**三层过滤逻辑：**
- 枕头（灰白） → S极低，被**S掩膜**滤除
- 木腿（棕色） → H ≈ 10~25，不在粉色范围，被**H掩膜**滤除  
- 黑色背景 → V极低，被**V掩膜**滤除

结果图⑧与参考图⑨对比可见，复现的分割效果高度吻合——粉色被子完整保留，枕头、木腿、背景均被正确剔除。

---

# you asked

message time: 2026-05-22 19:52:51

[] contour.py

在不对源代码进行大改动的情况下，使得其只框出四个箭头形LED灯

---

# claude response

看图可知，四个角有L形/箭头形蓝色LED灯。代码已经在用6边形轮廓筛选，我来分析图像确定合适的参数。

精确找到4个！现在写最终代码：

四个角落的箭头形LED灯全部精确框出。

**改动说明（最小改动原则）：**

原代码的问题是面积范围 `600~3000` 配合 `pts==6` 会同时匹配到顶部和底部边缘的LED条（同样是6边形，面积也在范围内）。只做了两处修改：

**① 调整面积范围**（`600~3000` → `900~2500`）
```python
min_area = 900
max_area = 2500
```

**② 在 `if pts_num == 6:` 块内增加质心位置过滤**
```python
M = cv2.moments(contour)
cx = int(M['m10'] / M['m00'])
cy = int(M['m01'] / M['m00'])
near_corner = any(
    ((cx - ox)**2 + (cy - oy)**2)**0.5 < max_dist
    for ox, oy in corners
)
if not near_corner:
    continue
```

逻辑是：预设四个角落参考点（图像宽高各15%/75%处），只保留质心在某个角落参考点 `max_dist`（图像宽25%）范围内的6边形轮廓，顶部边缘的LED条因质心位置偏离四角而被过滤掉。

---

# you asked

message time: 2026-05-23 09:52:07

OpenCV物体位姿解算与solvePnP实战
本节可能需要用到的前置知识：相机成像基础，相机标定与相机内参
在之前的文章中我们已经讲述了相机标定、颜色分割、最小框选和多边形拟合等，相信你在通读后已经具备了一定的视觉基础，是时候让我们来一次真正的视觉任务实践了。
1. OpenCV solvePnP
solvePnP是OpenCV中非常重要的一个函数，在相机标定的一文中我们使用了intrinsicMatrix和distortion常数来重新修正了输入solvePnP中的值，来让不同相机在经过同一个视觉程序也能输出正确的目标物体位姿。
那么为什么通过相机标定并通过solvePnP函数就能得到目标物体位姿呢？这涉及到solvePnP的算法过程。
姿态估计
估计目标机器人的姿态信息，例如 yaw、pitch、roll 等角度，为射击提供更精准的瞄准依据。常用的姿态估计算法包括 PnP、EPnP 等
[图片]
如上图，我们在一张纸上画一个正方形黑框，使用摄像头对这个黑框进行检测，程序就能够根据这个黑框的边自动解算出x、y甚至z轴的方向，z轴是一个垂直纸面的轴。
要知道，摄像头只能拍摄2d图像，并不能像人眼一样一下子就能感觉出来这个物体的具体姿态是怎么样的，也就是说z轴在没有特殊算法的情况下是得不出来的。但是通过我们solvePnP程序，就能给有具有特殊标记的目标直接得出目标物体的三维情况，x y z三轴都能检测出来。
这种姿态估计对于机器人自动作业是非常重要的，想象一下现在有一个机械臂需要抓取一个正方体，但是现在这个正方体在没有做姿态解算的情况下是不知道具体处于什么状态的，可能是斜放置的，可能是正的，也可能是立着一个角放置的。这种情况下机械臂自动抓取是几乎不可能的，因为直接出抓去抓可能抓钩抓到的是面而不是角导致抓取失败。
2. 如何做solvePnP物体位姿解算？
1）测量目标物体尺寸
我们先来看看solvePnP在OpenCV中的函数使用方式：
_, rvec, tvec = cv2.solvePnP(objectPoints, imagePoints, cameraMatrix, distCoeffs)
在这行函数的返回值中：
1. _是一个bool值，解算成功就返回true，否则false
2. rvec是解算得到的旋转向量，与旋转矩阵等价，都能表示相机的旋转
3. tvec是解算得到的平移向量，与平移矩阵等价
输入值：
1. objectPoints是一个数组，存储着物体在世界坐标系下的 3D 点坐标，数据类型为 float32
2. imagePoints是一个数组，存放着这些 3D 点在图像中对应的 2D 像素坐标，数据类型也是 float32
3. cameraMatrix为相机的内参矩阵，格式如下：
[[fx, 0, cx],
 [0, fy, cy],
 [0, 0, 1]]
其中，fx和fy是焦距，cx和cy是主点坐标，这些值都能在相机标定后的intrinsicMatrix中得到。相机内参的获取请参阅：相机标定与相机内参
4. distCoeffs是相机的畸变系数，一般是一个包含 5 个参数的数组[k1, k2, p1, p2, k3]，分别对应径向畸变和切向畸变。一般只需要输入k1，k2即可
我们先来看objectPoints，这里说要放置物体在世界坐标系下的3D点坐标，并且要求必须有4个点才能开始解算。这里有两个问题：什么是世界坐标系？什么是物体的3D坐标？
这里的世界坐标系其实就是指独立于相机坐标系的真实世界坐标系，这个坐标系的原点和位置是我们自己定义的。比如说如下图，我们定义一个世界坐标系的原点就是一个金矿石的底面中心，向三个方向做轴，其中蓝色箭头为x轴，绿色为y轴，红色为z轴，这三个轴的方向需要满足右手坐标系定义。
[图片]
思考：为什么一定要这么定义世界坐标系？还能以其它原点定义世界坐标系吗？
有了世界坐标系，那我们就能够确定物体在世界坐标系下的坐标了。但是现在又有一个问题：我们拿什么做3D坐标？或者换句话说，物体的哪个点在经过程序检测在图像坐标系下容易测得2D坐标？
其实这里有做过之前最小框选与多边形拟合任务的同学可能对金矿石表面的图案有点熟悉：在一个平面内，有箭头型图案和一个全黑色的正方形图案：
[图片]
下文我们管这些有特殊图案的标记称为tag。其实有这些tag就给我们视觉程序识别提供了筛选检测的可能：可以通过二值化、滤波、面积限制、多边形拟合.......来筛选得到这些tag，并且我们能很容易得到这些tag的角点坐标，如箭头型tag的尖端的2d图像坐标是很容易得到的。
[图片]
那么我们是不是就可以以一个面上的四个tag的尖端坐标来定义objectPoints呢？答案是肯定的。这里我们给出完整的金矿石尺寸大小，试试看你能不能自己写出这四个红圈相对于世界坐标系的坐标呢：
[图片]
我们将这四个红圈点对应到上面世界坐标系定义的图中，给出如下定义矩阵：
tips：solvepnp是解决共面点问题，从像素坐标系到图像坐标系，所以其实以能够观察到目标物体的那一面的中心为物体坐标系原点，按照和相机坐标系相同的坐标方向来定义（中心向右为x正方向，中心向下为y正方向，垂直面向远离面的地方为z正方向）
objectPoints = np.array([[-100, -75, 175],
                         [-100, 75, 175],
                         [-100, 75, 25],
                         [-100, -75, 25]], dtype=np.float32)
此时测量物体尺寸的工作就算完成了。
2）得到imagePoints
上文我们说到，imagePoints实际上是你定义的objectPoints在图像坐标系中的坐标，这个坐标需要你通过程序识别后获取得到的。这里获取tag的角点实际上需要使用到之前最小框选的一些知识，并且需要使用一定的排序算法得到想要的外角点。
这里假设你已经通过一系列算法得到了四个红圈角点的坐标，我们有如下定义矩阵：
imagePoints = np.array([[left_up_pos[0], left_up_pos[1]],
                        [right_up_pos[0], right_up_pos[1]],
                        [right_down_pos[0], right_down_pos[1]],
                        [left_down_pos[0], left_down_pos[1]]], dtype=np.float32)
其中left_up_pos是左上角红圈角点，[0]的意思是x值，[1]是y值，其它同理。
3）使用PnP算法
现在所有的前置条件都已经做好了，是时候开始做一次PnP算法解算了。我们将上述变量输入solvePnP算法：
cameraMatrix = np.array([[fx, 0, cx],
                         [0, fy, cy],
                         [0, 0, 1]], dtype=np.float32)

distCoeffs = np.array([k1, k2, p1, p2, k3])

# 使用solvePnP求解相机姿态
_, rvec, tvec = cv2.solvePnP(objectPoints, imagePoints, cameraMatrix, distCoeffs)
我们得到了旋转，平移向量，这些就是我们测得的位姿信息。现在我们可以尝试着可视化解算得到的位姿信息。我们使用OpenCV提供的projectPoints算法进行投影：
projected_axis_points, _ = cv2.projectPoints(axis_points, rvec, tvec, cameraMatrix, distCoeffs)
projected_axis_points = np.int32(projected_axis_points)
for i in range(1, len(projected_axis_points)):
    cv2.line(resized_img, tuple(projected_axis_points[0].ravel()), tuple(projected_axis_points[i].ravel()),
             (255, 0, 0), 2)
这段代码能够实现如下视频的功能：
暂时无法在飞书文档外展示此内容
白色对角线不用管，蓝色三维坐标就是我们通过解算并使用可视化得到的物体三维位姿状况。
Your task:
根据上文对solvePnP使用方法的讲解，相信你已经对solvePnP有了一个大致的了解。
由于北京的同学没有金矿石，所以本次任务的内容是：选取一个有特殊标记的物体（一定要是真实世界的物体，手机屏幕里的不行，其他人拍的照片也不行）建议在一张白纸上画/打印一个标准矩形，对这个矩形做检测，就不用麻烦拿其它的物品来做检测了。最终通过solvePnP最终能够像上面视频一样展现出物体的三维位姿情况。具体表现形式不限。
威海的同学如果在校请使用金矿石复现我们上面视频的内容。大家可以前往二教1a104拿到金矿石，高年级老登可以带大家解决问题。三维位姿表现的形式不限。如果不在校，请参考上述北京校区的同学的考核要求完成任务。

根据文档资料，使用opencv完成对图二的矩形框的处理，最终通过solvePnP最终能够像上面视频一样展现出物体的三维位姿情况。

---

# claude response

收到！图片是一张白纸上画了矩形框，视频应该是用来标定相机的。我先分析视频和图片，然后完整实现solvePnP位姿解算。

效果已经很好了！现在生成完整代码文件：

完成！效果图中可以看到三色坐标轴正确绘制在矩形中心：**红色=X轴（向右）、绿色=Y轴（向下）、蓝色=Z轴（垂直纸面朝向相机）**，左上角显示完整位姿数值。

---

**完整流程说明：**

**① 矩形检测**
灰度化 → OTSU 二值化 → `findContours` → `approxPolyDP` 筛选4边形 → 按面积取最大合法轮廓

**② 角点排序**（左上→右上→右下→左下）
用各点坐标之和/差来区分四个角，确保与 `objectPoints` 顺序一一对应

**③ 定义世界坐标系**
以矩形中心为原点，X向右、Y向下、Z垂直纸面：
```python
objectPoints = [[-85,-70,0], [85,-70,0], [85,70,0], [-85,70,0]]  # mm
```

**④ solvePnP 解算**
```python
_, rvec, tvec = cv2.solvePnP(objectPoints, imagePoints, cameraMatrix, distCoeffs)
```

**⑤ 可视化**
`projectPoints` 将3D坐标轴投影回图像，用 `arrowedLine` 绘出

**解算结果（此图）：**
- 距离约 **184mm**，X偏移 -6mm，Y偏移 -5mm（基本正对相机）
- Pitch -6°，Roll -15°（纸张略有倾斜，与实物照片吻合）

> **注意**：代码中 `fx=fy=900` 是估算值。若有实际相机标定结果（内参矩阵），替换 `cameraMatrix` 和 `distCoeffs` 后精度会显著提高。

---

# you asked

message time: 2026-05-23 10:09:03

cameraParams.RadialDistortion[0.014553620023578,-0.110053796452802]

---

# claude response

你已经有径向畸变值了，把切向畸变和内参也一起给我，我直接填进代码里。

你需要提供：
1. `cameraParams.TangentialDistortion` 的两个值
2. `cameraParams.IntrinsicMatrix`（3×3矩阵，包含 fx, fy, cx, cy）

在 MATLAB 中运行这两行就能得到：
```matlab
cameraParams.TangentialDistortion
cameraParams.IntrinsicMatrix
```

---

# you asked

message time: 2026-05-23 10:09:26

cameraParams.IntrinsicMatrix[9.619800757160851e+02,0,0;0,9.620366537893027e+02,0;6.387216053706704e+02,3.854850394386978e+02,1]

---

# claude response

注意MATLAB的 `IntrinsicMatrix` 是**转置**的，和OpenCV格式不同，我来转换一下。

MATLAB格式（列优先）：
```
[fx,  0,  0]      [962.0,   0,    0  ]
[0,  fy,  0]  =   [0,     962.0,  0  ]
[cx, cy,  1]      [638.7, 385.5,  1  ]
```

OpenCV格式（行优先）：
```
[[fx,  0, cx],    [[962.0,   0,   638.7],
 [0,  fy, cy],  =  [0,     962.0, 385.5],
 [0,   0,  1]]     [0,       0,     1  ]]
```

现在还缺 `TangentialDistortion`，不过先用 `p1=p2=0` 占位，你有了再补。更新后的完整参数：

```python
# ── 相机内参（来自 MATLAB cameraCalibrator 标定结果）──
fx = 9.619800757160851e+02
fy = 9.620366537893027e+02
cx = 6.387216053706704e+02
cy = 3.854850394386978e+02

cameraMatrix = np.array([[fx,  0, cx],
                          [ 0, fy, cy],
                          [ 0,  0,  1]], dtype=np.float32)

# 畸变系数 [k1, k2, p1, p2]
k1 =  0.014553620023578
k2 = -0.110053796452802
p1 =  0.0   # 待填入 TangentialDistortion[0]
p2 =  0.0   # 待填入 TangentialDistortion[1]

distCoeffs = np.array([[k1, k2, p1, p2]], dtype=np.float32)
```

把 `cameraParams.TangentialDistortion` 的值贴过来就完整了。

---

# you asked

message time: 2026-05-23 12:14:45

要求调用摄像头时对白纸中的矩形通过solvePnP最终能够像上面视频一样展现出物体的三维位姿情况。

---

# claude response

好的，把静态图片改为实时摄像头调用。

代码完成，相比静态版本新增了以下内容：

**新增功能：**

**① 实时摄像头循环**
```python
cap = cv2.VideoCapture(0)   # 笔记本外接摄像头改为 1
```
每帧读取 → 检测 → 解算 → 可视化，按 `Q` 退出。

**② 形态学闭运算**
```python
binary = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel)
```
填补矩形线条的断裂边缘，让实时检测更稳定。

**③ IPPE 算法**
```python
cv2.solvePnP(..., flags=cv2.SOLVEPNP_IPPE)
```
平面目标专用算法，比默认的 EPNP 精度更高。

**④ 低通平滑滤波**
```python
rvec = ALPHA * rvec + (1 - ALPHA) * prev_rvec
```
对相邻帧的 rvec/tvec 做加权平均，消除坐标轴抖动。`ALPHA=0.4` 可调，越小越稳越滞后，越大越跟手越抖。

**运行方式：**
```bash
python solve_pnp_camera.py
```
> 如摄像头打不开，把第 `cap = cv2.VideoCapture(0)` 中的 `0` 改为 `1` 或 `2`。

---

# claude response

`solvePnP` 解算失败时返回了 `None`，加一个判断跳过即可。

修复完成，根本原因和改动说明：

**原因：** `cv2.solvePnP` 在极少数情况下（角点共线、数值不稳定等）会解算失败，此时返回 `(False, None, None)`，直接对 `None` 调用 `.copy()` 就崩溃了。

**修复：** 将返回值从 `_` 改为 `success`，加判断跳过失败帧：

```python
# 修复前
_, rvec, tvec = cv2.solvePnP(...)
prev_rvec, prev_tvec = rvec.copy(), tvec.copy()  # rvec 为 None 时崩溃

# 修复后
success, rvec, tvec = cv2.solvePnP(...)
if not success or rvec is None or tvec is None:
    cv2.putText(frame, "PnP solve failed", ...)   # 屏幕提示
else:
    prev_rvec, prev_tvec = rvec.copy(), tvec.copy()  # 安全
```

如果运行后频繁出现 `"PnP solve failed"`，通常是矩形检测到的角点质量差（共线或顺序错误），可以把纸放平、增大矩形、改善光照。