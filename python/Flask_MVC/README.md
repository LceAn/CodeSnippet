# Flask MVC 示例

`Demo1` 展示一个小型 Flask 应用的目录边界：应用工厂负责配置、日志和错误处理，蓝图负责页面与 JSON API，模型目录提供不依赖数据库的转换示例。

## 运行

从仓库根目录安装依赖，再进入示例目录：

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cd python/Flask_MVC/Demo1
python manager.py
```

接口：

| 路径 | 说明 |
| --- | --- |
| `/` | HTML 示例页 |
| `/api/example` | 示例 JSON |
| `/api/health` | 健康检查 |

## 环境

- `development`：默认 SQLite 连接字符串，允许本地开发。
- `testing`：开启 Flask 测试模式，不写日志文件。
- `production`：必须提供 `SECRET_KEY` 和 `DATABASE_URL`，缺失时拒绝启动。

```bash
SECRET_KEY='replace-me' \
DATABASE_URL='postgresql://user:password@host/database' \
python manager.py --env production
```

当前示例没有注册 SQLAlchemy 或其他 ORM，`DATABASE_URL` 只作为扩展点保存在配置中。生产部署还应使用 Gunicorn、uWSGI 等 WSGI 服务器，不要直接使用 Flask 开发服务器。

## 扩展位置

- `app/__init__.py`：在 `_register_extensions` 中初始化扩展。
- `app/config.py`：增加环境配置和失败策略。
- `app/models/`：替换示例模型。
- `app/views/`：增加蓝图和路由。

根目录测试会创建 testing 应用并验证主要接口，不需要数据库和网络。

## 在本地体验 SQLite 的完整读写

```bash
# 在 Demo1 下执行。重复初始化会保留已有记录。
export EXAMPLE_DB="$PWD/instance/demo.sqlite"
python -m flask --app "app:create_app('app.config.DevelopmentConfig')" init-example-db
python manager.py --env development --host 127.0.0.1 --port 5000
```

在另一个终端执行以下命令。

```bash
curl -i -H 'Content-Type: application/json' -d '{"name":"Ada"}' http://127.0.0.1:5000/api/examples
curl -i 'http://127.0.0.1:5000/api/examples?limit=20&after=0'
```

首个请求成功时返回 201 和详情的 `Location`。列表按 ID 升序，以 `next_after` 请求下一页，值为 `null` 表示结束。每页可取 1 到 100 条。重复名称返回 409，错误媒体类型返回 415，非字符串、空白或超过 80 字符的名称返回 422，库未初始化时返回 503。

示例直接使用标准库 sqlite3。`app/example_db.py` 在每次请求内复用连接，并在应用上下文释放时关闭。`app/views/examples.py` 处理参数校验和事务。未设置 `EXAMPLE_DB` 时仍可无库运行原有示例。仅用本地测试数据，勿对外开放无鉴权的练习接口。

## 多次创建应用

环境配置在每次调用 `create_app` 时读取。测试使用自己的配置，不读取开发库。Flask 同名实例会共享日志记录器，示例只清理自己的处理器。多应用同时运行时请由宿主统一配置日志，并为不同服务使用各自的记录器。生产配置检查也不会自动部署服务器。
