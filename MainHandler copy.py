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
    self.listDevicePendding = set()
    self.changingIP = False

  def run(self):
    self.listUserPass = self.getListUserPass()
    numNox = int(self.mainHandler.txtNumNox.text() or 1)
    self.deleteAllNoxPlayer()
    time.sleep(1)
    for i in range(numNox):
      executor.submit(self.processRun)
      time.sleep(5)
    
    # tạo luồng để kiểm tra khi nào change IP
    executor1.submit(self.checkChangeIP)

  def processRun(self, old_Nox: NoxPlayer = None):
    try:
      if len(self.listUserPass) == 0:
          print("Danh sách tài khoản đã hết, dừng lại")
          return
      if old_Nox:
          old_Nox.removeNox()
      nox = NoxPlayer()
      nox.createNox()
      time.sleep(1)
      nox.startNox()
      time.sleep(15)
      d = u2.connect(nox.connectionId)
      d(text="Close app", resourceId="android:id/aerr_close").click_exists()
      d.app_install('vietnam_vpn.apk')
      time.sleep(2)
      d.app_stop("com.giamping.vnvpn")
      time.sleep(5)
      d(text="Close app", resourceId="android:id/aerr_close").click_exists()
      self.startVPNVietNam(d)
      print("đã fake ip")
      time.sleep(1)
      d = u2.connect(nox.connectionId)
      d.app_install('Capcut.apk')
      d.press("home")
      time.sleep(5)
      print("đã cài đặt capcut")
      d.app_start("com.lemon.lvoverseas")
      time.sleep(25)
      for i in range(20):
        d(resourceId="com.lemon.lvoverseas:id/privacy_ok").click_exists()
        time.sleep(2)
        if d(resourceId="com.lemon.lvoverseas:id/privacy_ok").click_exists():
            time.sleep(2)
        d(text="OK",resourceId="com.lemon.lvoverseas:id/compliance_ok").click_exists()
        if d(text="Skip").click_exists():
          break
        time.sleep(1)
      time.sleep(5)
      d(text="OK",resourceId="com.lemon.lvoverseas:id/compliance_ok").click_exists()
      for i in range(10):
        self.click_image(d, 'images/close2.png', threshold=0.8)
        time.sleep(1)
        self.click_image(d, 'images/close4.png', threshold=0.8)
        time.sleep(1)
        if d(text="Me").exists():
            break
      if not d(text="Me").click_exists(10):
        print('run startAgainAppCC')
        self.startAgainAppCC(d)
      time.sleep(2)
      with lock:
          userpass = self.listUserPass.pop(0)
      userpassSplit = userpass.split('|')
      email = userpassSplit[0]
      password = userpassSplit[1]
      print('run processCheckBuddy')
      self.processCheckBuddy(d, email, password, userpass)

      print('run processRun')
      self.processRun(nox)
    except Exception as e:
      print(f"Error in processRun: {e}")
  
  def processCheckBuddy(self, d: u2.Device, email, password, userpass):
    serial = d.serial
    try:
        print('processCheckBuddy startAgainAppCC')
        self.startAgainAppCC(d)
        d(text="Me").click_exists()
        if d(text="Tap to sign in").click_exists(timeout=10):
          time.sleep(2)
          if not d(text="Sign in with email").click_exists(timeout=5):
            return
          time.sleep(4)
          d.send_keys(' ')
          time.sleep(1)
          d(resourceId="com.lemon.lvoverseas:id/emailEt").send_keys(email)
          time.sleep(2)
          d(resourceId="com.lemon.lvoverseas:id/pwdEt").send_keys(password)
          time.sleep(2)
          if d(text="Continue", resourceId="com.lemon.lvoverseas:id/loginBtn").click_exists():
            time.sleep(5)
        else:
           return self.processCheckBuddy(d, email, password, userpass)
        for i in range(60):
          self.click_image(d, 'images/close2.png', threshold=0.8)
          if d(text="Scan").exists(): time.sleep(2)
          if d(text="Scan").exists():
            time.sleep(1)
            self.click_image(d, 'images/close2.png', threshold=0.8)
            btnPlus = self.find_image_center(d, 'images/addProject.png', threshold=0.8)
            if not btnPlus:
              print(f'{email} là tài khoản chưa duyệt')
              with lock:
                  self.updateFileOutput('account_fail.txt', userpass)
                  self.updateUserPassFile(self.listUserPass)
            else:
              d(text="Reward Center").click_exists()
              time.sleep(5)
              d.click(450, 180) # click ra khoảng trống
              time.sleep(2)
              d.click(450, 180) # click ra khoảng trống
              time.sleep(1)
              d.click(450, 180) # click ra khoảng trống
              time.sleep(1)
              if d(text="Creator Reward Program").exists():
                print(f'{email} là tài khoản buddy')
                with lock:
                  self.updateFileOutput('account_success_buddy.txt', userpass)
                  self.updateUserPassFile(self.listUserPass)
              else:
                print(f'{email} không phải buddy')
                with lock:
                  self.updateFileOutput('account_success.txt', userpass)
                  self.updateUserPassFile(self.listUserPass)
              d.press("back")
              time.sleep(2)
            break
          time.sleep(2)

          if d(text="Continue", resourceId="com.lemon.lvoverseas:id/loginBtn").exists():
                with lock:
                  self.updateFileOutput('account_maximun_login.txt', userpass)
                  self.updateUserPassFile(self.listUserPass)
                  return


        self.click_image(d, 'images/settings.png', threshold=0.8)
        time.sleep(2)
        d.swipe_points([(400, 700), (400, 200)], duration=0.1)
        time.sleep(2)
        d(text="Sign out").click_exists()
        time.sleep(5)
        with lock:
          userpass = self.listUserPass.pop(0)
        userpassSplit = userpass.split('|')
        email = userpassSplit[0]
        password = userpassSplit[1]
        print('run processCheckBuddy')
        return self.processCheckBuddy(d, email, password, userpass)

    except Exception as e:
       d = u2.connect(serial)
       self.processCheckBuddy(d, email, password, userpass)

  def startAgainAppCC(self, d: u2.Device):
    """
    Khởi động lại ứng dụng Capcut.
    :param d: Đối tượng uiautomator2 kết nối với thiết bị.
    """
    d.app_start("com.lemon.lvoverseas")
    time.sleep(5)
    if not d(text="Me").exists():
      time.sleep(15)
      d(resourceId="com.lemon.lvoverseas:id/ivCloseRight").click_exists()
      d(text="Close app", resourceId="android:id/aerr_close").click_exists(1)
      d(text="OK",resourceId="com.lemon.lvoverseas:id/compliance_ok").click_exists(1)
      d(resourceId="com.lemon.lvoverseas:id/privacy_ok").click_exists(1)
      self.click_image(d, 'images/close4.png', threshold=0.8)
      self.click_image(d, 'images/close2.png', threshold=0.8)
    if d(text="Me").click_exists():
      time.sleep(2)
    else:
       d.app_stop("com.lemon.lvoverseas")
       time.sleep(5)
       self.startAgainAppCC(d)
     
  def getListUserPass(self):
    pathFile = self.mainHandler.txtFileUserPass.text()
    with open(pathFile, 'r') as file:
        data = file.read()
    data = data.split('\n')
    return data

  def startVPNVietNam(self, d: u2.Device):
    try:
      d.app_start("com.giamping.vnvpn")
      time.sleep(10)
      for i in range(20):
          if d(resourceId="com.giamping.vnvpn:id/flags").exists():
              time.sleep(3)
              if d(resourceId="com.giamping.vnvpn:id/flags").exists():
                  break
          if d(text="Không h.lại", resourceId="android:id/button2").click_exists():
              time.sleep(2)
              if not d(text="Không h.lại", resourceId="android:id/button2").exists():
                  break
          time.sleep(1)
      items = d(resourceId="com.giamping.vnvpn:id/flags")
      indexRandom = random.randint(0, len(items) - 1)
      items[indexRandom].click_exists()
      time.sleep(2)
      d(text="→ AGREE (ADS)",resourceId="android:id/button1").click_exists()
      # time.sleep(5)
      d(text="CONNECT", resourceId="com.giamping.vnvpn:id/buttonControl").click_exists(timeout=5)
      # time.sleep(5)
      d(text="OK",resourceId="android:id/button1").click_exists(timeout=5)
      # time.sleep(5)
      d(text="→ ACCEPT (ADS)", resourceId="android:id/button1").click_exists(timeout=1)
      time.sleep(2)
      if d(text="CONNECT", resourceId="com.giamping.vnvpn:id/buttonControl").click_exists(timeout=10):
          # time.sleep(4)
          d(text="→ ACCEPT (ADS)", resourceId="android:id/button1").click_exists(timeout=5)
          time.sleep(4)
      while True:
          if d(resourceId="com.giamping.vnvpn:id/textViewStatus").exists():
            time.sleep(5)
          else:
            break
      d.press('home')
    except Exception as e:
        pass
    

  def deleteAllNoxPlayer(self):
        nox = NoxPlayer()
        nox.removeNox(mode="all")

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


   
if __name__ == "__main__":
    import sys
    app = QtWidgets.QApplication(sys.argv)
    MainWindow = QtWidgets.QMainWindow()
    ui = MainHandler()
    MainWindow.show()
    sys.exit(app.exec_())