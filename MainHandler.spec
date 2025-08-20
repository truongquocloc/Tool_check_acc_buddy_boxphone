# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['MainHandler.py'],
    pathex=[],
    binaries=[],
    datas=[('C:\\Users\\ADMIN\\AppData\\Local\\Programs\\Python\\Python312\\Lib\\site-packages\\uiautomator2\\assets\\u2.jar', 'uiautomator2/assets'),
    ('C:\\Users\\ADMIN\\AppData\\Local\\Programs\\Python\\Python312\\Lib\\site-packages\\uiautomator2\\assets\\app-uiautomator.apk', 'uiautomator2/assets'),
    ('C:/Users/ADMIN/AppData/Local/Programs/Python/Python312/Lib/site-packages/emulator/sed', 'emulator/sed')],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='MainHandler',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
