# Gitea 使用说明

## 首次访问配置

浏览器打开：**http://49.234.30.133:3000**

首次安装页面设置：
- 数据库类型：SQLite3（默认）
- SSH 域名：`49.234.30.133`
- SSH 端口：`222`
- HTTP 端口：`3000`
- 应用 URL：`http://49.234.30.133:3000/`
- 设置管理员账号和密码

管理员账号：`admin`，密码：`wang2065651`

## 创建仓库

1. 登录后点击右上角 `+` → `New Repository`
2. 填写仓库名称、描述
3. 选择可见性（Private/Public）
4. 点击 `Create Repository`

## 本地推送到 Gitea

### 方式一：HTTP（推荐）

```bash
git remote add origin http://49.234.30.133:3000/用户名/仓库名.git
git push -u origin main
# 如需输入密码，使用 admin / wang2065651
```

### 方式二：SSH

```bash
git remote add origin ssh://git@49.234.30.133:222/用户名/仓库名.git
git push -u origin main
```

**注意**：Gitea SSH 端口是 `222`，不是标准的 `22`。

## 从 Gitea 克隆

```bash
# HTTP 方式
git clone http://49.234.30.133:3000/用户名/仓库名.git

# SSH 方式
git clone ssh://git@49.234.30.133:222/用户名/仓库名.git
```

## Git 推送失败排查

- **HTTP 403**：检查用户名/密码是否正确（admin / wang2065651）
- **SSH Connection refused**：检查 SSH 端口是否为 222（不是 22）
- **Permission denied**：检查仓库权限，确认用户有推送权限
