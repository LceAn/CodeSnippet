# CodeSnippet

> A small collection of reusable code snippets and minimal, runnable examples.

[![License: GPL-3.0](https://img.shields.io/badge/license-GPL--3.0-blue.svg)](LICENSE)
[![Python 3.11](https://img.shields.io/badge/python-3.11-3776ab.svg)](https://www.python.org/)
[![Test](https://github.com/LceAn/CodeSnippet/actions/workflows/test.yml/badge.svg)](https://github.com/LceAn/CodeSnippet/actions/workflows/test.yml)

English · [简体中文](README.zh-CN.md)

Use these small, executable references to check a design decision. Start with a failing behavior in your own project, choose the smallest matching example, then test the result there. There is no shared runtime to install. For authentication, storage and deployment, keep the owning application in charge.

| Question | Open | Leave out |
|---|---|---|
| Can another tool parse a command's output? | [Python startup](python/运行之初默认输出归属/README.md) · `--json`, `--version`, opt-in version lookup | Banners in pipes, implicit network calls and Flask |
| Can I source a Shell helper without running its demo? | [Bash status](Shell/运行之初默认输出.sh) · `print_status` | Global options, evaluating input and update checks |
| Where should config, HTTP errors and optional writes live? | [Flask factory](python/Flask_MVC/README.md) · `create_app`, blueprint and client tests | Teaching endpoints in production, an ORM for a one-file CLI |

For code generation, start with [the behavior and verification guide](AGENTS.md).

A request with the wrong method returns JSON and an HTTP `Allow` header. Production startup rejects blank or whitespace-only `SECRET_KEY` and `DATABASE_URL` values.

## Try the persistence example

From `python/Flask_MVC/Demo1` in Bash, select a disposable local SQLite file and initialize it once.

```bash
export EXAMPLE_DB="$PWD/instance/demo.sqlite"
python -m flask --app "app:create_app('app.config.DevelopmentConfig')" init-example-db
python manager.py --env development --host 127.0.0.1 --port 5000
```

POST `{"name":"Ada"}` as JSON to `/api/examples`, read the returned `Location` and try `GET /api/examples?after=0&limit=20`. See [the walkthrough](python/Flask_MVC/README.md). This local teaching API has no authentication. It stays disabled unless opted in and is never registered in production.

## Contents

| Path | What it is | How it is validated |
| ---- | ---------- | ------------------- |
| `python/Flask_MVC/Demo1/` | Flask application factory, environment config, blueprint routes and a model | Unit tests and Python byte-compilation |
| `python/运行之初默认输出归属/` | Python startup banner with an optional version check (`StartMessage.py`) | Isolated CLI tests |
| `Shell/运行之初默认输出.sh` | Bash startup banner | `bash -n` and ShellCheck |

## Features

- Flask demo built on the application-factory pattern: per-environment config classes, rotating file logging, JSON error handlers, blueprints and a database-free example model.
- Environment-aware launcher `manager.py` with `--host`, `--port` and `--env development|production|testing`.
- Production safety: refuses to start in production with `--debug`, and fails fast when `SECRET_KEY` or `DATABASE_URL` is missing.
- Logging to `logs/app.log` with rotation (10 MB per file, 10 backups); file logging is disabled in the testing environment.
- The Python example requires no packages. Colors follow the output device and `NO_COLOR`. Network access requires `--check-update` and a configured repository.
- Bash startup template with an ASCII-art banner and a `print_status` helper for info, warning and error lines.
- A single `requirements.txt` covers every Python snippet, and one GitHub Actions workflow checks the whole repository.

## Quick Start

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cd python/Flask_MVC/Demo1
python manager.py
```

The Flask example listens on `127.0.0.1:5000` by default and serves three endpoints:

| Route | Response |
| ----- | -------- |
| `/` | HTML page rendered from `app/templates/index.html` |
| `/api/example` | Sample JSON payload |
| `/api/health` | `{"status": "healthy", "message": "Application is running"}` |

The startup templates can be run from the repository root:

```bash
python "python/运行之初默认输出归属/StartMessage.py"
bash "Shell/运行之初默认输出.sh"
```

## Usage

### Flask example

`manager.py` accepts these options:

| Option | Default | Description |
| ------ | ------- | ----------- |
| `--host` | `127.0.0.1` | Address to bind. |
| `--port` | `5000` | Port; must be between 1 and 65535, otherwise rejected. |
| `--env` | `development` | One of `development`, `production` or `testing`; selects `app.config.<Env>Config`. |
| `--debug` | off | Enable the Flask debugger. Combined with `--env production` the script prints an error and exits with code 2. |

For example:

```bash
python manager.py --host 127.0.0.1 --port 8080 --env testing
```

Production mode requires both secrets and refuses to start without them:

```bash
export SECRET_KEY='replace-with-a-random-secret'
export DATABASE_URL='postgresql://user:password@host/database'
python manager.py --env production
```

The example stores the database connection settings but does not register SQLAlchemy or any other ORM. To use a database, add and initialize your own extension in `_register_extensions` in `app/__init__.py`. For real production deployments, serve the app with a WSGI server such as Gunicorn or uWSGI instead of the Flask development server.

### Startup templates

- **Python** — `python "python/运行之初默认输出归属/StartMessage.py" --json` emits a single JSON object. Set `REPO_OWNER` and `REPO_NAME` in `ScriptConfig` and pass `--check-update` to query GitHub. The example uses the standard library. See [output states](python/运行之初默认输出归属/README.md).
- **Bash** — set `LOCAL_VERSION`, `SCRIPT_FUNCTION`, `SCRIPT_NAME` or `AUTHOR` before running the example. Use `source "Shell/运行之初默认输出.sh"` and `print_status "Ready" info` to reuse just the helper. Sourcing keeps the caller’s options and emits no output.

Keep business errors and logging in the consuming application.

## Configuration

### Environment variables

| Variable | Read by | Description |
| -------- | ------- | ----------- |
| `SECRET_KEY` | `Config`, `ProductionConfig` | Development falls back to a placeholder value; production requires it and refuses to start when it is missing. |
| `DEV_DATABASE_URL` | `DevelopmentConfig` | Defaults to `sqlite:///development.db`; exposed as `SQLALCHEMY_DATABASE_URI`. |
| `DATABASE_URL` | `ProductionConfig` | Required in production; exposed as `SQLALCHEMY_DATABASE_URI`. |
| `LOG_DIR` | `Config` | Directory for the rotating log file, default `logs`. |

### Environments

| Environment | Behaviour |
| ----------- | --------- |
| `development` | Default. SQLite database `sqlite:///development.db`, logs written to `logs/`. |
| `testing` | Flask testing mode, in-memory SQLite, no log file is written. |
| `production` | Requires `SECRET_KEY` and `DATABASE_URL`; enables secure session cookies (`SECURE`, `HTTPONLY`, `SAMESITE=Lax`). |

The base configuration also caps uploads at 16 MB (`MAX_CONTENT_LENGTH`) in every environment.

## Project Structure

```text
python/
  Flask_MVC/
    Demo1/               Flask application-factory example (manager.py, app/)
    README.md            Notes specific to the Flask example
  运行之初默认输出归属/    Python startup template (StartMessage.py)
Shell/
  运行之初默认输出.sh      Bash startup template
tests/
  test_flask_mvc.py      unittest suite for the Flask example
requirements.txt         Flask
.github/workflows/
  test.yml               CI: byte-compile, unit tests, bash -n, ShellCheck
CHANGELOG.md             Change history
ROADMAP.md               Planned updates
UPDATE_SUMMARY.md        Summary of the v2.0.0 update
LICENSE                  GNU GPL v3
```

## Testing

Install the Python dependencies first (`pip install -r requirements.txt`); ShellCheck is a separate command-line tool.

```bash
python -m compileall -q python tests
python -m unittest discover -s tests -v
bash -n 'Shell/运行之初默认输出.sh'
REQUIRE_SHELLCHECK=1 bash tests/test_shell.sh
```

The unit tests cover the Flask routes (`/`, `/api/health`, 404), model round-trip conversion, port validation and the production failure policy. GitHub Actions (`.github/workflows/test.yml`) runs the same checks on Python 3.11 for every push and pull request.

## Documentation

- [CHANGELOG.md](CHANGELOG.md) — change history
- [ROADMAP.md](ROADMAP.md) — planned updates
- [UPDATE_SUMMARY.md](UPDATE_SUMMARY.md) — summary of the v2.0.0 update
- [python/Flask_MVC/README.md](python/Flask_MVC/README.md) — Flask example details
- [python/运行之初默认输出归属/README.md](python/运行之初默认输出归属/README.md) — Python startup template notes

## License

GNU General Public License v3.0 — see [LICENSE](LICENSE).
