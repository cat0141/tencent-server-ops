# 服务器基本信息与 SSH 配置

## 服务器基本信息

| 项目 | 值 |
|------|-----|
| 公网 IP | 49.234.30.133 |
| SSH 端口 | 22（外部）→ 服务器 SSH |
| 操作系统 | TencentOS Server 4 |
| 内存 | 3.6 GB |
| 磁盘 | 40 GB（已用 28 GB） |
| Docker 版本 | 29.3.1 |
| Docker Compose 版本 | 2.30.3 |
| 实例 ID | lhins-af45xpk6 |
| 区域 | ap-shanghai |

## SSH 免密登录配置

### 1. 生成密钥对（本地）

```bash
ssh-keygen -t rsa -b 4096 -f ~/.ssh/id_rsa_workbuddy -N "" -C "workbuddy@sandbox"
cat ~/.ssh/id_rsa_workbuddy.pub
```

### 2. 将公钥添加到服务器

登录服务器后执行：

```bash
mkdir -p ~/.ssh
echo "ssh-rsa AAA... workbuddy@sandbox" >> ~/.ssh/authorized_keys
chmod 700 ~/.ssh
chmod 600 ~/.ssh/authorized_keys
```

### 3. 验证免密登录

```bash
ssh -i ~/.ssh/id_rsa_workbuddy root@49.234.30.133 "hostname"
```

## Gitea 部署说明

### 1. 创建目录和配置

```bash
ssh root@49.234.30.133
mkdir -p /opt/gitea/data
```

### 2. 写入 docker-compose.yml

```bash
cat > /opt/gitea/docker-compose.yml << 'EOF'
services:
  gitea:
    image: gitea/gitea:latest
    container_name: gitea
    restart: always
    environment:
      - USER_UID=1000
      - USER_GID=1000
      - GITEA__database__DB_TYPE=sqlite3
    volumes:
      - /opt/gitea/data:/data
      - /etc/timezone:/etc/timezone:ro
      - /etc/localtime:/etc/localtime:ro
    ports:
      - "3000:3000"
      - "222:22"
    networks:
      - gitea-net

networks:
  gitea-net:
    driver: bridge
EOF
```

### 3. 启动服务

```bash
cd /opt/gitea
docker compose pull
docker compose up -d
```

### 4. 验证运行状态

```bash
docker ps --filter name=gitea
curl -s -o /dev/null -w '%{http_code}\n' http://localhost:3000
docker logs gitea --tail 10
```

## Gitea 目录结构

```
/opt/gitea/
├── docker-compose.yml    # Gitea 容器配置
└── data/                # Gitea 数据持久化目录
    ├── gitea/           # 配置文件
    │   └── conf/
    │       └── app.ini  # Gitea 主配置
    ├── git/              # Git 仓库数据
    └── ssh/              # SSH 密钥
```

## 常用运维命令

### 查看 Gitea 日志

```bash
ssh root@49.234.30.133 "docker logs gitea --tail 50"
```

### 重启 Gitea

```bash
ssh root@49.234.30.133 "cd /opt/gitea && docker compose restart"
```

### 备份 Gitea 数据

```bash
# 备份到本地
scp -r -i ~/.ssh/id_rsa_workbuddy root@49.234.30.133:/opt/gitea/data ./gitea-backup-$(date +%Y%m%d)/

# 在服务器上打包
ssh root@49.234.30.133 "cd /opt/gitea && tar -czf /tmp/gitea-backup-$(date +%Y%m%d).tar.gz data/"
```

### 升级 Gitea

```bash
ssh root@49.234.30.133 "cd /opt/gitea && docker compose pull && docker compose up -d"
```

## 相关文档

- Gitea 官方文档：https://docs.gitea.com/
- 腾讯云轻量服务器 API：https://cloud.tencent.com/document/product/1207/44341
- Docker 官方文档：https://docs.docker.com/
