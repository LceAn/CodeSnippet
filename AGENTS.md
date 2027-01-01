# Working with these examples

Choose one observable behavior. A new app should keep its own entry point, dependencies, license obligations and deployment model. When a question can be answered by running a test, run it before suggesting a new layer.

- **CLI** — try `python -I -S "python/运行之初默认输出归属/StartMessage.py" --json`. Read `tests/test_start_message.py` for offline defaults, update states, Ctrl+C and redirected output. No import side effects or credentials. Preserve the consumer's existing schema.
- **Bash** — source `Shell/运行之初默认输出.sh` in a disposable shell. Verify literal backslashes, text without terminal color, shell options and caller variables. Run `REQUIRE_SHELLCHECK=1 bash tests/test_shell.sh`.
- **HTTP** — use `python/Flask_MVC/Demo1/app/__init__.py` and `tests/test_flask_mvc.py`. Inject configuration per app. Exercise an allowed method, 405 with `Allow`, an invalid request and a second app instance. Example writes require an explicit temporary database in development or testing. The built-in server is for local exercises.

From the root, install `requirements.txt` in an isolated environment and run `python -m unittest discover -s tests -v`. Keep tests offline, with mock release responses and temporary databases. Preserve both README languages. Never include local project inventories or user-specific instructions in this public example.

To propose a new example, describe a decision the current three cannot demonstrate. Include a small failing case and a runnable command. General advice alone belongs in the existing guide.
