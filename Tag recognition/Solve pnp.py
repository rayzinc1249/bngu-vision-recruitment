import cv2
import numpy as np

# ================== 相机参数 ==================
cameraMatrix = np.array([
    [961.9801, 0, 638.7216],
    [0, 962.0367, 385.4850],
    [0, 0, 1]
], dtype=np.float32)

distCoeffs = np.array([0.01455362, -0.11005379, 0, 0, 0], dtype=np.float32)

# ================== 10cm×10cm 矩形（世界坐标）==================
# 单位：米，中心为原点
object_points = np.array([
    [-0.05, -0.05, 0],  # 左下角
    [0.05, -0.05, 0],  # 右下角
    [0.05, 0.05, 0],  # 右上角
    [-0.05, 0.05, 0]  # 左上角
], dtype=np.float32)


def detect_red_tags(frame):
    """
    检测四个角上的红色实心矩形tag
    返回：四个角点的图像坐标（按照左下、右下、右上、左上顺序）
    """
    # 畸变校正
    h, w = frame.shape[:2]
    new_camera_matrix, _ = cv2.getOptimalNewCameraMatrix(
        cameraMatrix, distCoeffs, (w, h), 1, (w, h)
    )
    undistorted = cv2.undistort(frame, cameraMatrix, distCoeffs, None, new_camera_matrix)

    # HSV提取红色
    hsv = cv2.cvtColor(undistorted, cv2.COLOR_BGR2HSV)
    mask1 = cv2.inRange(hsv, (0, 50, 50), (10, 255, 255))
    mask2 = cv2.inRange(hsv, (160, 50, 50), (180, 255, 255))
    mask = cv2.bitwise_or(mask1, mask2)

    # 形态学处理
    kernel = np.ones((3, 3), np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)

    # 查找轮廓
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    # 存储检测到的tag中心点
    tag_centers = []

    for cnt in contours:
        area = cv2.contourArea(cnt)
        # 筛选面积范围：tag的边长0.5cm，在图像中面积取决于距离
        # 这里设置一个范围，可根据实际情况调整
        if 50 < area < 2000:  # 根据实际距离调整
            # 计算轮廓的边界矩形
            x, y, w, h = cv2.boundingRect(cnt)
            aspect_ratio = w / h

            # tag应该是接近正方形的（0.5cm×0.5cm）
            if 0.7 < aspect_ratio < 1.3:
                # 计算中心点
                center_x = x + w // 2
                center_y = y + h // 2
                tag_centers.append((center_x, center_y, area))

    # 如果检测到至少4个tag
    if len(tag_centers) >= 4:
        # 按面积排序，取最大的4个（避免小噪点干扰）
        tag_centers.sort(key=lambda x: x[2], reverse=True)
        top4 = tag_centers[:4]

        # 提取中心点坐标
        points = np.array([[p[0], p[1]] for p in top4], dtype=np.float32)

        # 计算这些点的中心
        center = np.mean(points, axis=0)

        # 计算每个点相对于中心的角度，用于排序
        angles = np.arctan2(points[:, 1] - center[1], points[:, 0] - center[0])

        # 按角度排序：左下(-135°)、右下(-45°)、右上(45°)、左上(135°)
        # 转换为0-360度
        angles_deg = np.degrees(angles)
        angles_deg[angles_deg < 0] += 360

        # 根据角度确定角点位置
        sorted_indices = np.argsort(angles_deg)

        # 重新排序为：左下、右下、右上、左上
        # 角度：左下约225度，右下约315度，右上约45度，左上约135度
        corners_ordered = np.zeros((4, 2), dtype=np.float32)

        for idx in sorted_indices:
            angle = angles_deg[idx]
            point = points[idx]

            # 根据角度分配到四个角
            if 180 <= angle < 270:  # 左下
                corners_ordered[0] = point
            elif 270 <= angle < 360 or angle < 45:  # 右下
                corners_ordered[1] = point
            elif 45 <= angle < 135:  # 右上
                corners_ordered[2] = point
            elif 135 <= angle < 180:  # 左上
                corners_ordered[3] = point

        # 检查是否四个角都找到了
        if np.all(corners_ordered != 0):
            return corners_ordered, undistorted, points

    return None, undistorted, None


def detect_red_tags_alternative(frame):
    """
    备选方案：检测整个矩形轮廓，然后找四个角的tag
    这种方法更稳定
    """
    # 畸变校正
    h, w = frame.shape[:2]
    new_camera_matrix, _ = cv2.getOptimalNewCameraMatrix(
        cameraMatrix, distCoeffs, (w, h), 1, (w, h)
    )
    undistorted = cv2.undistort(frame, cameraMatrix, distCoeffs, None, new_camera_matrix)

    # HSV提取红色
    hsv = cv2.cvtColor(undistorted, cv2.COLOR_BGR2HSV)
    mask1 = cv2.inRange(hsv, (0, 50, 50), (10, 255, 255))
    mask2 = cv2.inRange(hsv, (160, 50, 50), (180, 255, 255))
    mask = cv2.bitwise_or(mask1, mask2)

    # 形态学处理
    kernel = np.ones((5, 5), np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)

    # 查找外轮廓（整个矩形）
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    for cnt in contours:
        area = cv2.contourArea(cnt)
        # 筛选整个矩形的面积
        if 5000 < area < 100000:
            peri = cv2.arcLength(cnt, True)
            approx = cv2.approxPolyDP(cnt, 0.02 * peri, True)

            if len(approx) == 4:
                # 找到了矩形的四个角点
                corners = approx.reshape(4, 2)

                # 需要对角点排序
                rect = np.zeros((4, 2), dtype=np.float32)
                s = corners.sum(axis=1)
                diff = np.diff(corners, axis=1)
                rect[0] = corners[np.argmin(s)]  # 左下
                rect[2] = corners[np.argmax(s)]  # 右上
                rect[1] = corners[np.argmin(diff)]  # 右下
                rect[3] = corners[np.argmax(diff)]  # 左上

                return rect, undistorted, corners

    return None, undistorted, None


def draw_3d_axis(img, rvec, tvec):
    """绘制3D坐标轴（长度10cm）"""
    axis_points = np.float32([
        [0, 0, 0],  # 原点
        [0.1, 0, 0],  # X轴（红色）
        [0, 0.1, 0],  # Y轴（绿色）
        [0, 0, 0.1]  # Z轴（蓝色）
    ])

    imgpts, _ = cv2.projectPoints(axis_points, rvec, tvec, cameraMatrix, distCoeffs)
    imgpts = np.int32(imgpts).reshape(-1, 2)

    origin = tuple(imgpts[0])
    cv2.line(img, origin, tuple(imgpts[1]), (0, 0, 255), 3)  # X-红
    cv2.line(img, origin, tuple(imgpts[2]), (0, 255, 0), 3)  # Y-绿
    cv2.line(img, origin, tuple(imgpts[3]), (255, 0, 0), 3)  # Z-蓝

    # 添加标签
    cv2.putText(img, "X", tuple(imgpts[1]), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
    cv2.putText(img, "Y", tuple(imgpts[2]), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
    cv2.putText(img, "Z", tuple(imgpts[3]), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 0, 0), 2)

    return img


def draw_3d_cube(img, rvec, tvec):
    """绘制3D立方体（边长10cm）"""
    cube_points = np.float32([
        [-0.05, -0.05, 0],  # 底面4个点
        [0.05, -0.05, 0],
        [0.05, 0.05, 0],
        [-0.05, 0.05, 0],
        [-0.05, -0.05, 0.1],  # 顶面4个点
        [0.05, -0.05, 0.1],
        [0.05, 0.05, 0.1],
        [-0.05, 0.05, 0.1]
    ])

    imgpts, _ = cv2.projectPoints(cube_points, rvec, tvec, cameraMatrix, distCoeffs)
    imgpts = np.int32(imgpts).reshape(-1, 2)

    # 绘制底面和顶面的边
    for i in range(4):
        cv2.line(img, tuple(imgpts[i]), tuple(imgpts[(i + 1) % 4]), (255, 0, 0), 2)
        cv2.line(img, tuple(imgpts[i + 4]), tuple(imgpts[(i + 1) % 4 + 4]), (255, 0, 0), 2)
        cv2.line(img, tuple(imgpts[i]), tuple(imgpts[i + 4]), (255, 0, 0), 2)

    return img


def main():
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("错误：无法打开摄像头")
        return

    # 设置摄像头参数
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

    print("=" * 60)
    print("红色矩形位姿追踪程序（带角点Tag）")
    print("矩形尺寸：10cm × 10cm")
    print("矩形颜色：红色")
    print("角点Tag：每个角有0.5cm×0.5cm红色实心矩形")
    print("=" * 60)
    print("操作说明：")
    print("  - 将带角点tag的红色矩形放在摄像头前")
    print("  - 按 'c' 切换显示模式（坐标轴/立方体）")
    print("  - 按 's' 切换检测模式（角点tag/整体轮廓）")
    print("  - 按 ESC 退出")
    print("=" * 60)

    show_cube = False
    use_tag_detection = True  # True: 检测角点tag, False: 检测整体轮廓

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        # 选择检测方法
        if use_tag_detection:
            corners, display, tag_points = detect_red_tags(frame)
            mode_text = "Tag Detection (4 corners)"
        else:
            corners, display, _ = detect_red_tags_alternative(frame)
            mode_text = "Contour Detection"

        if corners is not None:
            # 绘制检测到的角点
            for i, pt in enumerate(corners.astype(int)):
                cv2.circle(display, tuple(pt), 8, (0, 255, 0), -1)
                cv2.putText(display, str(i), (pt[0] + 10, pt[1] - 10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

            # 如果检测到tag点，也绘制出来
            if use_tag_detection and 'tag_points' in locals() and tag_points is not None:
                for pt in tag_points.astype(int):
                    cv2.circle(display, tuple(pt), 5, (255, 0, 0), 2)

            # 计算位姿
            success, rvec, tvec = cv2.solvePnP(
                object_points, corners,
                cameraMatrix, distCoeffs,
                flags=cv2.SOLVEPNP_ITERATIVE
            )

            if success:
                # 显示位置信息
                tx, ty, tz = tvec.flatten()
                distance = np.sqrt(tx * tx + ty * ty + tz * tz)

                # 绘制信息面板
                cv2.rectangle(display, (5, 5), (280, 150), (0, 0, 0), -1)
                cv2.rectangle(display, (5, 5), (280, 150), (255, 255, 255), 1)

                cv2.putText(display, "Position (meters):", (10, 25),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 1)
                cv2.putText(display, f"X: {tx:+.3f}", (20, 45),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 1)
                cv2.putText(display, f"Y: {ty:+.3f}", (20, 65),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
                cv2.putText(display, f"Z: {tz:+.3f}", (20, 85),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0), 1)
                cv2.putText(display, f"Distance: {distance:.3f} m",
                            (10, 110), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)

                # 计算并显示旋转角度
                rotation_matrix, _ = cv2.Rodrigues(rvec)
                sy = np.sqrt(rotation_matrix[0, 0] ** 2 + rotation_matrix[1, 0] ** 2)
                if not sy < 1e-6:
                    pitch = np.arctan2(-rotation_matrix[2, 0], sy) * 180 / np.pi
                    yaw = np.arctan2(rotation_matrix[1, 0], rotation_matrix[0, 0]) * 180 / np.pi
                    roll = np.arctan2(rotation_matrix[2, 1], rotation_matrix[2, 2]) * 180 / np.pi

                    cv2.putText(display, f"Pitch: {pitch:+5.1f} deg", (10, 135),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.4, (200, 200, 200), 1)
                    cv2.putText(display, f"Yaw:   {yaw:+5.1f} deg", (130, 135),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.4, (200, 200, 200), 1)
                    cv2.putText(display, f"Roll:  {roll:+5.1f} deg", (250, 135),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.4, (200, 200, 200), 1)

                # 绘制3D模型
                if show_cube:
                    display = draw_3d_cube(display, rvec, tvec)
                else:
                    display = draw_3d_axis(display, rvec, tvec)

                # 在矩形中心画点
                center_2d, _ = cv2.projectPoints(np.array([[0, 0, 0]], dtype=np.float32),
                                                 rvec, tvec, cameraMatrix, distCoeffs)
                center = tuple(center_2d.reshape(2).astype(int))
                cv2.circle(display, center, 6, (0, 255, 255), -1)

        # 显示模式信息
        cv2.putText(display, f"Mode: {mode_text}",
                    (display.shape[1] - 250, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1)
        cv2.putText(display, "3D: " + ("CUBE" if show_cube else "AXIS"),
                    (display.shape[1] - 150, 55),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1)

        # 操作提示
        cv2.putText(display, "c:cube/axis | s:switch detect | ESC:exit",
                    (10, display.shape[0] - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, (200, 200, 200), 1)

        cv2.imshow("Red Rectangle with Corner Tags - 3D Pose Tracking", display)

        # 键盘控制
        key = cv2.waitKey(1) & 0xFF
        if key == 27:  # ESC
            break
        elif key == ord('c'):
            show_cube = not show_cube
            print(f"切换到 {'立方体' if show_cube else '坐标轴'} 模式")
        elif key == ord('s'):
            use_tag_detection = not use_tag_detection
            print(f"切换到 {'角点Tag检测' if use_tag_detection else '整体轮廓检测'} 模式")

    cap.release()
    cv2.destroyAllWindows()
    print("\n程序已退出")


if __name__ == "__main__":
    main()