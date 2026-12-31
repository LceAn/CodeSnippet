# CodeSnippet

> 一小组可复用的代码片段与最小可运行示例。

[![License: GPL-3.0](https://img.shields.io/badge/license-GPL--3.0-blue.svg)](LICENSE)
[![Python 3.11](https://img.shields.io/badge/python-3.11-3776ab.svg)](https://www.python.org/)
[![Test](https://github.com/LceAn/CodeSnippet/actions/workflows/test.yml/badge.svg)](https://github.com/LceAn/CodeSnippet/actions/workflows/test.yml)

[English](README.md) · 简体中文

CodeSnippet 收集 Python 与 Shell 脚本的起步模板。目前包含一个 Flask 应用工厂示例，以及 Python、Bash 两种启动信息模板。这些片段定位为可修改的起点，而不是完整框架：复制到自己的项目后，仍需按实际需求补充认证、持久化、生产服务器和业务测试。

请求方法不匹配时，示例返回 JSON，并在 `Allow` 响应头列出可用方法。生产环境会拒绝空值或只有空白字符的 `SECRET_KEY` 和 `DATABASE_URL`。

## 试用数据存取示例

进入 `python/Flask_MVC/Demo1`，在 Bash 中选择一个本地练习库，首次运行前初始化。

```bash
export EXAMPLE_DB="$PWD/instance/demo.sqlite"
python -m flask --app "app:create_app('app.config.DevelopmentConfig')" init-example-db
python manager.py --env development --host 127.0.0.1 --port 5000
```

向 `/api/examples` 提交 JSON `{"name":"Ada"}`，读取响应中的 `Location`，再尝试 `GET /api/examples?after=0&limit=20`。详见[完整示例](python/Flask_MVC/README.md)。本地教学接口没有鉴权，需显式启用，生产环境始终关闭。

## 内容索引

| 路径 | 内容 | 验证方式 |
| ---- | ---- | -------- |
| `python/Flask_MVC/Demo1/` | Flask 应用工厂、环境配置、蓝图路由与模型 | 单元测试与 Python 字节码编译 |
| `python/运行之初默认输出归属/` | Python 启动横幅与可选版本检查（`StartMessage.py`） | Python 字节码编译 |
| `Shell/运行之初默认输出.sh` | Bash 启动横幅 | `bash -n` 与 ShellCheck |

## 功能特性

- Flask 示例采用应用工厂模式：按环境划分的配置类、轮转文件日志、JSON 错误处理、蓝图以及不依赖数据库的示例模型。
- 启动脚本 `manager.py` 支持 `--host`、`--port` 和 `--env development|production|testing`。
- 生产环境防护：在 production 下拒绝配合 `--debug` 启动；缺少 `SECRET_KEY` 或 `DATABASE_URL` 时直接启动失败。
- 日志写入 `logs/app.log` 并按大小轮转（单文件 10 MB，保留 10 份备份）；testing 环境不写日志文件。
- Python 启动模板提供彩色状态输出、边框横幅，以及可选的 GitHub 最新 Release 检查；仓库占位符未修改时自动跳过检查。
- Bash 启动模板提供 ASCII 字符横幅和 `print_status` 辅助函数，支持 info、warning、error 三种状态。
- 所有 Python 片段共用一份 `requirements.txt`，一个 GitHub Actions 工作流即可校验全仓库。

## 快速开始

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cd python/Flask_MVC/Demo1
python manager.py
```

Flask 示例默认监听 `127.0.0.1:5000`，提供三个接口：

| 路径 | 响应 |
| ---- | ---- |
| `/` | 由 `app/templates/index.html` 渲染的 HTML 页面 |
| `/api/example` | 示例 JSON 数据 |
| `/api/health` | `{"status": "healthy", "message": "Application is running"}` |

启动模板可在仓库根目录直接运行：

```bash
python "python/运行之初默认输出归属/StartMessage.py"
bash "Shell/运行之初默认输出.sh"
```

## 使用

### Flask 示例

`manager.py` 支持以下参数：

| 参数 | 默认值 | 说明 |
| ---- | ------ | ---- |
| `--host` | `127.0.0.1` | 监听地址。 |
| `--port` | `5000` | 端口，必须在 1 到 65535 之间，否则被拒绝。 |
| `--env` | `development` | 可选 `development`、`production`、`testing`，对应 `app.config.<Env>Config`。 |
| `--debug` | 关闭 | 启用 Flask 调试模式；与 `--env production` 同时使用时报错并以退出码 2 结束。 |

例如：

```bash
python manager.py --host 127.0.0.1 --port 8080 --env testing
```

生产环境必须同时提供两项配置，否则拒绝启动：

```bash
export SECRET_KEY='replace-with-a-random-secret'
export DATABASE_URL='postgresql://user:password@host/database'
python manager.py --env production
```

示例只保存数据库连接配置，尚未注册 SQLAlchemy 或其他 ORM。需要数据库时，请在 `app/__init__.py` 的 `_register_extensions` 中选择并初始化自己的扩展。正式部署应使用 Gunicorn、uWSGI 等 WSGI 服务器，不要直接使用 Flask 开发服务器。

### 启动信息模板

- **Python** — 修改 `StartMessage.py` 中 `ScriptConfig` 的类属性：`LOCAL_VERSION`、`REPO_OWNER`、`REPO_NAME`、`SCRIPT_FUNCTION`、`SCRIPT_NAME` 和 `AUTHOR`。当 `REPO_OWNER` 或 `REPO_NAME` 仍以默认的中文占位符开头时，模板会跳过 GitHub Release 检查，不会发出网络请求。版本号按数字段逐段比较，因此 `v2.10.0` 会正确识别为高于 `v2.9.0`。模板使用 `requests`（超时 5 秒）和 `colorama` 输出彩色文本。
- **Bash** — 修改 `Shell/运行之初默认输出.sh` 顶部的 `LOCAL_VERSION`、`SCRIPT_FUNCTION`、`SCRIPT_NAME` 和 `AUTHOR`。脚本定义了 `generate_titles`、`print_status` 和 `main`，并启用了 `set -u`。调用 `print_status "<消息>" '<info|warning|error>'` 可输出彩色状态行。

两份模板只负责启动输出；异常处理、日志和业务退出码仍需由实际脚本自行补充。

## 配置

### 环境变量

| 变量 | 读取位置 | 说明 |
| ---- | -------- | ---- |
| `SECRET_KEY` | `Config`、`ProductionConfig` | 开发环境有占位默认值；生产环境必须提供，缺失时拒绝启动。 |
| `DEV_DATABASE_URL` | `DevelopmentConfig` | 默认 `sqlite:///development.db`，映射为 `SQLALCHEMY_DATABASE_URI`。 |
| `DATABASE_URL` | `ProductionConfig` | 生产环境必须提供，映射为 `SQLALCHEMY_DATABASE_URI`。 |
| `LOG_DIR` | `Config` | 轮转日志所在目录，默认 `logs`。 |

### 运行环境

| 环境 | 行为 |
| ---- | ---- |
| `development` | 默认环境。使用 SQLite 数据库 `sqlite:///development.db`，日志写入 `logs/`。 |
| `testing` | Flask 测试模式，使用内存 SQLite，不写日志文件。 |
| `production` | 必须提供 `SECRET_KEY` 和 `DATABASE_URL`；启用安全会话 Cookie（`SECURE`、`HTTPONLY`、`SAMESITE=Lax`）。 |

基础配置在所有环境中都把上传大小限制为 16 MB（`MAX_CONTENT_LENGTH`）。

## 项目结构

```text
python/
  Flask_MVC/
    Demo1/               Flask 应用工厂示例（manager.py、app/）
    README.md            Flask 示例说明
  运行之初默认输出归属/    Python 启动模板（StartMessage.py）
Shell/
  运行之初默认输出.sh      Bash 启动模板
tests/
  test_flask_mvc.py      Flask 示例的 unittest 测试
requirements.txt         Flask、requests、colorama
.github/workflows/
  test.yml               CI：字节码编译、单元测试、bash -n、ShellCheck
CHANGELOG.md             更新日志
ROADMAP.md               未来更新计划
UPDATE_SUMMARY.md        v2.0.0 更新总结
LICENSE                  GNU GPL v3
```

## 测试

请先安装 Python 依赖（`pip install -r requirements.txt`）；ShellCheck 是独立的命令行工具。

```bash
python -m compileall -q python tests
python -m unittest discover -s tests -v
bash -n 'Shell/运行之初默认输出.sh'
shellcheck 'Shell/运行之初默认输出.sh'
```

单元测试覆盖 Flask 路由（`/`、`/api/health`、404）、模型往返转换、端口校验以及生产环境配置缺失时的失败策略。GitHub Actions（`.github/workflows/test.yml`）会在每次 push 和 pull request 时用 Python 3.11 运行相同的检查。

## 文档

- [CHANGELOG.md](CHANGELOG.md) — 更新日志
- [ROADMAP.md](ROADMAP.md) — 未来更新计划
- [UPDATE_SUMMARY.md](UPDATE_SUMMARY.md) — v2.0.0 更新总结
- [python/Flask_MVC/README.md](python/Flask_MVC/README.md) — Flask 示例详细说明
- [python/运行之初默认输出归属/README.md](python/运行之初默认输出归属/README.md) — Python 启动模板说明

## 许可证

GNU General Public License v3.0，详见 [LICENSE](LICENSE)。
