# 常见问题排查

## 无法访问 http://49.234.30.133:3000

按以下顺序逐项检查：

### 1. 检查容器是否运行

```bash
ssh -i ~/.ssh/id_rsa_workbuddy root@49.234.30.133 "docker ps --filter name=gitea"
```

如果没有输出，说明容器未运行，需要启动：
```bash
ssh -i ~/.ssh/id_rsa_workbuddy root@49.234.30.133 "cd /opt/gitea && docker compose up -d"
```

### 2. 检查端口监听

```bash
ssh -i ~/.ssh/id_rsa_workbuddy root@49.234.30.133 "ss -tlnp | grep 3000"
```

如果没有输出，检查 Gitea 配置和容器端口映射。

### 3. 检查服务器防火墙（iptables）

```bash
ssh -i ~/.ssh/id_rsa_workbuddy root@49.234.30.133 "iptables -L INPUT -n | grep 3000"
```

如果没有规则，添加：
```bash
ssh -i ~/.ssh/id_rsa_workbuddy root@49.234.30.133 "iptables -I INPUT -p tcp --dport 3000 -j ACCEPT && iptables-save > /etc/iptables/rules.v4"
```

### 4. 检查腾讯云安全组

登录腾讯云控制台 → 轻量应用服务器 → 防火墙，确认 TCP 3000 端口已开放。

或使用 API 脚本查看：
```bash
python "scripts/tencent_lighthouse.py" describe
```

### 5. 查看容器日志

```bash
ssh -i ~/.ssh/id_rsa_workbuddy root@49.234.30.133 "docker logs gitea --tail 50"
```

查看是否有错误信息。

---

## Git 推送失败

### HTTP 403 Forbidden

**原因**：用户名或密码错误

**解决**：
- 确认用户名：`admin`
- 确认密码：`wang2065651`
- 或使用 token 认证（推荐）

### SSH Connection refused

**原因**：SSH 端口错误（Gitea SSH 端口是 222，不是 22）

**解决**：
```bash
# 正确的 SSH URL 格式
git remote set-url origin ssh://git@49.234.30.133:222/用户名/仓库名.git
```

### Permission denied (publickey)

**原因**：SSH 密钥未添加到 Gitea

**解决**：
1. 登录 Gitea → 右上角头像 → Settings → SSH Keys
2. 添加本地 `~/.ssh/id_rsa_workbuddy.pub` 的内容

### Permission denied (HTTP)

**原因**：用户没有推送权限

**解决**：
- 确认仓库权限设置
- 确认使用的是管理员账号 `admin`

---

## 服务器磁盘空间不足

```bash
# 查看磁盘使用
ssh -i ~/.ssh/id_rsa_workbuddy root@49.234.30.133 "df -h"

# 清理 Docker 镜像
ssh -i ~/.ssh/id_rsa_workbuddy root@49.234.30.133 "docker system prune -a"

# 查看大文件
ssh -i ~/.ssh/id_rsa_workbuddy root@49.234.30.133 "du -sh /opt/gitea/data/* | sort -rh | head -10"
```

---

## Docker 服务异常

```bash
# 重启 Docker 服务
ssh -i ~/.ssh/id_rsa_workbuddy root@49.234.30.133 "systemctl restart docker"

# 查看 Docker 状态
ssh -i ~/.ssh/id_rsa_workbuddy root@49.234.30.133 "systemctl status docker"

# 查看 Docker 日志
ssh -i ~/.ssh/id_rsa_workbuddy root@49.234.30.133 "journalctl -u docker --tail 50"
```
