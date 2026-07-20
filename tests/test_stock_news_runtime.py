from types import SimpleNamespace

from src.core.pipeline import (
    STOCK_NEWS_DISABLED_CONTEXT,
    STOCK_NEWS_ZERO_RESULT_CONTEXT,
    StockAnalysisPipeline,
)


def test_stock_news_contexts_distinguish_disabled_from_enabled_zero_results():
    assert "本次未启用新闻检索" in STOCK_NEWS_DISABLED_CONTEXT
    assert "有效新闻数量：0" in STOCK_NEWS_ZERO_RESULT_CONTEXT
    assert "不得推断消息面催化、公告影响或机构观点" in STOCK_NEWS_ZERO_RESULT_CONTEXT


def test_stock_data_completeness_is_natural_language_and_tracks_missing_inputs():
    completeness = StockAnalysisPipeline._build_stock_data_completeness(
        context={"today": {"date": "2026-07-17"}},
        realtime_quote=SimpleNamespace(),
        chip_data=None,
        trend_result=None,
        fundamental_context={"boards": {"status": "partial"}},
        news_enabled=False,
        news_result_count=0,
    )

    assert completeness == {
        "日线行情": "完整", "实时行情": "完整", "技术指标": "部分",
        "筹码数据": "缺失", "板块数据": "部分", "新闻数据": "关闭",
    }


def test_stock_data_completeness_marks_enabled_zero_news_as_missing():
    completeness = StockAnalysisPipeline._build_stock_data_completeness(
        context={"data_missing": True},
        realtime_quote=None,
        chip_data=None,
        trend_result=None,
        fundamental_context=None,
        news_enabled=True,
        news_result_count=0,
    )

    assert completeness["日线行情"] == "缺失"
    assert completeness["实时行情"] == "缺失"
    assert completeness["新闻数据"] == "缺失"
