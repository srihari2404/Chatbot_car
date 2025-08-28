# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['D:/Project_car/app.py'],
    pathex=[],
    binaries=[],
    datas=[('D:/Project_car/templates', 'templates'), ('D:/Project_car/car_issues.xlsx', '.')],
    hiddenimports=['imagecodecs._shared', 'imagecodecs._imcd', 'openpyxl'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['skimage', 'jedi', 'psutil', 'ipython', 'tcl', 'tcl8', 'tkinter', 'scipy.lib.lapack.flapack', 'PyQt5.QtSql', 'sqlite3', 'PyQt5.QtNetwork', 'numpy.core._dotblas', 'PyQt5.QtScript', 'PyQt5', 'tornado', 'notebook', 'zmq', 'share', 'win32com', 'pandas'],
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
    name='app',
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
