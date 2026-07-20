# A 股精选股票手动验证

`.github/workflows/stock-analysis-manual.yml` 是只用于 A 股个股分析的手动工作流，不会运行美国宏观报告，也不包含定时触发器。

在 GitHub Actions 页面选择 **A股精选股票手动验证** 后，默认参数为：

- `use_ai=true`
- `send_notification=false`
- `force_run=true`
- `enable_news=false`
- `stocks="600584,300255,000560"`

`stocks` 必须保持为带英文逗号的字符串；工作流将其作为一个带引号的 CLI 参数传给 `--stocks`，再由应用解析为三个独立代码。

默认关闭新闻检索时，`STOCK_NEWS_ENABLED=false`，不会请求公共 SearXNG。报告会明确说明“本次未启用新闻检索，结论主要基于行情与技术数据”。启用后若未获得有效新闻，报告和模型上下文会明确标记为零结果，且不应推断消息面催化。

本工作流将 `LLM_TEMPERATURE=0` 限定在 Actions 运行环境，以提升相同行情输入下的文字和评分稳定性；不会修改本地 `.env` 默认配置。日线仍复用现有 `DataFetcherManager` 的源级故障切换，成功的实际数据源会保存并在报告展示。

首次验证应保持 `send_notification=false`。确认 Artifact（Markdown、日志摘要和 SQLite 副本）后，才可由操作者手动以 `send_notification=true` 运行；该模式使用 `--single-notify`，仅对输入中的每只成功股票发送一条通知。
