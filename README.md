# LibreTV 自动同步源订阅

基于 [mylazily/ziyuanzhan](https://github.com/mylazily/ziyuanzhan) 的资源站实时监测数据，由 GitHub Actions 每 6 小时自动转换为 LibreTV-SourceList 订阅格式。

## 订阅地址

```
https://cdn.jsdelivr.net/gh/sxbgy827/bug-free-garbanzo@main/sources.json
```

在 LibreTV：设置 → 源管理 → 数据源订阅 → 粘贴上面地址 → 同步。

也可在本机 `.env` 预置自动导入：

```
DEFAULT_SUBSCRIPTIONS='[{"url":"https://cdn.jsdelivr.net/gh/sxbgy827/bug-free-garbanzo@main/sources.json","name":"实时监测源","refreshDays":1}]'
```

## 工作机制

- 上游 `ziyuanzhan` 每 6 小时更新一次资源站在线状态（评分、响应时间、uptime）。
- 本仓库 Actions（`sync.yml`）每 6 小时拉取其 `online.json` → `convert.py` 转换为 LibreTV 格式 → 提交 `sources.json` → 刷新 jsDelivr 缓存。
- 筛选条件：`status == ok` 且 API 含 `provide/vod`；按评分、响应时间排序；同一 API 去重。
- LibreTV 端 `refreshDays: 1` 表示每天静默同步一次订阅。

## 注意

- 上游榜单包含成人内容站点；LibreTV 的年龄过滤/手动勾选机制仍生效。
- 源健康度由 LibreTV 自身管理（失败自动降级），订阅只负责提供候选列表。
- 上游数据时间戳见 `sources.json` 的 `upstreamTimestamp` 字段。
