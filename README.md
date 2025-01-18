# NCEPU Django Project

## 安装依赖

1. 后端依赖：

   ```bash
   poetry install
   ```

2. 前端依赖：
   ```bash
   cd frontend
   npm install
   ```

## 构建说明

1. 只构建前端：

   ```bash
   poetry run build-frontend
   ```

2. 只构建后端：

   ```bash
   poetry run build-backend
   ```

3. 构建整个项目：
   ```bash
   poetry run build
   ```

## 运行方式

1. 开发环境：

   ```bash
   # 前端开发服务器
   cd frontend
   npm run serve

   # 后端开发服务器
   poetry run python manage.py runserver

   poetry run daphne -b 0.0.0.0 -p 8000 ncepu_django.asgi:application
   ```

2. 生产环境：

   ```bash
   # Windows
   dist\ncepu_django.exe runserver 0.0.0.0:8000

   # Linux/Mac
   ./dist/ncepu_django runserver 0.0.0.0:8000
   ```

## 数据库配置

2. 创建数据库：

```sql
CREATE DATABASE ncepu_django CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

3. 初始化数据库：

   ```bash
   poetry run python manage.py makemigrations algorithms

   poetry run python manage.py migrate django_apscheduler

   poetry run python manage.py migrate
   ```

4. 创建管理员用户：
   ```bash
   poetry run create-admin
   ```

## API 接口

### 认证接口

- 登录获取 Token：

  ```bash
  POST /api/token/
  {
    "username": "admin",
    "password": "123456"
  }
  ```

- 刷新 Token：
  ```bash
  POST /api/token/refresh/
  {
    "refresh": "your_refresh_token"
  }
  ```

### 用户接口

- 获取当前用户信息：

  ```bash
  GET /api/users/me/
  Header: Authorization: Bearer your_access_token
  ```

- 用户列表：

  ```bash
  GET /api/users/
  Header: Authorization: Bearer your_access_token
  ```

- 创建用户：

  ```bash
  POST /api/users/
  Header: Authorization: Bearer your_access_token
  {
    "username": "test",
    "password": "123456",
    "email": "test@example.com",
    "mobile": "13800138001"
  }
  ```

- 更新用户：

  ```bash
  PUT /api/users/{id}/
  Header: Authorization: Bearer your_access_token
  {
    "email": "new_email@example.com",
    "mobile": "13800138002"
  }
  ```

- 删除用户：
  ```bash
  DELETE /api/users/{id}/
  Header: Authorization: Bearer your_access_token
  ```
