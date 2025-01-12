import subprocess


def build_all():
    # 构建前端
    print("Building frontend...")
    subprocess.run(['poetry', 'run', 'build-frontend'], check=True)
    # 构建后端
    print("Building backend...")
    subprocess.run(['poetry', 'run', 'build-backend'], check=True)
    print("Build completed!")


if __name__ == '__main__':
    build_all()
