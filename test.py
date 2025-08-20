import uiautomator2 as u2
import cv2
from evpn import ExpressVpnApi 
import time
import os

# d = u2.connect("emulator-5554")

def find_image_center(d, image_path, threshold=0.8):
      """
      Tìm vị trí trung tâm của hình ảnh trên màn hình.

      :param d: Đối tượng uiautomator2 kết nối với thiết bị.
      :param image_path: Đường dẫn đến ảnh cần tìm.
      :param threshold: Ngưỡng khớp ảnh (mặc định 0.8).
      :return: (x_center, y_center) nếu tìm thấy, None nếu không.
      """
      # Chụp ảnh màn hình thiết bị
      screenshot = d.screenshot(format="opencv")
      template = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)

      # Kiểm tra ảnh hợp lệ
      if screenshot is None or template is None:
          print("Lỗi khi đọc ảnh.")
          return None

      # Chuyển ảnh chụp về grayscale để so khớp
      gray_screenshot = cv2.cvtColor(screenshot, cv2.COLOR_BGR2GRAY)

      # So khớp ảnh
      res = cv2.matchTemplate(gray_screenshot, template, cv2.TM_CCOEFF_NORMED)
      min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(res)

      # Kiểm tra xem có khớp với ngưỡng không
      if max_val >= threshold:
          h, w = template.shape[:2]
          x_center = max_loc[0] + w // 2
          y_center = max_loc[1] + h // 2
          return (x_center, y_center)
      return None

def changIpByExpressVPN():
    with ExpressVpnApi() as api:
      api.start_express_vpn()
      status = api.get_status()
      if status["info"]['connected']:
        api.disconnect()
        api.wait_for_disconnect()
      location_id = status["info"]["last_location"]['id']
      time.sleep(5)
      location_id = str(location_id)
      api.connect(location_id)
      api.wait_for_connection()
      print("Đã change ip =======================================================")


d = u2.connect("ce031713d412a73602")

d.swipe_points([(740, 1900), (740, 1000)])

