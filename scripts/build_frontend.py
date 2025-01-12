import os
import subprocess
import shutil


def build_frontend():
    # 进入前端目录
    os.chdir('ncepu_front')
    # 安装依赖
    subprocess.run(['pnpm', 'install'], check=True)
    # 构建前端项目
    subprocess.run(['pnpm', 'run', 'build'], check=True)
    
    # 设置目录路径
    dist_dir = 'dist'
    static_dir = '../static'
    templates_dir = '../templates'
    
    # 确保目标目录存在
    os.makedirs(static_dir, exist_ok=True)
    os.makedirs(templates_dir, exist_ok=True)
    
    # 清理旧文件
    if os.path.exists(static_dir):
        shutil.rmtree(static_dir)
    
    # 创建静态目录
    os.makedirs(static_dir)
    
    # 只复制 assets 目录到 static 目录
    assets_src = os.path.join(dist_dir, 'assets')
    assets_dst = os.path.join(static_dir, 'assets')
    if os.path.exists(assets_src):
        shutil.copytree(assets_src, assets_dst)
    
    # 复制 index.html 到模板目录
    shutil.copy2(os.path.join(dist_dir, 'index.html'), os.path.join(templates_dir, 'index.html'))
    
    print("Frontend build completed!")


if __name__ == '__main__':
    build_frontend()
