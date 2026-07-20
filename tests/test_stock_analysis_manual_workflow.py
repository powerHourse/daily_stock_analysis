from pathlib import Path

import yaml


WORKFLOW_PATH = Path(".github/workflows/stock-analysis-manual.yml")


def _workflow() -> dict:
    return yaml.safe_load(WORKFLOW_PATH.read_text(encoding="utf-8"))


def test_stock_manual_workflow_is_dispatch_only_and_keeps_three_stock_default():
    workflow = _workflow()
    trigger = workflow.get(True) or workflow["on"]
    assert set(trigger) == {"workflow_dispatch"}

    stocks = trigger["workflow_dispatch"]["inputs"]["stocks"]
    default = stocks["default"]
    assert stocks["type"] == "string"
    assert default == "600584,300255,000560"
    assert default.count(",") == 2
    assert default.split(",") == ["600584", "300255", "000560"]
    assert len(default) != 18


def test_stock_manual_workflow_preserves_commas_and_never_runs_us_macro():
    workflow = _workflow()
    inputs = (workflow.get(True) or workflow["on"])["workflow_dispatch"]["inputs"]
    for name, expected in (("use_ai", True), ("send_notification", False), ("force_run", True), ("enable_news", False)):
        assert inputs[name]["type"] == "boolean"
        assert inputs[name]["default"] is expected

    run_step = next(step for step in workflow["jobs"]["run"]["steps"] if step["name"] == "Run selected stocks")
    script = run_step["run"]
    assert 'stock_args=(--stocks "${{ inputs.stocks }}" --no-market-review)' in script
    assert 'python main.py "${stock_args[@]}"' in script
    assert "--us-macro" not in script
