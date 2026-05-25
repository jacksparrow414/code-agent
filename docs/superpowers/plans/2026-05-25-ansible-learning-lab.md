# Ansible Learning Lab Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a production-grade Ansible learning project with adt, Poetry, VS Code, Molecule, and Docker-based multi-node testing.

**Architecture:** Use Poetry for Python environment isolation, Docker containers as target nodes, Molecule for role testing, and pre-commit/ansible-lint/yamllint for code quality. No GitHub Actions — all CI runs locally.

**Tech Stack:** Ansible, Poetry, Docker, Molecule, VS Code, pre-commit, ansible-lint, yamllint

---

## File Map

| File | Purpose |
|------|---------|
| `pyproject.toml` | Poetry dependencies and tool configurations |
| `poetry.lock` | Locked dependency versions (generated) |
| `ansible.cfg` | Ansible global settings |
| `.vscode/extensions.json` | Recommended VS Code extensions |
| `.vscode/settings.json` | VS Code Ansible/Python settings |
| `.vscode/tasks.json` | VS Code task shortcuts |
| `.ansible-lint` | Ansible linting rules |
| `.yamllint.yml` | YAML linting rules |
| `.pre-commit-config.yaml` | Pre-commit hooks |
| `.gitignore` | Git ignore patterns |
| `tests/docker-compose.yml` | Local multi-node Docker environment |
| `inventory/docker.yml` | Static inventory for Docker nodes |
| `inventory/dynamic/docker_inventory.py` | Dynamic inventory script |
| `scripts/ci-local.sh` | Local CI script (lint + molecule) |
| `playbooks/site.yml` | Main playbook entrypoint |
| `playbooks/deploy_web.yml` | Web deployment playbook |
| `playbooks/setup_database.yml` | Database setup playbook |
| `group_vars/all.yml` | Global group variables |
| `host_vars/web-01.yml` | Host-specific variables |
| `roles/common/` | System baseline role |
| `roles/nginx/` | Nginx web server role |
| `roles/mysql/` | MySQL database role |
| `roles/app_deploy/` | Flask app deployment role |
| `README.md` | Project documentation |

---

### Task 1: Initialize Project Skeleton

**Files:**
- Create: `pyproject.toml`
- Create: `.gitignore`
- Create: `ansible.cfg`

- [ ] **Step 1: Create `pyproject.toml`**

```toml
[tool.poetry]
name = "ansible-learning-lab"
version = "0.1.0"
description = "A production-grade Ansible learning project"
authors = ["Your Name <your.email@example.com>"]
readme = "README.md"
package-mode = false

[tool.poetry.dependencies]
python = "^3.11"
ansible-core = "^2.16"
ansible-dev-tools = "^24"
molecule = "^24"
molecule-plugins = {extras = ["docker"], version = "^24"}
ansible-lint = "^24"
yamllint = "^1.35"
pre-commit = "^3.7"

[tool.poetry.group.dev.dependencies]
pytest = "^8.0"

[build-system]
requires = ["poetry-core"]
build-backend = "poetry.core.masonry.api"

[tool.poetry.scripts]
ci = "scripts.ci_local:main"
```

- [ ] **Step 2: Create `.gitignore`**

```gitignore
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
.venv/
venv/
ENV/
env/

# Ansible
*.retry
.cache/
.molecule/
*.log

# IDEs
.idea/
*.swp
*.swo
*~

# OS
.DS_Store
Thumbs.db

# Secrets
*.vault
secrets.yml
vault_password_file
```

- [ ] **Step 3: Create `ansible.cfg`**

```ini
[defaults]
inventory = inventory/docker.yml
host_key_checking = False
retry_files_enabled = False
interpreter_python = auto_silent
stdout_callback = yaml
bin_ansible_callbacks = True
roles_path = ./roles

[privilege_escalation]
become = True
become_method = sudo
become_user = root
become_ask_pass = False
```

- [ ] **Step 4: Install Poetry dependencies**

Run: `poetry install`
Expected: Dependencies install into `.venv/`, lock file generated

- [ ] **Step 5: Verify tool installation**

Run: `poetry run ansible --version && poetry run molecule --version && poetry run ansible-lint --version`
Expected: All three commands print version info without errors

- [ ] **Step 6: Commit**

```bash
git add pyproject.toml .gitignore ansible.cfg
poetry run ansible --version
poetry run molecule --version
poetry run ansible-lint --version
git commit -m "chore: initialize project skeleton with Poetry and Ansible"
```

---

### Task 2: Configure VS Code Workspace

**Files:**
- Create: `.vscode/extensions.json`
- Create: `.vscode/settings.json`
- Create: `.vscode/tasks.json`

- [ ] **Step 1: Create `.vscode/extensions.json`**

```json
{
  "recommendations": [
    "redhat.ansible",
    "redhat.vscode-yaml",
    "ms-python.python"
  ]
}
```

- [ ] **Step 2: Create `.vscode/settings.json`**

```json
{
  "ansible.python.interpreterPath": "${workspaceFolder}/.venv/bin/python",
  "ansible.validation.enabled": true,
  "ansible.validation.lint.enabled": true,
  "ansible.validation.lint.path": "${workspaceFolder}/.venv/bin/ansible-lint",
  "yaml.validate": true,
  "yaml.format.enable": true,
  "[yaml]": {
    "editor.defaultFormatter": "redhat.vscode-yaml",
    "editor.formatOnSave": true,
    "editor.insertSpaces": true,
    "editor.tabSize": 2
  },
  "[ansible]": {
    "editor.formatOnSave": true,
    "editor.insertSpaces": true,
    "editor.tabSize": 2
  },
  "files.associations": {
    "*.yml": "ansible",
    "group_vars/**/*.yml": "ansible",
    "host_vars/**/*.yml": "ansible",
    "inventory/**/*.yml": "ansible"
  }
}
```

- [ ] **Step 3: Create `.vscode/tasks.json`**

```json
{
  "version": "2.0.0",
  "tasks": [
    {
      "label": "Ansible: Run site playbook",
      "type": "shell",
      "command": "poetry run ansible-playbook -i inventory/docker.yml playbooks/site.yml",
      "group": "build"
    },
    {
      "label": "Ansible: Lint all",
      "type": "shell",
      "command": "poetry run ansible-lint && poetry run yamllint .",
      "group": "test"
    },
    {
      "label": "Molecule: Test current role",
      "type": "shell",
      "command": "poetry run molecule test",
      "group": "test",
      "options": {
        "cwd": "${relativeFileDirname}"
      }
    },
    {
      "label": "CI: Run local checks",
      "type": "shell",
      "command": "poetry run ./scripts/ci-local.sh",
      "group": "test"
    }
  ]
}
```

- [ ] **Step 4: Commit**

```bash
git add .vscode/
git commit -m "chore: add VS Code workspace configuration"
```

---

### Task 3: Configure Code Quality Tools

**Files:**
- Create: `.ansible-lint`
- Create: `.yamllint.yml`
- Create: `.pre-commit-config.yaml`

- [ ] **Step 1: Create `.ansible-lint`**

```yaml
---
profile: production
exclude_paths:
  - .cache/
  - .venv/
  - molecule/
parseable: true
quiet: false
strict: true
use_default_rules: true
```

- [ ] **Step 2: Create `.yamllint.yml`**

```yaml
---
extends: default
rules:
  braces:
    max-spaces-inside: 1
  brackets:
    max-spaces-inside: 1
  comments:
    min-spaces-from-content: 1
  comments-indentation: disable
  document-start: enable
  empty-lines:
    max: 2
  line-length:
    max: 120
  truthy:
    allowed-values: ['true', 'false', 'yes', 'no']
```

- [ ] **Step 3: Create `.pre-commit-config.yaml`**

```yaml
---
repos:
  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v4.6.0
    hooks:
      - id: trailing-whitespace
      - id: end-of-file-fixer
      - id: check-yaml
      - id: check-added-large-files

  - repo: local
    hooks:
      - id: ansible-lint
        name: Ansible Lint
        entry: poetry run ansible-lint
        language: system
        pass_filenames: false
        always_run: true

      - id: yamllint
        name: YAML Lint
        entry: poetry run yamllint .
        language: system
        pass_filenames: false
        always_run: true
```

- [ ] **Step 4: Install pre-commit hooks**

Run: `poetry run pre-commit install`
Expected: `pre-commit installed at .git/hooks/pre-commit`

- [ ] **Step 5: Run pre-commit once to verify**

Run: `poetry run pre-commit run --all-files`
Expected: Hooks run without errors (may only find formatting issues on existing files)

- [ ] **Step 6: Commit**

```bash
git add .ansible-lint .yamllint.yml .pre-commit-config.yaml
git commit -m "chore: add linting and pre-commit configuration"
```

---

### Task 4: Create Local Docker Test Environment

**Files:**
- Create: `tests/docker-compose.yml`
- Create: `inventory/docker.yml`

- [ ] **Step 1: Create `tests/docker-compose.yml`**

```yaml
---
services:
  web-01:
    image: ubuntu:22.04
    container_name: web-01
    privileged: true
    command: /lib/systemd/systemd
    volumes:
      - /sys/fs/cgroup:/sys/fs/cgroup:rw
    cgroup: host
    networks:
      - ansible-lab

  web-02:
    image: ubuntu:22.04
    container_name: web-02
    privileged: true
    command: /lib/systemd/systemd
    volumes:
      - /sys/fs/cgroup:/sys/fs/cgroup:rw
    cgroup: host
    networks:
      - ansible-lab

  db-01:
    image: ubuntu:22.04
    container_name: db-01
    privileged: true
    command: /lib/systemd/systemd
    volumes:
      - /sys/fs/cgroup:/sys/fs/cgroup:rw
    cgroup: host
    networks:
      - ansible-lab

networks:
  ansible-lab:
    driver: bridge
```

- [ ] **Step 2: Create `inventory/docker.yml`**

```yaml
---
all:
  children:
    web:
      hosts:
        web-01:
          ansible_host: web-01
          ansible_connection: docker
        web-02:
          ansible_host: web-02
          ansible_connection: docker
    db:
      hosts:
        db-01:
          ansible_host: db-01
          ansible_connection: docker
  vars:
    ansible_user: root
    ansible_python_interpreter: /usr/bin/python3
```

- [ ] **Step 3: Start Docker containers**

Run: `docker compose -f tests/docker-compose.yml up -d`
Expected: Three containers (`web-01`, `web-02`, `db-01`) start successfully

- [ ] **Step 4: Verify containers are running**

Run: `docker ps --format "table {{.Names}}\t{{.Status}}"`
Expected: Shows all three containers with "Up" status

- [ ] **Step 5: Test Ansible connectivity**

Run: `poetry run ansible all -i inventory/docker.yml -m ping`
Expected: All three nodes return `"ping": "pong"`

- [ ] **Step 6: Commit**

```bash
git add tests/docker-compose.yml inventory/docker.yml
git commit -m "feat: add Docker-based local test environment"
```

---

### Task 5: Create Local CI Script

**Files:**
- Create: `scripts/ci-local.sh`

- [ ] **Step 1: Create `scripts/ci-local.sh`**

```bash
#!/bin/bash
set -euo pipefail

echo "=== Running Local CI ==="
echo ""

echo "[1/4] Running ansible-lint..."
poetry run ansible-lint

echo ""
echo "[2/4] Running yamllint..."
poetry run yamllint .

echo ""
echo "[3/4] Running pre-commit hooks..."
poetry run pre-commit run --all-files

echo ""
echo "[4/4] Running Molecule tests for all roles..."
for role_dir in roles/*/; do
    role=$(basename "$role_dir")
    echo ""
    echo "--- Testing role: $role ---"
    cd "$role_dir"
    poetry run molecule test
    cd - > /dev/null
done

echo ""
echo "=== All checks passed ==="
```

- [ ] **Step 2: Make script executable**

Run: `chmod +x scripts/ci-local.sh`

- [ ] **Step 3: Verify script runs lint phase**

Run: `poetry run ./scripts/ci-local.sh`
Expected: First three phases pass (lint, yamllint, pre-commit). Molecule phase may fail since roles don't exist yet — this is expected.

- [ ] **Step 4: Commit**

```bash
git add scripts/ci-local.sh
git commit -m "feat: add local CI script"
```

---

### Task 6: Create `common` Role

**Files:**
- Create: `roles/common/defaults/main.yml`
- Create: `roles/common/tasks/main.yml`
- Create: `roles/common/handlers/main.yml`
- Create: `roles/common/molecule/default/molecule.yml`
- Create: `roles/common/molecule/default/converge.yml`
- Create: `roles/common/molecule/default/verify.yml`

- [ ] **Step 1: Create `roles/common/defaults/main.yml`**

```yaml
---
common_packages:
  - curl
  - vim
  - htop
  - python3-pip
  - apt-transport-https
  - ca-certificates
  - gnupg
  - software-properties-common

common_timezone: UTC
```

- [ ] **Step 2: Create `roles/common/tasks/main.yml`**

```yaml
---
- name: Update apt cache
  ansible.builtin.apt:
    update_cache: true
    cache_valid_time: 3600
  when: ansible_os_family == "Debian"

- name: Install common packages
  ansible.builtin.apt:
    name: "{{ item }}"
    state: present
  loop: "{{ common_packages }}"
  when: ansible_os_family == "Debian"

- name: Set timezone
  ansible.builtin.timezone:
    name: "{{ common_timezone }}"
  notify: Update timezone
```

- [ ] **Step 3: Create `roles/common/handlers/main.yml`**

```yaml
---
- name: Update timezone
  ansible.builtin.command: dpkg-reconfigure -f noninteractive tzdata
  changed_when: true
```

- [ ] **Step 4: Create Molecule config `roles/common/molecule/default/molecule.yml`**

```yaml
---
dependency:
  name: galaxy
driver:
  name: docker
platforms:
  - name: common-test
    image: ubuntu:22.04
    pre_build_image: false
    privileged: true
    command: /lib/systemd/systemd
provisioner:
  name: ansible
  lint:
    name: ansible-lint
verifier:
  name: ansible
```

- [ ] **Step 5: Create converge `roles/common/molecule/default/converge.yml`**

```yaml
---
- name: Converge
  hosts: all
  tasks:
    - name: Include common role
      ansible.builtin.include_role:
        name: common
```

- [ ] **Step 6: Create verify `roles/common/molecule/default/verify.yml`**

```yaml
---
- name: Verify common role
  hosts: all
  gather_facts: false
  tasks:
    - name: Check curl is installed
      ansible.builtin.command: which curl
      changed_when: false

    - name: Check timezone
      ansible.builtin.command: timedatectl show --property=Timezone --value
      changed_when: false
      register: tz_result

    - name: Assert timezone is UTC
      ansible.builtin.assert:
        that:
          - tz_result.stdout == "UTC"
```

- [ ] **Step 7: Run Molecule test**

Run: `cd roles/common && poetry run molecule test`
Expected: Converge, idempotence, and verify all pass

- [ ] **Step 8: Commit**

```bash
git add roles/common/
git commit -m "feat: add common role with Molecule tests"
```

---

### Task 7: Create `nginx` Role

**Files:**
- Create: `roles/nginx/defaults/main.yml`
- Create: `roles/nginx/tasks/main.yml`
- Create: `roles/nginx/handlers/main.yml`
- Create: `roles/nginx/templates/site.conf.j2`
- Create: `roles/nginx/molecule/default/molecule.yml`
- Create: `roles/nginx/molecule/default/converge.yml`
- Create: `roles/nginx/molecule/default/verify.yml`

- [ ] **Step 1: Create `roles/nginx/defaults/main.yml`**

```yaml
---
nginx_worker_processes: auto
nginx_worker_connections: 1024
nginx_server_name: "_"
nginx_document_root: /var/www/html
```

- [ ] **Step 2: Create `roles/nginx/tasks/main.yml`**

```yaml
---
- name: Install Nginx
  ansible.builtin.apt:
    name: nginx
    state: present
    update_cache: true
  notify: Restart nginx

- name: Deploy site configuration
  ansible.builtin.template:
    src: site.conf.j2
    dest: /etc/nginx/sites-available/default
    mode: "0644"
  notify: Reload nginx

- name: Ensure default site is enabled
  ansible.builtin.file:
    src: /etc/nginx/sites-available/default
    dest: /etc/nginx/sites-enabled/default
    state: link
    force: true
  notify: Reload nginx

- name: Create document root
  ansible.builtin.file:
    path: "{{ nginx_document_root }}"
    state: directory
    mode: "0755"

- name: Deploy index page
  ansible.builtin.copy:
    content: "<h1>Welcome to {{ nginx_server_name }}</h1>\n"
    dest: "{{ nginx_document_root }}/index.html"
    mode: "0644"

- name: Ensure Nginx is running and enabled
  ansible.builtin.service:
    name: nginx
    state: started
    enabled: true
```

- [ ] **Step 3: Create `roles/nginx/handlers/main.yml`**

```yaml
---
- name: Restart nginx
  ansible.builtin.service:
    name: nginx
    state: restarted

- name: Reload nginx
  ansible.builtin.service:
    name: nginx
    state: reloaded
```

- [ ] **Step 4: Create `roles/nginx/templates/site.conf.j2`**

```jinja2
server {
    listen 80 default_server;
    listen [::]:80 default_server;

    server_name {{ nginx_server_name }};
    root {{ nginx_document_root }};
    index index.html;

    location / {
        try_files $uri $uri/ =404;
    }
}
```

- [ ] **Step 5: Create Molecule files (same pattern as common)**

`roles/nginx/molecule/default/molecule.yml`:
```yaml
---
dependency:
  name: galaxy
driver:
  name: docker
platforms:
  - name: nginx-test
    image: ubuntu:22.04
    pre_build_image: false
    privileged: true
    command: /lib/systemd/systemd
provisioner:
  name: ansible
  lint:
    name: ansible-lint
verifier:
  name: ansible
```

`roles/nginx/molecule/default/converge.yml`:
```yaml
---
- name: Converge
  hosts: all
  tasks:
    - name: Include nginx role
      ansible.builtin.include_role:
        name: nginx
```

- [ ] **Step 6: Create `roles/nginx/molecule/default/verify.yml`**

```yaml
---
- name: Verify nginx role
  hosts: all
  gather_facts: false
  tasks:
    - name: Check Nginx service is running
      ansible.builtin.service_facts:

    - name: Assert Nginx is active
      ansible.builtin.assert:
        that:
          - ansible_facts.services['nginx.service'].state == 'running'

    - name: Check port 80 is listening
      ansible.builtin.wait_for:
        port: 80
        timeout: 5
      register: port_check

    - name: Assert port 80 is accessible
      ansible.builtin.assert:
        that:
          - port_check.state is defined
```

- [ ] **Step 7: Run Molecule test**

Run: `cd roles/nginx && poetry run molecule test`
Expected: All phases pass

- [ ] **Step 8: Commit**

```bash
git add roles/nginx/
git commit -m "feat: add nginx role with template and Molecule tests"
```

---

### Task 8: Create `mysql` Role with Vault

**Files:**
- Create: `roles/mysql/defaults/main.yml`
- Create: `roles/mysql/vars/main.yml`
- Create: `roles/mysql/tasks/main.yml`
- Create: `roles/mysql/handlers/main.yml`
- Create: `roles/mysql/molecule/default/molecule.yml`
- Create: `roles/mysql/molecule/default/converge.yml`
- Create: `roles/mysql/molecule/default/verify.yml`

- [ ] **Step 1: Create `roles/mysql/defaults/main.yml`**

```yaml
---
mysql_root_password: "{{ vault_mysql_root_password | default('changeme') }}"
mysql_databases:
  - name: app_database
    encoding: utf8mb4
    collation: utf8mb4_unicode_ci

mysql_users:
  - name: app_user
    password: "{{ vault_mysql_app_password | default('changeme') }}"
    host: "%"
    priv: "app_database.*:ALL"
```

- [ ] **Step 2: Create `roles/mysql/vars/main.yml`**

```yaml
---
# These values are not sensitive, stored in vars for higher priority
mysql_service_name: mysql
mysql_config_file: /etc/mysql/mysql.conf.d/mysqld.cnf
```

- [ ] **Step 3: Create `roles/mysql/tasks/main.yml`**

```yaml
---
- name: Install MySQL server
  ansible.builtin.apt:
    name:
      - mysql-server
      - python3-pymysql
    state: present
    update_cache: true

- name: Ensure MySQL is running
  ansible.builtin.service:
    name: "{{ mysql_service_name }}"
    state: started
    enabled: true

- name: Set MySQL root password
  community.mysql.mysql_user:
    name: root
    password: "{{ mysql_root_password }}"
    login_unix_socket: /var/run/mysqld/mysqld.sock
    check_implicit_admin: true
    priv: "*.*:ALL,GRANT"
    state: present
  no_log: true

- name: Remove anonymous users
  community.mysql.mysql_user:
    name: ""
    host_all: true
    login_user: root
    login_password: "{{ mysql_root_password }}"
    state: absent
  no_log: true

- name: Remove test database
  community.mysql.mysql_db:
    name: test
    login_user: root
    login_password: "{{ mysql_root_password }}"
    state: absent

- name: Create application databases
  community.mysql.mysql_db:
    name: "{{ item.name }}"
    encoding: "{{ item.encoding }}"
    collation: "{{ item.collation }}"
    login_user: root
    login_password: "{{ mysql_root_password }}"
    state: present
  loop: "{{ mysql_databases }}"

- name: Create application users
  community.mysql.mysql_user:
    name: "{{ item.name }}"
    password: "{{ item.password }}"
    host: "{{ item.host }}"
    priv: "{{ item.priv }}"
    login_user: root
    login_password: "{{ mysql_root_password }}"
    state: present
  loop: "{{ mysql_users }}"
  no_log: true
```

- [ ] **Step 4: Create `roles/mysql/handlers/main.yml`**

```yaml
---
- name: Restart mysql
  ansible.builtin.service:
    name: "{{ mysql_service_name }}"
    state: restarted
```

- [ ] **Step 5: Create Molecule config files**

`roles/mysql/molecule/default/molecule.yml`:
```yaml
---
dependency:
  name: galaxy
driver:
  name: docker
platforms:
  - name: mysql-test
    image: ubuntu:22.04
    pre_build_image: false
    privileged: true
    command: /lib/systemd/systemd
provisioner:
  name: ansible
  lint:
    name: ansible-lint
verifier:
  name: ansible
```

`roles/mysql/molecule/default/converge.yml`:
```yaml
---
- name: Converge
  hosts: all
  tasks:
    - name: Include mysql role
      ansible.builtin.include_role:
        name: mysql
```

- [ ] **Step 6: Create `roles/mysql/molecule/default/verify.yml`**

```yaml
---
- name: Verify mysql role
  hosts: all
  gather_facts: false
  tasks:
    - name: Check MySQL service is running
      ansible.builtin.service_facts:

    - name: Assert MySQL is active
      ansible.builtin.assert:
        that:
          - ansible_facts.services['mysql.service'].state == 'running'

    - name: Check MySQL port is listening
      ansible.builtin.wait_for:
        port: 3306
        timeout: 5
      register: port_check

    - name: Assert MySQL port is accessible
      ansible.builtin.assert:
        that:
          - port_check.state is defined

    - name: Check app_database exists
      ansible.builtin.command: >
        mysql -u root -pchangeme -e "SHOW DATABASES LIKE 'app_database';"
      changed_when: false
      register: db_check

    - name: Assert app_database exists
      ansible.builtin.assert:
        that:
          - "'app_database' in db_check.stdout"
```

- [ ] **Step 7: Run Molecule test**

Run: `cd roles/mysql && poetry run molecule test`
Expected: All phases pass

- [ ] **Step 8: Commit**

```bash
git add roles/mysql/
git commit -m "feat: add mysql role with vault variables and Molecule tests"
```

---

### Task 9: Create Ansible Vault for Secrets

**Files:**
- Create: `group_vars/all/vault.yml`
- Create: `vault_password_file` (gitignored)

- [ ] **Step 1: Create vault password file**

Run: `echo "ansible-lab-secret" > vault_password_file`
Run: `chmod 600 vault_password_file`

- [ ] **Step 2: Create encrypted vault file**

Run: `poetry run ansible-vault create group_vars/all/vault.yml --vault-password-file vault_password_file`

In the editor, enter:
```yaml
---
vault_mysql_root_password: SecureRootPass123!
vault_mysql_app_password: SecureAppPass456!
```

Save and exit.

- [ ] **Step 3: Verify vault encryption**

Run: `cat group_vars/all/vault.yml`
Expected: File content is encrypted (starts with `$ANSIBLE_VAULT`)

- [ ] **Step 4: Update `ansible.cfg` to use vault password file**

Modify `ansible.cfg`, add after `[defaults]` section:
```ini
vault_password_file = vault_password_file
```

- [ ] **Step 5: Commit**

```bash
git add group_vars/all/vault.yml ansible.cfg
git commit -m "feat: add Ansible Vault for encrypted secrets"
```

---

### Task 10: Create `app_deploy` Role

**Files:**
- Create: `roles/app_deploy/defaults/main.yml`
- Create: `roles/app_deploy/tasks/main.yml`
- Create: `roles/app_deploy/templates/app.service.j2`
- Create: `roles/app_deploy/templates/app.py.j2`
- Create: `roles/app_deploy/molecule/default/molecule.yml`
- Create: `roles/app_deploy/molecule/default/converge.yml`
- Create: `roles/app_deploy/molecule/default/verify.yml`

- [ ] **Step 1: Create `roles/app_deploy/defaults/main.yml`**

```yaml
---
app_name: flask-app
app_user: www-data
app_group: www-data
app_port: 5000
app_directory: /opt/{{ app_name }}
app_virtualenv: "{{ app_directory }}/venv"
```

- [ ] **Step 2: Create `roles/app_deploy/tasks/main.yml`**

```yaml
---
- name: Ensure application directory exists
  ansible.builtin.file:
    path: "{{ app_directory }}"
    state: directory
    owner: "{{ app_user }}"
    group: "{{ app_group }}"
    mode: "0755"

- name: Install Python venv package
  ansible.builtin.apt:
    name: python3-venv
    state: present
    update_cache: true

- name: Deploy application requirements
  ansible.builtin.copy:
    content: "flask==3.0.0\n"
    dest: "{{ app_directory }}/requirements.txt"
    owner: "{{ app_user }}"
    group: "{{ app_group }}"
    mode: "0644"

- name: Deploy application code
  ansible.builtin.template:
    src: app.py.j2
    dest: "{{ app_directory }}/app.py"
    owner: "{{ app_user }}"
    group: "{{ app_group }}"
    mode: "0644"
  notify: Restart app

- name: Create Python virtual environment and install dependencies
  ansible.builtin.pip:
    virtualenv: "{{ app_virtualenv }}"
    virtualenv_command: python3 -m venv
    requirements: "{{ app_directory }}/requirements.txt"
  notify: Restart app

- name: Deploy systemd service
  ansible.builtin.template:
    src: app.service.j2
    dest: "/etc/systemd/system/{{ app_name }}.service"
    mode: "0644"
  notify:
    - Reload systemd
    - Restart app

- name: Ensure application service is running
  ansible.builtin.service:
    name: "{{ app_name }}"
    state: started
    enabled: true
```

- [ ] **Step 3: Create `roles/app_deploy/handlers/main.yml`**

```yaml
---
- name: Reload systemd
  ansible.builtin.systemd:
    daemon_reload: true

- name: Restart app
  ansible.builtin.service:
    name: "{{ app_name }}"
    state: restarted
```

- [ ] **Step 4: Create `roles/app_deploy/templates/app.py.j2`**

```python
from flask import Flask
app = Flask(__name__)

@app.route('/')
def hello():
    return '<h1>Hello from {{ app_name }}!</h1>'

@app.route('/health')
def health():
    return {'status': 'ok'}

if __name__ == '__main__':
    app.run(host='0.0.0.0', port={{ app_port }})
```

- [ ] **Step 5: Create `roles/app_deploy/templates/app.service.j2`**

```ini
[Unit]
Description={{ app_name }}
After=network.target

[Service]
Type=simple
User={{ app_user }}
Group={{ app_group }}
WorkingDirectory={{ app_directory }}
Environment="PATH={{ app_virtualenv }}/bin"
ExecStart={{ app_virtualenv }}/bin/python {{ app_directory }}/app.py
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

- [ ] **Step 6: Create Molecule config files**

`roles/app_deploy/molecule/default/molecule.yml`:
```yaml
---
dependency:
  name: galaxy
driver:
  name: docker
platforms:
  - name: app-deploy-test
    image: ubuntu:22.04
    pre_build_image: false
    privileged: true
    command: /lib/systemd/systemd
provisioner:
  name: ansible
  lint:
    name: ansible-lint
verifier:
  name: ansible
```

`roles/app_deploy/molecule/default/converge.yml`:
```yaml
---
- name: Converge
  hosts: all
  tasks:
    - name: Include app_deploy role
      ansible.builtin.include_role:
        name: app_deploy
```

- [ ] **Step 7: Create `roles/app_deploy/molecule/default/verify.yml`**

```yaml
---
- name: Verify app_deploy role
  hosts: all
  gather_facts: false
  tasks:
    - name: Check application service is running
      ansible.builtin.service_facts:

    - name: Assert app service is active
      ansible.builtin.assert:
        that:
          - ansible_facts.services['flask-app.service'].state == 'running'

    - name: Check application port is listening
      ansible.builtin.wait_for:
        port: 5000
        timeout: 10
      register: port_check

    - name: Assert app port is accessible
      ansible.builtin.assert:
        that:
          - port_check.state is defined

    - name: Test health endpoint
      ansible.builtin.uri:
        url: http://localhost:5000/health
        method: GET
      register: health_check

    - name: Assert health check returns ok
      ansible.builtin.assert:
        that:
          - health_check.status == 200
          - health_check.json.status == 'ok'
```

- [ ] **Step 8: Run Molecule test**

Run: `cd roles/app_deploy && poetry run molecule test`
Expected: All phases pass

- [ ] **Step 9: Commit**

```bash
git add roles/app_deploy/
git commit -m "feat: add app_deploy role with Flask app and Molecule tests"
```

---

### Task 11: Create Playbooks

**Files:**
- Create: `playbooks/site.yml`
- Create: `playbooks/deploy_web.yml`
- Create: `playbooks/setup_database.yml`

- [ ] **Step 1: Create `playbooks/site.yml`**

```yaml
---
- name: Deploy full application stack
  hosts: all
  become: true
  roles:
    - common

- name: Configure web servers
  hosts: web
  become: true
  roles:
    - nginx
    - app_deploy

- name: Configure database servers
  hosts: db
  become: true
  roles:
    - mysql
```

- [ ] **Step 2: Create `playbooks/deploy_web.yml`**

```yaml
---
- name: Deploy web tier
  hosts: web
  become: true
  roles:
    - common
    - nginx
    - app_deploy
```

- [ ] **Step 3: Create `playbooks/setup_database.yml`**

```yaml
---
- name: Setup database tier
  hosts: db
  become: true
  roles:
    - common
    - mysql
```

- [ ] **Step 4: Run ansible-lint on playbooks**

Run: `poetry run ansible-lint playbooks/`
Expected: No lint errors

- [ ] **Step 5: Commit**

```bash
git add playbooks/
git commit -m "feat: add playbooks for site, web, and database deployment"
```

---

### Task 12: Create Group and Host Variables

**Files:**
- Create: `group_vars/all.yml`
- Create: `host_vars/web-01.yml`
- Modify: `ansible.cfg` (add roles_path reference if needed)

- [ ] **Step 1: Create `group_vars/all.yml`**

```yaml
---
# Global variables applied to all hosts
ansible_python_interpreter: /usr/bin/python3

# Common role overrides
common_timezone: Asia/Shanghai

# Nginx defaults
nginx_server_name: ansible-lab.local

# MySQL defaults
mysql_databases:
  - name: flask_app_db
    encoding: utf8mb4
    collation: utf8mb4_unicode_ci

mysql_users:
  - name: flask_app_user
    password: "{{ vault_mysql_app_password | default('changeme') }}"
    host: "%"
    priv: "flask_app_db.*:ALL"

# App deploy defaults
app_name: flask-app
app_port: 5000
```

- [ ] **Step 2: Create `host_vars/web-01.yml`**

```yaml
---
# Host-specific overrides for web-01
nginx_server_name: web-01.ansible-lab.local
app_port: 5001
```

- [ ] **Step 3: Run ansible-lint on vars**

Run: `poetry run ansible-lint group_vars/ host_vars/`
Expected: No lint errors

- [ ] **Step 4: Commit**

```bash
git add group_vars/all.yml host_vars/web-01.yml
git commit -m "feat: add group and host variables"
```

---

### Task 13: Create Dynamic Inventory Script

**Files:**
- Create: `inventory/dynamic/docker_inventory.py`

- [ ] **Step 1: Create `inventory/dynamic/docker_inventory.py`**

```python
#!/usr/bin/env python3
"""
Dynamic inventory script for Docker containers.
Returns inventory data for running Docker containers with ansible-lab network.
Usage: ansible-playbook -i inventory/dynamic/docker_inventory.py playbooks/site.yml
"""

import json
import subprocess
import sys


def get_containers():
    """Get running Docker containers with ansible-lab network."""
    result = subprocess.run(
        [
            "docker", "ps",
            "--filter", "network=ansible-lab",
            "--format", "{{.Names}}",
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    return [name for name in result.stdout.strip().split("\n") if name]


def build_inventory():
    containers = get_containers()

    inventory = {
        "all": {
            "children": {
                "web": {"hosts": {}},
                "db": {"hosts": {}},
            },
            "vars": {
                "ansible_connection": "docker",
                "ansible_user": "root",
                "ansible_python_interpreter": "/usr/bin/python3",
            },
        },
    }

    for container in containers:
        host_entry = {"ansible_host": container}
        if container.startswith("web-"):
            inventory["all"]["children"]["web"]["hosts"][container] = host_entry
        elif container.startswith("db-"):
            inventory["all"]["children"]["db"]["hosts"][container] = host_entry
        else:
            if "hosts" not in inventory["all"]:
                inventory["all"]["hosts"] = {}
            inventory["all"]["hosts"][container] = host_entry

    return inventory


def main():
    if len(sys.argv) == 2 and sys.argv[1] == "--list":
        print(json.dumps(build_inventory(), indent=2))
    elif len(sys.argv) == 3 and sys.argv[1] == "--host":
        print(json.dumps({}))
    else:
        print("Usage: {} --list | --host <hostname>".format(sys.argv[0]))
        sys.exit(1)


if __name__ == "__main__":
    main()
```

- [ ] **Step 2: Make script executable**

Run: `chmod +x inventory/dynamic/docker_inventory.py`

- [ ] **Step 3: Verify dynamic inventory works**

Prerequisite: Docker containers must be running from Task 4.

Run: `poetry run python inventory/dynamic/docker_inventory.py --list`
Expected: JSON output with web-01, web-02 in web group, db-01 in db group

Run: `poetry run ansible all -i inventory/dynamic/docker_inventory.py -m ping`
Expected: All three nodes return `"ping": "pong"`

- [ ] **Step 4: Commit**

```bash
git add inventory/dynamic/docker_inventory.py
git commit -m "feat: add dynamic inventory script for Docker containers"
```

---

### Task 14: Write README.md

**Files:**
- Create: `README.md`

- [ ] **Step 1: Create `README.md`**

```markdown
# Ansible Learning Lab

A production-grade Ansible learning project covering roles, templates, handlers, Vault encryption, dynamic inventory, Molecule testing, and code quality tooling.

## Features

- **Roles**: `common`, `nginx`, `mysql`, `app_deploy`
- **Templates**: Jinja2 Nginx config, Flask app, systemd service
- **Handlers**: Service reload/restart triggers
- **Ansible Vault**: Encrypted sensitive variables
- **Dynamic Inventory**: Python script auto-discovers Docker containers
- **Testing**: Molecule with Docker driver for each role
- **Code Quality**: ansible-lint, yamllint, pre-commit hooks
- **IDE Integration**: VS Code workspace configuration

## Prerequisites

- Python 3.11+
- [Poetry](https://python-poetry.org/docs/#installation) (`pipx install poetry` or `brew install poetry`)
- [Docker Desktop](https://www.docker.com/products/docker-desktop/)
- [VS Code](https://code.visualstudio.com/) (recommended)

## Quick Start

```bash
# 1. Clone and enter project
git clone <repo-url> && cd ansible-learning-lab

# 2. Install dependencies (creates isolated virtual environment)
poetry install

# 3. Activate virtual environment
poetry shell

# 4. Verify tools
ansible --version
molecule --version
ansible-lint --version

# 5. Start Docker test environment
docker compose -f tests/docker-compose.yml up -d

# 6. Test Ansible connectivity
ansible all -i inventory/docker.yml -m ping

# 7. Run full site deployment
ansible-playbook -i inventory/docker.yml playbooks/site.yml

# 8. Run all Molecule tests
./scripts/ci-local.sh
```

## Project Structure

```
.
├── ansible.cfg              # Ansible configuration
├── pyproject.toml           # Poetry dependencies
├── tests/
│   └── docker-compose.yml   # Local test nodes
├── inventory/
│   ├── docker.yml           # Static inventory
│   └── dynamic/             # Dynamic inventory script
├── group_vars/              # Group variables
├── host_vars/               # Host variables
├── playbooks/
│   ├── site.yml             # Main playbook
│   ├── deploy_web.yml       # Web tier only
│   └── setup_database.yml   # DB tier only
└── roles/
    ├── common/              # System baseline
    ├── nginx/               # Web server
    ├── mysql/               # Database
    └── app_deploy/          # Flask application
```

## VS Code Setup

Install the recommended extensions when prompted. VS Code is pre-configured to:
- Use the Poetry virtual environment Python interpreter
- Run ansible-lint on save
- Format YAML files automatically
- Provide task shortcuts (Ctrl+Shift+P > "Tasks: Run Task")

## Code Quality

All quality checks run locally via Poetry:

```bash
# Run Ansible linter
poetry run ansible-lint

# Run YAML linter
poetry run yamllint .

# Run pre-commit hooks manually
poetry run pre-commit run --all-files

# Run full CI suite (lint + all Molecule tests)
poetry run ./scripts/ci-local.sh
```

Pre-commit hooks are installed automatically. They run on every `git commit`.

## Role Testing with Molecule

Each role has Molecule tests:

```bash
# Test a specific role
cd roles/nginx && poetry run molecule test

# Test all roles
for role in roles/*/; do
    cd "$role" && poetry run molecule test && cd - > /dev/null
done
```

## Dynamic Inventory

The dynamic inventory script auto-discovers Docker containers:

```bash
# View generated inventory
python inventory/dynamic/docker_inventory.py --list

# Use dynamic inventory with playbooks
ansible-playbook -i inventory/dynamic/docker_inventory.py playbooks/site.yml
```

## Ansible Vault

Sensitive variables are encrypted with Ansible Vault:

```bash
# View encrypted file
ansible-vault view group_vars/all/vault.yml --vault-password-file vault_password_file

# Edit encrypted file
ansible-vault edit group_vars/all/vault.yml --vault-password-file vault_password_file
```

## Learning Points by Role

| Role | Concepts |
|------|----------|
| `common` | Variables, loops (`loop`), conditionals (`when`) |
| `nginx` | Jinja2 templates, handlers (`notify`/`handlers`) |
| `mysql` | Vault encryption, `no_log`, service management |
| `app_deploy` | Role dependencies, systemd, variable precedence |
| Dynamic Inventory | Custom Python inventory plugins |
| Molecule | Convergence, idempotence, verification testing |
```

- [ ] **Step 2: Run yamllint on README (optional)**

Run: `poetry run yamllint .`
Expected: Pass (README is markdown, not YAML)

- [ ] **Step 3: Commit**

```bash
git add README.md
git commit -m "docs: add comprehensive README"
```

---

### Task 15: Final Integration Test

**Files:**
- Test all existing files together

- [ ] **Step 1: Ensure Docker containers are running**

Run: `docker compose -f tests/docker-compose.yml up -d`
Expected: All three containers start or report "already running"

- [ ] **Step 2: Run full site playbook against Docker environment**

Run: `poetry run ansible-playbook -i inventory/docker.yml playbooks/site.yml`
Expected: Playbook completes with all tasks OK or changed

- [ ] **Step 3: Verify Nginx on web nodes**

Run: `poetry run ansible web -i inventory/docker.yml -m shell -a "curl -s http://localhost"`
Expected: Both web nodes return HTML containing "Welcome to"

- [ ] **Step 4: Verify MySQL on db node**

Run: `poetry run ansible db-01 -i inventory/docker.yml -m shell -a "mysql -u root -pSecureRootPass123! -e 'SHOW DATABASES;'"`
Expected: Returns list including `flask_app_db`

- [ ] **Step 5: Verify Flask app on web nodes**

Run: `poetry run ansible web -i inventory/docker.yml -m uri -a "url=http://localhost:5000/health return_content=yes"`
Expected: Both nodes return JSON `{"status": "ok"}`

- [ ] **Step 6: Run full local CI**

Run: `poetry run ./scripts/ci-local.sh`
Expected: All phases pass (lint, yamllint, pre-commit, all Molecule tests)

- [ ] **Step 7: Commit**

```bash
git add -A
git commit -m "chore: finalize project with integration tests"
```

---

## Self-Review Checklist

### Spec Coverage

| Spec Section | Implementing Task |
|--------------|-------------------|
| Poetry + Python env isolation | Task 1 |
| VS Code integration | Task 2 |
| ansible-lint, yamllint, pre-commit | Task 3 |
| Docker multi-node environment | Task 4 |
| Local CI script | Task 5 |
| `common` role | Task 6 |
| `nginx` role with templates/handlers | Task 7 |
| `mysql` role with Vault | Task 8 |
| Ansible Vault secrets | Task 9 |
| `app_deploy` role | Task 10 |
| Playbooks | Task 11 |
| Group/host variables | Task 12 |
| Dynamic inventory | Task 13 |
| README with setup instructions | Task 14 |
| End-to-end integration test | Task 15 |

### Placeholder Scan

- No "TBD", "TODO", or "implement later" found
- No vague steps like "add appropriate error handling"
- Every code block contains complete, runnable content
- Each task has exact file paths and commands

### Type Consistency

- Variable names consistent across roles (`mysql_root_password`, `app_name`, etc.)
- Molecule file structure identical across all roles
- Handler names match `notify` references in tasks
- Vault variable naming follows `vault_` prefix convention consistently

