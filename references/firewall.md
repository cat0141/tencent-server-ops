# 防火墙规则管理

服务器有**双重防火墙**：服务器本地 iptables + 腾讯云安全组。

## 已开放端口

| 端口 | 用途 |
|------|------|
| 22 | Linux SSH 登录 |
| 222 | Gitea SSH 访问（容器映射） |
| 3000 | Gitea Web 访问 |
| 80 | Dify HTTP（计划中） |
| 443 | Dify HTTPS（计划中） |

## 服务器本地防火墙（iptables）

```bash
# 查看规则
ssh -i ~/.ssh/id_rsa_workbuddy root@49.234.30.133 "iptables -L INPUT -n"

# 开放端口
ssh -i ~/.ssh/id_rsa_workbuddy root@49.234.30.133 "iptables -I INPUT -p tcp --dport 3000 -j ACCEPT"
ssh -i ~/.ssh/id_rsa_workbuddy root@49.234.30.133 "iptables -I INPUT -p tcp --dport 222 -j ACCEPT"

# 保存规则（重启后生效）
ssh -i ~/.ssh/id_rsa_workbuddy root@49.234.30.133 "iptables-save > /etc/iptables/rules.v4"
```

## 腾讯云安全组（API 管理）

使用 `scripts/tencent_lighthouse.py` 调用腾讯云 API 管理防火墙规则。

### 脚本说明

| 项目 | 值 |
|------|-----|
| 脚本路径 | `scripts/tencent_lighthouse.py` |
| 环境变量 | `TENCENT_SECRET_ID` / `TENCENT_SECRET_KEY` |
| 实例 ID | `lhins-af45xpk6` |
| 区域 | `ap-shanghai` |

### 使用方法

```bash
# 查看实例信息和防火墙规则
python "scripts/tencent_lighthouse.py" describe

# 添加防火墙规则（开放端口）
python "scripts/tencent_lighthouse.py" create_firewall --port 3000 --protocol TCP --description "Gitea Web"
python "scripts/tencent_lighthouse.py" create_firewall --port 222 --protocol TCP --description "Gitea SSH"

# 添加多个端口
python "scripts/tencent_lighthouse.py" create_firewall --port 8080 --protocol TCP --description "New Service"
```

### 脚本功能

- 自动遍历所有区域查找实例（按公网 IP 匹配）
- 封装 TC3-HMAC-SHA256 签名逻辑，无需手动构造请求
- 支持查询、添加防火墙规则
