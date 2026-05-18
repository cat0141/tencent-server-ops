---
name: tencent-server-ops
description: >
  腾讯云轻量服务器操作 skill，覆盖 SSH 登录、代码同步、服务管理、日志查看、防火墙规则管理。
  当用户说"登录服务器"、"更新代码到服务器"、"重启服务"、"查看日志"、"开放端口"、"防火墙规则"等，
  或者需要在腾讯云服务器（49.234.30.133）上执行任何操作时触发此 skill。
agent_created: true
---

# 腾讯云服务器操作 Skill

## 概述

本 skill 管理部署在腾讯云轻量服务器（49.234.30.133）上的服务，主要覆盖：
- SSH 登录与免密配置
- Gitea / Docker 服务管理
- 防火墙规则（iptables + 腾讯云 API）
- 代码推送到 Gitea
- 常用运维与问题排查

## 引用文档

| 文档 | 内容 |
|------|------|
| `references/server-config.md` | 服务器基本信息、SSH 配置、Gitea 部署说明 |
| `references/firewall.md` | 防火墙规则管理（iptables + 腾讯云 API） |
| `references/gitea-usage.md` | Gitea 使用说明（创建仓库、推送、克隆） |
| `references/troubleshooting.md` | 常见问题排查步骤 |

## 脚本工具

| 脚本 | 用途 |
|------|------|
| `scripts/tencent_lighthouse.py` | 腾讯云 API 封装（TC3 签名），查实例、管理防火墙规则 |

## 工作流程

### 登录服务器

1. 优先使用免密登录：`ssh -i ~/.ssh/id_rsa_workbuddy root@49.234.30.133`
2. 若免密失败，使用密码登录：`ssh root@49.234.30.133`（密码 Wang2065651）
3. 如需重新配置免密，参考 `references/server-config.md` 第二节

### 管理服务（Gitea / Docker）

1. 登录服务器
2. 执行对应命令（重启、查看日志、升级等）
3. 参考 `references/server-config.md` 第六节获取具体命令

### 管理防火墙规则

1. 优先使用 API 脚本：`python scripts/tencent_lighthouse.py create_firewall --port <端口> --protocol TCP`
2. 或登录服务器直接操作 iptables
3. 参考 `references/firewall.md` 获取完整说明

### 推送代码到 Gitea

1. 确认本地仓库已 `git init`
2. 设置 remote：`git remote add origin http://49.234.30.133:3000/admin/<仓库名>.git`
3. 推送：`git push -u origin main`
4. 参考 `references/gitea-usage.md` 获取详细说明

### 问题排查

1. 无法访问服务 → 参考 `references/troubleshooting.md` 第一节
2. Git 推送失败 → 参考 `references/troubleshooting.md` 第二节
3. 按步骤逐项检查，定位问题后执行对应修复操作
