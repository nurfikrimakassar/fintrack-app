# fintrack.spec
block_cipher = None

a = Analysis(
    ['main.py'],
    pathex=['.'],
    binaries=[],
    datas=[
        ('core/*.py', 'core'),
        ('ui/*.py', 'ui'),
        ('fintrack.db', '.'),       # include database
    ],
    hiddenimports=[
        'PyQt5',
        'PyQt5.QtCore',
        'PyQt5.QtGui',
        'PyQt5.QtWidgets',
        'PyQt5.QtCharts',           # kalau pakai charts
        'reportlab',
        'reportlab.lib',
        'reportlab.lib.pagesizes',
        'reportlab.platypus',
        'sqlite3',
    ],
    hookspath=[],
    runtime_hooks=[],
    excludes=[],
    cipher=block_cipher,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz, a.scripts, [],
    exclude_binaries=True,
    name='Fintrack',
    debug=False,
    strip=False,
    upx=True,
    console=False,          # tidak muncul terminal saat dibuka
)

coll = COLLECT(
    exe, a.binaries, a.zipfiles, a.datas,
    strip=False,
    upx=True,
    name='Fintrack',
)

app = BUNDLE(
    coll,
    name='Fintrack.app',
    icon=None,                      # ganti 'icon.icns' kalau punya icon
    bundle_identifier='com.fintrack.app',
    info_plist={
        'NSHighResolutionCapable': True,
        'CFBundleShortVersionString': '1.0.0',
        'CFBundleName': 'Fintrack',
    },
)