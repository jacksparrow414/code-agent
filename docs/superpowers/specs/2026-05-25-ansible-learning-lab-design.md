---
name: ansible-learning-lab-design
description: Ansible 学习示例工程完整设计方案 — 使用 adt + Poetry + VS Code + Molecule 的标准化项目
metadata:
  type: project
---

# Ansible Learning Lab — 设计方案

## 目标

创建一个生产级的 Ansible 学习参考工程，覆盖进阶到高级特性，使用现代化的工具链（adt、Poetry、VS Code、Molecule）。

## 环境架构

### 本地预装工具（全局）

| 工具 | 用途 | 安装方式 |
|------|------|----------|
| Python 3.11+ | 运行环境 | 官网/包管理器 |
| Poetry | Python 依赖与虚拟环境管理 | `pipx install poetry` / `brew install poetry` |
| Docker Desktop | Molecule 测试目标节点 + 本地演示多节点环境 | 官网安装 |
| VS Code | IDE | 官网安装 |

### Poetry 虚拟环境内隔离安装

所有 Ansible 相关工具通过 `poetry install` 安装到项目虚拟环境，不污染全局 Python：

- `ansible-core` / `ansible`
- `ansible-dev-tools`（adt）
- `molecule` + `molecule-plugins[docker]`
- `ansible-lint`
- `yamllint`
- `pre-commit`

### Docker 容器角色

Docker 不运行 Ansible 控制端，仅作为**被管理的目标节点**：

1. **Molecule 测试**：每个 role 的 Molecule 自动创建/销毁独立容器，无需手动管理
2. **本地演示**：`tests/docker-compose.yml` 启动多节点容器模拟真实基础设施

多节点环境设计（docker-compose）：
- `web-01`、`web-02`：演示负载均衡场景下的多节点部署
- `db-01`：演示数据库独立配置

## 项目目录结构

```text
ansible-learning-lab/
├── .vscode/
│   ├── extensions.json         # 推荐插件：redhat.ansible, redhat.vscode-yaml, ms-python.python
│   ├── settings.json           # Ansible Python 解释器指向 Poetry venv，保存时自动 lint
│   └── tasks.json              # 快捷任务：ansible-playbook, molecule test, ansible-lint
├── .yamlint.yml                # YAML 格式规则
├── .ansible-lint               # Ansible 编码规范（profile: production）
├── .pre-commit-config.yaml     # Git 提交前自动跑 lint
├── pyproject.toml              # Poetry 依赖 + 工具配置
├── poetry.lock                 # 锁定依赖版本
├── ansible.cfg                 # Ansible 全局配置
├── tests/
│   └── docker-compose.yml      # 本地演示多节点环境（web-01, web-02, db-01）
├── scripts/
│   └── ci-local.sh             # 本地一键运行全部 lint + Molecule 测试
├── inventory/
│   ├── docker.yml              # 指向 Docker 容器的静态 inventory
│   └── dynamic/                # 动态 inventory 脚本示例
├── group_vars/                 # 主机组变量
├── host_vars/                  # 主机变量
├── playbooks/
│   ├── site.yml                # 主入口 playbook
│   ├── deploy_web.yml          # 部署 Web 服务
│   └── setup_database.yml      # 数据库配置
└── roles/
    ├── common/
    ├── nginx/
    ├── mysql/
    └── app_deploy/
```

## Roles 设计

### common — 系统基础
- 更新 apt cache，安装常用工具（curl, vim, htop, python3-pip）
- 配置时区、NTP
- 创建部署用户组
- **学习点**：变量优先级、条件判断（`when`）、循环（`loop`）

### nginx — Web 服务器
- 安装 Nginx
- 从 template 生成站点配置（Jinja2）
- 配置 SSL 证书路径（placeholder）
- handlers：配置变更后自动 reload
- **学习点**：templates、handlers、notify

### mysql — 数据库
- 安装 MySQL Server
- 配置 root 密码（Ansible Vault 加密）
- 创建应用数据库和用户
- **学习点**：Vault 加密、`no_log`、服务管理

### app_deploy — 应用部署（综合演示）
- 依赖：common + nginx + mysql
- 部署一个 Python Flask 应用
- 配置 systemd service
- **学习点**：role 依赖、变量传递、自定义 filter、动态 inventory 调用

每个 role 标准结构：
```text
roles/<name>/
├── defaults/main.yml      # 默认变量（最低优先级）
├── vars/main.yml          # role 内变量
├── tasks/main.yml         # 主任务入口
├── handlers/main.yml      # 事件处理器
├── templates/             # Jinja2 模板
├── files/                 # 静态文件
├── molecule/default/      # Molecule 测试
│   ├── molecule.yml       # 平台/驱动配置
│   ├── converge.yml       # 收敛测试
│   └── verify.yml         # 验证断言
└── README.md              # role 说明文档
```

## 编码规范检测

三层检测机制：

1. **ansible-lint**（`.ansible-lint`，profile: production）
2. **yamllint**（`.yamllint.yml`，行长度限制 120）
3. **pre-commit**（`.pre-commit-config.yaml`，含 ansible-lint、yamllint、trailing-whitespace、end-of-file-fixer）

VS Code 集成：
- 保存时自动触发 ansible-lint
- YAML 文件自动格式化
- Terminal 中 `poetry run ansible-lint` / `poetry run yamllint .` / `poetry run pre-commit run --all-files`

## 测试策略

每个 role 配套 Molecule 测试（Docker driver）：

| 层级 | 目的 |
|------|------|
| 收敛测试（converge.yml） | 运行 role，验证 playbook 无报错 |
| 幂等测试（Molecule 内置） | 第二次运行 changed=0 |
| 验证测试（verify.yml） | 断言服务状态、端口监听、配置文件内容 |

运行方式：
```bash
cd roles/nginx && poetry run molecule test    # 单个 role
poetry run ./scripts/ci-local.sh               # 全部 roles + lint
```

## CI/CD

**不使用 GitHub Actions**，质量保证完全在本地完成：

- `pre-commit` 在 Git 提交前自动拦截问题
- `scripts/ci-local.sh` 一键跑完全部检查（lint + 全 roles Molecule）
- 可在 `pyproject.toml` 中配置 `poetry run ci` 快捷命令

## README 关键章节

README 需包含：
1. **项目简介**：这是什么、覆盖哪些特性
2. **环境要求**：Python 3.11+、Poetry、Docker Desktop、VS Code（推荐）
3. **快速开始**：clone → `poetry install` → `poetry shell` → 验证工具链 → 启动 Docker 环境 → 运行 playbook
4. **VS Code 配置说明**：安装推荐扩展、自动识别 Poetry venv
5. **目录结构说明**
6. **编码规范**：如何运行 lint、pre-commit 安装方式
7. **测试**：如何运行 Molecule 测试
8. **Features 速查**：每个 role 对应的学习点

## 排除项（YAGNI）

以下功能明确不包含在本项目范围内：
- GitHub Actions CI/CD
- Ansible Collection 封装（使用标准项目结构而非 collection）
- 云平台资源管理（AWS/GCP 等）
- Kubernetes 编排
- 自定义 Ansible 模块开发（仅展示 filter 插件）
- 生产环境直接可用性（仅作为学习参考）
