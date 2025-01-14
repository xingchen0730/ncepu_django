# NCEPU Django API 文档

## 基础信息

- 基础 URL: `http://localhost:8000`
- 所有请求和响应均使用 JSON 格式
- 认证使用 Bearer Token 方式
- 所有时间格式为: `YYYY-MM-DD HH:mm:ss`

## 认证接口

### 用户登录

```http
POST /api/users/login/

Request:
{
    "username": "admin",
    "password": "123456"
}

Response: 200 OK
{
    "user": {
        "id": 1,
        "username": "admin",
        "email": "admin@example.com",
        "mobile": "13800138000",
        "is_active": true,
        "created_at": "2024-03-15 10:00:00"
    },
    "tokens": {
        "access": "eyJ0eXAiOiJKV1QiLCJhbGc...",  // 访问令牌
        "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."  // 刷新令牌
    }
}

Error Response: 401 Unauthorized
{
    "detail": "用户名或密码错误"
}
```

### 获取访问令牌

```http
POST /api/token/

Request:
{
    "username": "admin",
    "password": "123456"
}

Response: 200 OK
{
    "access": "eyJ0eXAiOiJKV1QiLCJhbGc...",  // 访问令牌
    "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."  // 刷新令牌
}
```

### 刷新访问令牌

```http
POST /api/token/refresh/

Request:
{
    "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."  // 刷新令牌
}

Response: 200 OK
{
    "access": "eyJ0eXAiOiJKV1QiLCJhbGc..."  // 新的访问令牌
}
```

## 用户接口

所有用户接口都需要在请求头中包含有效的访问令牌：

```
Authorization: Bearer eyJ0eXAiOiJKV1QiLCJhbGc...
```

### 获取当前用户信息

```http
GET /api/users/me/

Response: 200 OK
{
    "id": 1,
    "username": "admin",
    "email": "admin@example.com",
    "mobile": "13800138000",
    "is_active": true,
    "created_at": "2024-03-15 10:00:00"
}
```

### 获取用户列表

```http
GET /api/users/

Parameters:
- page: 页码（默认1）
- page_size: 每页数量（默认10）

Response: 200 OK
{
    "count": 100,
    "next": "http://localhost:8000/api/users/?page=2",
    "previous": null,
    "results": [
        {
            "id": 1,
            "username": "admin",
            "email": "admin@example.com",
            "mobile": "13800138000",
            "is_active": true,
            "created_at": "2024-03-15 10:00:00"
        },
        // ...更多用户
    ]
}
```

### 获取特定用户信息

```http
GET /api/users/{id}/

Response: 200 OK
{
    "id": 1,
    "username": "admin",
    "email": "admin@example.com",
    "mobile": "13800138000",
    "is_active": true,
    "created_at": "2024-03-15 10:00:00"
}
```

### 创建新用户

```http
POST /api/users/

Request:
{
    "username": "newuser",
    "password": "123456",
    "email": "newuser@example.com",
    "mobile": "13800138001"
}

Response: 201 Created
{
    "id": 2,
    "username": "newuser",
    "email": "newuser@example.com",
    "mobile": "13800138001",
    "is_active": true,
    "created_at": "2024-03-15 11:00:00"
}
```

### 更新用户信息

```http
PUT /api/users/{id}/

Request:
{
    "email": "updated@example.com",
    "mobile": "13800138002"
}

Response: 200 OK
{
    "id": 2,
    "username": "newuser",
    "email": "updated@example.com",
    "mobile": "13800138002",
    "is_active": true,
    "created_at": "2024-03-15 11:00:00"
}
```

### 部分更新用户信息

```http
PATCH /api/users/{id}/

Request:
{
    "email": "updated@example.com"
}

Response: 200 OK
{
    "id": 2,
    "username": "newuser",
    "email": "updated@example.com",
    "mobile": "13800138001",
    "is_active": true,
    "created_at": "2024-03-15 11:00:00"
}
```

### 删除用户

```http
DELETE /api/users/{id}/

Response: 204 No Content
```

## 错误响应

所有接口在发生错误时会返回相应的 HTTP 状态码和错误信息：

### 认证错误

```http
Response: 401 Unauthorized
{
    "detail": "认证令牌无效或已过期"
}
```

### 权限错误

```http
Response: 403 Forbidden
{
    "detail": "您没有执行该操作的权限"
}
```

### 请求错误

```http
Response: 400 Bad Request
{
    "field_name": [
        "错误描述"
    ]
}
```

### 资源不存在

```http
Response: 404 Not Found
{
    "detail": "未找到"
}
```

## 注意事项

1. 访问令牌有效期为 1 小时
2. 刷新令牌有效期为 1 天
3. 所有时间都使用系统默认时区（Asia/Shanghai）
4. 用户密码在传输和存储时都会进行加密
5. 手机号必须是 11 位有效的中国大陆手机号
6. 分页默认每页 10 条记录

## 算法接口

### 算法管理

#### 获取算法列表

```http
GET /api/algorithm/
```

#### 按名称搜索算法

```http
GET /api/algorithm/list_by_name/?name=算法名称
```

#### 获取单个算法

```http
GET /api/algorithm/{id}/
```

#### 创建算法

```http
POST /api/algorithm/
Content-Type: application/json

{
    "name": "算法名称",
    "library_location": "/path/to/library",
    "parameter_json": [
        {
            "name": "参数名",
            "type": "参数类型",
            "description": "参数描述"
        }
    ],
    "result_json": [
        {
            "name": "返回值名",
            "type": "返回值类型",
            "description": "返回值描述"
        }
    ],
    "description": "算法描述"
}
```

#### 更新算法

```http
PUT /api/algorithm/{id}/
Content-Type: application/json

{
    "name": "新算法名称",
    "description": "新描述"
}
```

#### 删除算法

```http
DELETE /api/algorithm/{id}/
```

### 算法结果

#### 获取结果列表

```http
GET /api/algorithm-result/
```

#### 获取单个结果

```http
GET /api/algorithm-result/{id}/
```

#### 获取算法最新结果

```http
GET /api/algorithm-result/latest/?algorithm_id={id}
```

#### 创建算法结果

```http
POST /api/algorithm-result/
Content-Type: application/json

{
    "algorithm": 1,
    "algorithm_name": "算法名称",
    "parameter_json": {
        "param1": "value1",
        "param2": "value2"
    },
    "result_json": {
        "result1": "value1",
        "result2": "value2"
    }
}
```

#### 更新算法结果

```http
PUT /api/algorithm-result/{id}/
Content-Type: application/json

{
    "parameter_json": {
        "param1": "new_value1"
    },
    "result_json": {
        "result1": "new_value1"
    }
}
```

#### 删除算法结果

```http
DELETE /api/algorithm-result/{id}/
```

### 查询参数

- 分页：

  ```
  ?page=1&page_size=10
  ```

- 排序：

  ```
  ?ordering=created_at          # 升序
  ?ordering=-created_at         # 降序
  ```

- 搜索：

  ```
  ?search=关键词               # 在name和description中搜索
  ```

- 过滤：
  ```
  ?name=算法名称              # 精确匹配算法名称
  ?algorithm_id=1            # 按算法ID过滤结果
  ?algorithm_name=算法名称    # 按算法名称过滤结果
  ```

### 响应格式

#### 成功响应

```json
{
    "count": 100,
    "next": "http://api/algorithm/?page=2",
    "previous": null,
    "results": [
        {
            "id": 1,
            "name": "算法名称",
            "library_location": "/path/to/library",
            "parameter_json": [...],
            "result_json": [...],
            "description": "算法描述",
            "created_at": "2024-03-15 10:00:00",
            "updated_at": "2024-03-15 10:00:00"
        }
    ]
}
```

#### 错误响应

```json
{
  "detail": "错误信息"
}
```
