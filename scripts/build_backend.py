import subprocess


def build_backend():
    # 收集静态文件
    subprocess.run(['python', 'manage.py', 'collectstatic', '--noinput'], check=True)
    # 使用PyInstaller打包
    subprocess.run(['pyinstaller', 'pyinstaller.spec'], check=True)
    print("Backend build completed!")


if __name__ == '__main__':
    build_backend()
