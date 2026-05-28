
import cv2
import numpy as np

img = cv2.imread("image.png")
img_gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
blurred = cv2.GaussianBlur(img_gray, (5, 5), 0)
_, binary = cv2.threshold(img_gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
# 根据二值化图像框选图像轮廓
contours, _ = cv2.findContours(binary, cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)

min_area = 900
max_area = 2500

H, W = img.shape[:2]
corners = [(W * 0.15, H * 0.15), (W * 0.75, H * 0.15),
           (W * 0.15, H * 0.75), (W * 0.75, H * 0.75)]
max_dist = W * 0.25

for contour in contours:
    area = cv2.contourArea(contour)
    if not (min_area < area < max_area):
        continue

    peri = cv2.arcLength(contour, True)
    epsilon = 0.025 * peri
    approx = cv2.approxPolyDP(contour, epsilon, True)
    pts_num = len(approx)

    if pts_num == 6:
        M = cv2.moments(contour)
        if M['m00'] == 0:
            continue
        cx = int(M['m10'] / M['m00'])
        cy = int(M['m01'] / M['m00'])
        near_corner = any(
            ((cx - ox) ** 2 + (cy - oy) ** 2) ** 0.5 < max_dist
            for ox, oy in corners
        )
        if not near_corner:
            continue
    # 计算一个简单的边界框
        x, y, w, h = cv2.boundingRect(contour)
    # 画出边界框
        cv2.rectangle(img, (x, y), (x + w, y + h), (0, 0, 255), 1)
cv2.imwrite("contour.png", img)
cv2.imshow("img", img)
cv2.waitKey(0)