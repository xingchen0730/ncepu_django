# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(
    ['manage.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('ncepu_django', 'ncepu_django'),
        ('static', 'static'),
        ('templates', 'templates'),
        ('users', 'users'),
    ],
    hiddenimports=[
        'django',
        'ncepu_django',
        'django.middleware',
        'django.template.defaulttags',
        'django.template.loader_tags',
        'users',
        'users.apps',
        'users.models',
        'users.views',
        'users.serializers',
        'rest_framework',
        'rest_framework_simplejwt',
        'rest_framework_simplejwt.token_blacklist',
        'rest_framework_simplejwt.serializers',
        'rest_framework_simplejwt.tokens',
        'rest_framework_simplejwt.views',
        'rest_framework_simplejwt.authentication',
        'rest_framework_simplejwt.backends',
        'rest_framework_simplejwt.settings',
        'rest_framework_simplejwt.state',
        'corsheaders',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='ncepu_django',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
) 