from PyQt5 import QtWidgets
from main import Ui_MainWindow
import time
import uiautomator2 as u2
import subprocess
from PyQt5.QtCore import QThread, pyqtSignal
import random
import cv2
import os
import threading
from LDplayer import LDPlayer
import concurrent.futures
from evpn import ExpressVpnApi 
executor = concurrent.futures.ThreadPoolExecutor(max_workers=30)
executor1 = concurrent.futures.ThreadPoolExecutor(max_workers=1)
from NoxPlayer import NoxPlayer

lock = threading.Lock()

class MainHandler(Ui_MainWindow, QtWidgets.QMainWindow):
  def __init__(self):
    super(MainHandler, self).__init__()
    self.setupUi(MainWindow)
    self.btnSelectPathFileUser.clicked.connect(self.selectPathFileUser)
    self.btnStart.clicked.connect(self.startProcess)


  def startProcess(self):
    self.btnStart.setEnabled(False)
    self.mainThread = mainThread(self)
    self.mainThread.start()

  def selectPathFileUser(self):
    # chọn file .txt
    filePath, _ = QtWidgets.QFileDialog.getOpenFileName(self, "Select File", "", "Text Files (*.txt);;All Files (*)")
    if filePath:
      self.txtFileUserPass.setText(filePath)

class mainThread(QThread):
  process_signal = pyqtSignal()
  def __init__(self, mainHandler: MainHandler):
    super(mainThread, self).__init__()
    self.mainHandler = mainHandler
    self.list_serial = []
    self.listDevicePendding = set()
    self.changingIP = False

  def run(self):
    self.list_serial = self.get_connected_devices()
    self.listUserPass = self.getListUserPass()
    for serial in self.list_serial:
      executor.submit(self.processRun, serial)
      time.sleep(5)
    
  
  def processRun(self, serial: str):
    if len(self.listUserPass) == 0:
        print("Danh sách tài khoản đã hết, dừng lại") 
        return
    with lock:
      userpass = self.listUserPass.pop(0)
    userpassSplit = userpass.split('|')
    email = userpassSplit[0]
    password = userpassSplit[1]
    d = u2.connect(serial)

    d.app_start('com.waxmoon.ma.gp', wait=True, stop=True)
    d(text="Decline", resourceId="android:id/button2").click_exists()
    time.sleep(1)
    # self.clearDataAppCC(d)
    # time.sleep(1)
    self.changeDevices(d)
    time.sleep(2)
    d.shell('settings put system accelerometer_rotation 0')
    d(text="CapCut").click_exists(10)
    time.sleep(20)

    for i in range(20):
      if d(text="CapCut").exists():
        # self.clearDataAppCC(d)
        # time.sleep(1)
        self.changeDevices(d)
        time.sleep(2)
        d.shell('settings put system accelerometer_rotation 0')
        time.sleep(1)
        d(text="CapCut").click_exists()
        time.sleep(20)
        continue
      # print("click Agree and continue")
      stepContinue = d(resourceId = "com.lemon.lvoverseas:id/privacy_ok").click_exists()
      if stepContinue:
        break
      if d(resourceId="com.waxmoon.ma.gp:id/item_app_name").exists():
        return False
      time.sleep(2)
    time.sleep(5)
    for i in range(10):
        if d(resourceId="com.lemon.lvoverseas:id/compliance_ok").click_exists():
          time.sleep(5)
        if d(resourceId = "com.lemon.lvoverseas:id/privacy_ok").click_exists():
          time.sleep(5)
        if d(resourceId="com.lemon.lvoverseas:id/compliance_ok").click_exists():
           time.sleep(5)
        if d(text="Skip").click_exists():
            break
        time.sleep(1)
    
    time.sleep(3)
    for i in range(60):
      d(resourceId="com.lemon.lvoverseas:id/templateClose").click_exists(2)
      # print("Đã click templateClose")
      if d(text="Join now").exists():
          d.press("back")
          time.sleep(2)
      if d(text="Try it now").exists():
          d.press("back")
          time.sleep(2)
      if self.click_image(d, 'images/close3.png'):
         time.sleep(2)
      if self.click_image(d, 'images/close4.png'):
         time.sleep(2)
      d.click(1290, 2736) # click vào chữ Me
      time.sleep(1)
      stepContinue = d(text="Me").click_exists()
      if stepContinue:
        break
    time.sleep(2)
    if not stepContinue:
      d.click(625, 1440)
      stepContinue = d(text="Me").click_exists(5)
      time.sleep(1)
    time.sleep(1)
    for i in range(30):
      tapTosignIn =  d(text="Tap to sign in").click_exists(1)
      if tapTosignIn:
        break
      time.sleep(1)
    # print("tapTosignIn: ", tapTosignIn)
    if not tapTosignIn:
      return False
    time.sleep(1)
    if stepContinue:
      stepContinue = d(resourceId = "com.lemon.lvoverseas:id/login_name", text="Sign in with email").click_exists(15)
      time.sleep(1)
    if not stepContinue:
      return False

    if stepContinue:
      if d(resourceId = "com.lemon.lvoverseas:id/emailEt").exists(20):
        time.sleep(1)
        stepContinue = d(resourceId = "com.lemon.lvoverseas:id/emailEt").send_keys(email)
        time.sleep(1)
        stepContinue = d(resourceId = "com.lemon.lvoverseas:id/pwdEt").send_keys(password)
    for i in range(60):
      if d(text="Continue", resourceId="com.lemon.lvoverseas:id/loginBtn").click_exists():
            time.sleep(5)
      if d(text="Join now").exists():
          d.press("back")
          time.sleep(2)
      if d(text="Try it now").exists():
          d.press("back")
          time.sleep(2)

      if d(resourceId = "android:id/autofill_save_no").click_exists():
        time.sleep(2)
      if self.click_image(d, 'images/close1.png', threshold=0.7):
          time.sleep(2)
      if self.click_image(d, 'images/close2.png', threshold=0.7):
          time.sleep(2)
      if self.click_image(d, 'images/close5.png', threshold=0.7):
          time.sleep(2)
      if self.click_image(d, 'images/close6.png', threshold=0.7):
          time.sleep(2)
      d.click(1290, 2736) # click vào chữ Me
      if d(text="Scan").exists(): 
         time.sleep(2)
         if d(text="Scan").exists(): 
            break
            
      time.sleep(2)

    if d(text="Scan").exists():

      time.sleep(1)
      d(text="Reward Center").click_exists(5)
      time.sleep(5)
      for i in range(10):
          if d(text="Reward Center").exists():
            break
          d.click(690, 460) # click ra khoảng trống
          time.sleep(2)
      if not d(text="Reward Center").exists():
         with lock:
            self.updateFileOutput('account_fail.txt', userpass)
      else:
        if d(text="Creator Reward Program").exists():
          print(f'{email} là tài khoản buddy')
          with lock:
            self.updateFileOutput('account_buddy.txt', userpass)
            self.updateUserPassFile(self.listUserPass)
        else:
          print(f'{email} không phải buddy')
          with lock:
            self.updateFileOutput('account_creator.txt', userpass)
            self.updateUserPassFile(self.listUserPass)
      
    self.processRun(serial)
       
  def getListUserPass(self):
    pathFile = self.mainHandler.txtFileUserPass.text()
    with open(pathFile, 'r') as file:
        data = file.read()
    data = data.split('\n')
    return data

  def find_image_center(self, d, image_path, threshold=0.8):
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

  def click_image(self, d, image_path, threshold=0.8):
      """
      Click vào trung tâm của ảnh tìm được trên màn hình.

      :param d: Đối tượng uiautomator2 kết nối với thiết bị.
      :param image_path: Đường dẫn đến ảnh cần tìm.
      :param threshold: Ngưỡng khớp ảnh.
      :return: True nếu click thành công, False nếu không tìm thấy ảnh.
      """
      center = self.find_image_center(d, image_path, threshold)
      if center:
          d.click(center[0], center[1])
          return True
      return False

  def updateUserPassFile(self, listUserPass):
    pathFile = self.mainHandler.txtFileUserPass.text()
    listUserPass = '\n'.join(listUserPass)
    with open(pathFile, 'w') as file:
      file.write(listUserPass)

  def updateFileOutput(self, filePath, userPass):
    with open(filePath, 'a') as file:
      file.write(f"{userPass}\n")

  def checkChangeIP(self):
     while True:
      if len(self.listDevicePendding) >= len(self.list_serial):
          print("Tất cả các thiết bị đều đứng, đang tiến hành change ip ...")
          self.changingIP = True
          self.changIpByExpressVPN()
          self.listDevicePendding.clear()
          self.changingIP = False
      time.sleep(5)

  def changIpByExpressVPN(self):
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

  def get_connected_devices(self):
      devicePath = 'device.txt'
      if os.path.exists(devicePath):
        with open(devicePath, 'r') as file:
            data = file.read()
        data = data.split('\n')
        return data
      else:
        result = subprocess.run(["adb", "devices"], capture_output=True, text=True)
        lines = result.stdout.strip().split("\n")[1:]  # Bỏ dòng đầu tiên "List of devices attached"
        device_ids = [line.split()[0] for line in lines if "device" in line]
        return device_ids
      
  def clearDataAppCC(self, d: u2.Device):
    print("Clear Data App CapCut")
    d(text="Decline", resourceId="android:id/button2").click_exists()
    time.sleep(1)
    appCC = d(text="CapCut").exists(10)
    if appCC:
      d(text="CapCut").long_click(2)
      d(text="Clear storage").click_exists(1)
      time.sleep(1)
      d(resourceId = "android:id/button1").click_exists(1)
  
  def changeDevices(self, d: u2.Device):
    # print('changeDevices')
    d(text="Decline", resourceId="android:id/button2").click_exists()
    time.sleep(1)
    btnMenu = d(resourceId = "com.waxmoon.ma.gp:id/menu").exists(timeout=30)
    if btnMenu:
      d(resourceId = "com.waxmoon.ma.gp:id/menu").click_exists(1)
      time.sleep(1)
      d(text="Device Info").click_exists(1)
      time.sleep(1)
      d(resourceId = "com.waxmoon.ma.gp:id/reset").click_exists(1)
      time.sleep(1)
      d(resourceId = "android:id/button1").click_exists(1)
      time.sleep(3)
      d(resourceId = "com.android.systemui:id/back").click_exists(1)

  def find_image_on_screen(self, d: u2.Device,  template_image_path, threshold=0.8):
    # Chụp màn hình
    screen_img = d.screenshot(format='opencv')

    # Đọc ảnh mẫu
    template = cv2.imread(template_image_path, cv2.IMREAD_COLOR)

    # Chuyển đổi sang ảnh xám nếu cần thiết
    screen_gray = cv2.cvtColor(screen_img, cv2.COLOR_BGR2GRAY)
    template_gray = cv2.cvtColor(template, cv2.COLOR_BGR2GRAY)

    # Sử dụng phương thức matchTemplate để tìm vị trí của template trong ảnh màn hình
    result = cv2.matchTemplate(screen_gray, template_gray, cv2.TM_CCOEFF_NORMED)

    # Xác định vị trí có độ tương quan cao nhất
    min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)

    # Kiểm tra xem độ tương quan có cao hơn ngưỡng nhất định không
    if max_val >= threshold:
        # Lấy kích thước của ảnh mẫu
        template_height, template_width = template_gray.shape[:2]

        # Tính toán vị trí trung tâm
        center_x = max_loc[0] + template_width // 2
        center_y = max_loc[1] + template_height // 2

        # Trả về vị trí trung tâm
        return (center_x, center_y)
    else:
        # Không tìm thấy
        return None
    

  def click_image(self, d: u2.Device, image_path, threshold=0.8):
        """
        Click vào trung tâm của ảnh tìm được trên màn hình.

        :param d: Đối tượng uiautomator2 kết nối với thiết bị.
        :param image_path: Đường dẫn đến ảnh cần tìm.
        :param threshold: Ngưỡng khớp ảnh.
        :return: True nếu click thành công, False nếu không tìm thấy ảnh.
        """
        center = self.find_image_on_screen(d, image_path, threshold)
        if center:
            d.click(center[0], center[1])
            return True
        return False
  
if __name__ == "__main__":
    import sys
    app = QtWidgets.QApplication(sys.argv)
    MainWindow = QtWidgets.QMainWindow()
    ui = MainHandler()
    MainWindow.show()
    sys.exit(app.exec_())