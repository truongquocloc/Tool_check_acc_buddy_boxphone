import subprocess
import re
import time
import shutil
import os
import random
import string
import configparser


class NoxPlayer:
    def __init__(self, androidVersion='12'):
        self.path_NoxManager = r"C:\Program Files (x86)\Nox\bin"
        self.file_NoxManager = r"C:\Program Files (x86)\Nox\bin\NoxConsole.exe"
        self.path_vms = r"C:\Program Files (x86)\Nox\bin\BignoxVMS"
        self.index = None
        self.connectionId = ""
        self.androidVersion = androidVersion

    def run_command(self, command):
        """:param command: Lệnh CMD cần chạy (chuỗi).
        :param directory: Đường dẫn thư mục nơi chạy lệnh.
        :return: (stdout, stderr)
        """
        # print(f'run cmd {command} at {self.path_MuMuManager}')
        try:
            result = subprocess.run(
                command,
                shell=True,
                cwd=self.path_NoxManager,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
            )
            return result.stdout, result.stderr
        except Exception as e:
            print(e)
            return None, str(e)

    def getListSerialRunning(self):
        cmd = f'"{self.file_NoxManager}" list'
        result = self.run_command(cmd)
        result = result[0].split("\n")
        output = []
        for device in result:
            if device:
              status = device.split(",")[3]
              if status != '0':
                  deviceIndex = device.split(",")[0]
                  connection = self.run_command(f'"{self.file_NoxManager}" adb -index:{deviceIndex} -command:get-serialno')[0].strip()
                  cmd = f'"{self.file_NoxManager}" adb -index:{deviceIndex} -command:connect'
                  self.run_command(cmd)
                  output.append(connection)

        return output
    
    def createNox(self, language="en"):
        self.name = f"Noxx_{self.createRandomName()}"
        cmd = f'"{self.file_NoxManager}" add -name:{self.name} -systemtype:{self.androidVersion}'
        result = self.run_command(cmd)
        if result[0] and "add emulator successful" in result[0]:
            if len(result[0].split("_")) == 2:
                self.index = result[0].split("_")[1].strip()
            else:
                self.index = 0
            self.update_ini_file(
                os.path.join(os.environ['USERPROFILE'], 'AppData', 'Local', 'Nox', f'clone_Nox_{self.index}_conf.ini') ,
                language,
            )
            time.sleep(1)
            return True
        return False

    def update_ini_file(self, file_path, language):
        config = configparser.ConfigParser()
        # Đọc file có sẵn
        config.read(file_path)
        # Cập nhật hoặc thêm mới section 'setting'
        config["setting"] = {
            "graphic_engine_type": "1",
            "rightbutton_backkey_enabled": "false",
            "system_type": f"{self.androidVersion}",
            "frames": "60",
            "audio_card": "true",
            "cpu": "2",
            "phone_preinstall_index": "0",
            "reset_phone_property": "true",
            "isChangeResolution": "YES",
            "manual_perform": "true",
            "mem": "4096",
            "root": "true",
            "screen_combo_index": "1",
            "screen_type": "1",
            "app_pass_enable": "true",
            "h_dpi": "320",
            "h_resolution": "1600x900",
            "install_by_bignox": "false",
            "loadingpage_show": "true",
            "performance_type": "2",
            "v_dpi": "320",
            "v_resolution": "900x1600",
            "language": "nox_" + language,
        }
        # Ghi lại file
        with open(file_path, "w") as configfile:
            config.write(configfile)


    def createRandomName(self):
        return "".join(random.sample(string.ascii_lowercase, 10))

    def startNox(self, name=None):
        if name :
            self.name = name
            
        cmd = f'"{self.file_NoxManager}" launch -name:{self.name}'
        result = self.run_command(cmd)
        print(result)
        time.sleep(20)
        cmdGetStatus = f'"{self.file_NoxManager}" adb -name:{self.name} -command:get-state'
        resultGetStatus = self.run_command(cmdGetStatus)
        while resultGetStatus[0].strip() != "device":
            time.sleep(2)
            resultGetStatus = self.run_command(cmdGetStatus)

        connection = self.run_command(f'"{self.file_NoxManager}" adb -name:{self.name} -command:get-serialno')
        while "127.0.0.1" not in connection[0]:
            time.sleep(2)
            connection = self.run_command(f'"{self.file_NoxManager}" adb -name:{self.name} -command:get-serialno')
        self.connectionId = connection[0].strip()
        print(self.connectionId)
        return True
    

    def quitNox(self, mode=None):
        if mode is None:
            cmdQuit = f'"{self.file_NoxManager}" quit -name:{self.name}'
            self.run_command(cmdQuit)
        elif mode == "all":
            cmdCheck = f'"{self.file_NoxManager}" list'
            resultCheck = self.run_command(cmdCheck)[0]
            listVms = resultCheck.split("\n")
            for vm in listVms:
                if vm:
                    name = vm.split(",")[2]
                    cmdQuit = f'"{self.file_NoxManager}" quit -name:{name}'
                    self.run_command(cmdQuit)


    def removeNox(self, mode=None):

        if mode is None:
            cmd = f'"{self.file_NoxManager}" remove -name:{self.name}'
            result = self.run_command(cmd)
            while 'player is running' in result[0]:
                time.sleep(2)
                cmdQuit = f'"{self.file_NoxManager}" quit -name:{self.name}'
                self.run_command(cmdQuit)
                time.sleep(2)
                cmd = f'"{self.file_NoxManager}" remove -name:{self.name}'
                result = self.run_command(cmd)
        elif mode == 'all':
            cmdCheck = f'"{self.file_NoxManager}" list'
            resultCheck = self.run_command(cmdCheck)[0]
            listVms = resultCheck.split('\n')
            for vm in listVms:
                if ('NoxPlayer,' in vm) or (vm == ''): continue
                name = vm.split(',')[2]
                cmd = f'"{self.file_NoxManager}" remove -name:{name}'
                result = self.run_command(cmd)
                while 'player is running' in result[0]:
                  time.sleep(2)
                  cmdQuit = f'"{self.file_NoxManager}" quit -name:{name}'
                  self.run_command(cmdQuit)
                  time.sleep(2)
                  cmd = f'"{self.file_NoxManager}" remove -name:{name}'
                  result = self.run_command(cmd)
                time.sleep(0.5)
            print('remove all done')

    def quitAll(self):
        cmd = f'"{self.file_NoxManager}" quitall'
        self.run_command(cmd)

    def installApp(self, filePath):
        cmd = f'"{self.file_NoxManager}" installapp -name:{self.name} -filename:{filePath}'
        result = self.run_command(cmd)

    def random_us_phone_number(self):
        country_code = "1"  # Mã quốc gia Mỹ
        # Area code và exchange code không bắt đầu bằng 0 hoặc 1
        area_code = random.randint(200, 999)
        exchange_code = random.randint(200, 999)
        subscriber_number = random.randint(0, 9999)
        return f"{country_code}{area_code}{exchange_code}{subscriber_number:04d}"

    def luhn_checksum(self, number: str) -> int:
        digits = [int(d) for d in number]
        for i in range(len(digits) - 1, -1, -2):
            digits[i] *= 2
            if digits[i] > 9:
                digits[i] -= 9
        return sum(digits) % 10

    def generate_imei(self):
        # Tạo 14 chữ số đầu tiên (IMEI thường bắt đầu bằng 86, nhưng có thể thay đổi)
        imei_base = "".join(str(random.randint(0, 9)) for _ in range(14))
        # Tính số kiểm tra theo thuật toán Luhn
        checksum = self.luhn_checksum(imei_base[::-1])
        check_digit = (10 - checksum) % 10
        return imei_base + str(check_digit)

    def generate_imsi(self, mcc="310", mnc="260"):
        # MCC mặc định: 310 (USA)
        # MNC mặc định: 260 (T-Mobile USA)
        prefix = mcc + mnc
        remaining_digits = 15 - len(prefix)
        msin = "".join(str(random.randint(0, 9)) for _ in range(remaining_digits))
        return prefix + msin

    def generate_sim_serial(self):
        # MII (viễn thông) + MCC (USA) + MNC (nhà mạng)
        prefix = "89310"  # 89 = Telecom, 310 = US MCC
        # Random phần còn lại để đủ 19 chữ số
        body = "".join(str(random.randint(0, 9)) for _ in range(13))
        return prefix + body

    def generate_android_id(self):
        hex_chars = string.hexdigits.lower()
        return "".join(random.choice(hex_chars[:16]) for _ in range(16))

    def generate_android_mac(self):
        # Byte đầu tiên: phải là locally administered và unicast
        first_byte = random.choice([0x02, 0x06, 0x0A, 0x0E])
        other_bytes = [random.randint(0x00, 0xFF) for _ in range(5)]
        mac_bytes = [first_byte] + other_bytes
        return ":".join(f"{b:02x}" for b in mac_bytes)

    def generate_device_id(self):
        return "".join(random.choices("0123456789abcdef", k=32))

    def generate_coordinates(self, language="en"):
        # Giới hạn vĩ độ và kinh độ của lục địa nước Mỹ
        min_lat, max_lat = 24.396308, 49.384358  # từ Florida đến Bắc Dakota
        min_lon, max_lon = -125.0, -66.93457  # từ California đến Maine
        if language == "vi":
            min_lat, max_lat = 8.18, 23.39  # từ mũi Cà Mau đến cực Bắc Hà Giang
            min_lon, max_lon = 102.14, 109.46  # từ Điện Biên đến đảo Bạch Long Vĩ
        elif language == "tl":  # philippines
            min_lat, max_lat = 4.59, 21.32  # từ đảo Tawi-Tawi đến đảo Batanes
            min_lon, max_lon = (
                116.93,
                126.60,
            )  # từ Palawan đến Đông Samar/Davao Oriental
        lat = random.uniform(min_lat, max_lat)
        lon = random.uniform(min_lon, max_lon)
        return round(lat, 6), round(lon, 6)

    def getListNox(self):
        cmd = f'"{self.file_NoxManager}" list'
        result = self.run_command(cmd)
        result = result[0].split("\n")
        result.pop()  # bỏ phần cuối cùng do rỗng
        result = result[1:]  # bỏ phần đầu tiên do không lấy nox 0
        return result

    def close(self, name=None):
        if name is None:
            name = self.name
        else:
            self.name = name
        cmd = f'"{self.file_NoxManager}" quit -name:{name}'
        result = self.run_command(cmd)

    def checkStatus(self, name=None):
        if name is None:
            name = self.name
        else:
            self.name = name
        cmdGetStatus = f'"{self.file_NoxManager}" adb -name:{self.name} -command:get-state'
        resultGetStatus = self.run_command(cmdGetStatus)
        return resultGetStatus[0].strip()

    def changeInfoTest(self, name=None):
        if name is None:
            name = self.name
        else:
            self.name = name

        cmdConfig = f'"{self.file_NoxManager}" modify -name:{self.name} -pnumber:{self.random_us_phone_number()}'
        self.run_command(cmdConfig)
        time.sleep(0.5)
        cmdConfig = f'"{self.file_NoxManager}" modify -name:{self.name} -imei:{self.generate_imei()}'
        self.run_command(cmdConfig)
        time.sleep(0.5)
        # cmdConfig = f'"{self.file_NoxManager}" modify -name:{self.name} -imsi:{self.generate_imsi()}'
        # self.run_command(cmdConfig)
        # time.sleep(0.5)
        # cmdConfig = f'"{self.file_NoxManager}" modify -name:{self.name} -simserial:{self.generate_sim_serial()}'
        # self.run_command(cmdConfig)
        # time.sleep(0.5)
        # cmdConfig = f'"{self.file_NoxManager}" modify -name:{self.name} -androidid:{self.generate_android_id()}'
        # self.run_command(cmdConfig)
        # time.sleep(0.5)
        # cmdConfig = f'"{self.file_NoxManager}" modify -name:{self.name} -mac:{self.generate_android_mac()}'
        # self.run_command(cmdConfig)

    def random_lat_lng_usa(self):
      """
      Trả về một cặp vĩ độ và kinh độ ngẫu nhiên trong phạm vi nước Mỹ (lục địa).
      """
      # Phạm vi vĩ độ và kinh độ gần đúng của lục địa Mỹ
      lat_min, lat_max = 24.396308, 49.384358  # từ Florida đến biên giới Canada
      lng_min, lng_max = -125.0, -66.93457     # từ California đến Maine

      lat = round(random.uniform(lat_min, lat_max), 6)
      lng = round(random.uniform(lng_min, lng_max), 6)

      return lat, lng


if __name__ == "__main__":
    


    nox = NoxPlayer()
    nox.createNox()
    nox.startNox()