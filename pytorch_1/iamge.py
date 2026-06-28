import cv2
import numpy as np

# 创建一个简单的 28x28 白色图片
test_img = np.ones((28, 28), dtype=np.uint8) * 255

# 尝试保存
cv2.imwrite("test_output.jpg", test_img)
print("测试图片保存成功！")