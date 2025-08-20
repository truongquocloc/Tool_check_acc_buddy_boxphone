
import emulator

class LDPlayer:
  def __init__(self):
    self.pathLDPlayer = 'C:\\leidian\\LDPlayer9'
    self.ld = emulator.LDPlayer(ldplayer_dir=self.pathLDPlayer)

  def getListSerialRunning(self):
    listLD = self.ld.emulators
    output = []
    for em in listLD:
      if em.is_running():
        serial = em._run_adb("get-serialno").strip()
        output.append(serial)
    return output




if __name__ == '__main__':
  ld = LDPlayer()
  print(ld.getListSerialRunning())