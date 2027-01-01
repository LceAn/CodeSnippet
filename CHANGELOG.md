# 更新日志

本文件记录 CodeSnippet 的重要变更，格式参考 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/)。

## [v2.1.0] - 2027-01-01

- 按用途组织独立可执行示例，补充 AI 选例与验证指南。
- Python 启动示例精简为标准库单文件，默认离线，支持 `--json`、`--version` 和 `--check-update`。移除 `requests`、`colorama` 依赖。以前依赖配置后自动检查的调用方需增加检查参数。
- Bash 可单独 source，保留调用方选项，避免解释传入消息的转义符。新增本地检查命令。
- Flask 工厂在每次启动时读取环境变量，重新配置时关闭示例自己的日志句柄并保留宿主处理器。

### 修复

- Flask 示例的 405 JSON 响应会列出允许的请求方法。生产配置也会拒绝只有空白字符的密钥和数据库地址。

### 新增

- Flask 新增按需启用的 SQLite 扩展、幂等建表命令、独立蓝图、写入校验、按 ID 查询与游标分页。

### 早期文档维护（2026-08-30）
- 新增 `CHANGELOG.md` 与 `ROADMAP.md`，建立仓库的更新记录与计划文档。
- README 增加文档索引，便于定位更新日志、更新总结与后续计划。

### 说明
- 本次为文档整理，未改动片段代码与测试。

## 历史概要

- 2026-08-05 `fix: validate Flask template configuration` — 校验 Flask 模板配置。
- 2026-07-28 `docs: standardize README structure` — 标准化 README 结构。
- 2026-03-06 `docs: 添加 v2.0.0 更新总结文档` — 新增 UPDATE_SUMMARY.md，梳理 v2.0.0 结构。
