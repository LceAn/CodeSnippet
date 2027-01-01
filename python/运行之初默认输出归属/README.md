# 给人看的启动信息，给程序用的结果

在本目录运行。Python 3.11 仅需标准库。`-I -S` 用于验证机器没有安装第三方包也能使用。

```bash
python -I -S StartMessage.py
python StartMessage.py --version
python StartMessage.py --json
```

```json
{"name": "StartMessage", "version": "v0.0.2", "update": "disabled", "latest": null}
```

`v0.0.2` 是示例脚本的版本，与仓库发布号分别维护。移植时替换 `ScriptConfig` 的 `SCRIPT_FUNCTION`、`SCRIPT_NAME`、`AUTHOR`、`LOCAL_VERSION`。保留原项目自己的命令名、输出字段和退出约定。用作管道时直接读取标准输出中的单个 JSON 对象。人读模式在终端按需着色，设置 `NO_COLOR=1` 关闭。

只有传入 `--check-update` 且 `REPO_OWNER`、`REPO_NAME` 已填写才会查询 GitHub Release。超时设置为 5 秒，响应最多读取 64 KiB 再多读一字节检查是否超限。只比较一到四段数字标签，可带 `v` 前缀，末尾不足补零。`v2.10.0` 高于 `v2.9`，预发布和其他命名需要项目自己的规则。

| update | 意义 |
|---|---|
| disabled | 未请求检查 |
| unknown | 未配置、无法确认版本或连接失败 |
| available | 有更高版本 |
| current | 版本相同 |
| ahead | 本地版本较高 |

自愿检查失败不阻断主任务。正常完成返回 0，参数错误返回 2，用户中断返回 130。项目需要机器可识别的业务失败时，请另加明确的错误退出码。
