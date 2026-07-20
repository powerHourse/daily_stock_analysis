from pathlib import Path

import yaml


SCHEDULED_WORKFLOW_PATH = Path(".github/workflows/stock-analysis-scheduled.yml")
MANUAL_WORKFLOW_PATH = Path(".github/workflows/stock-analysis-manual.yml")


def _workflow() -> dict:
    return yaml.safe_load(SCHEDULED_WORKFLOW_PATH.read_text(encoding="utf-8"))


def test_stock_scheduled_workflow_has_expected_triggers_and_utc_crons():
    workflow = _workflow()
    trigger = workflow.get(True) or workflow["on"]

    assert "workflow_dispatch" in trigger
    assert [entry["cron"] for entry in trigger["schedule"]] == [
        "10 1 * * 1-5",
        "10 13 * * 1-5",
    ]


def test_stock_scheduled_workflow_uses_only_fixed_stock_parameters():
    workflow = _workflow()
    env = workflow["jobs"]["run"]["env"]

    assert env["STOCKS"] == "600584,300255,000560"
    assert isinstance(env["STOCKS"], str)
    assert env["USE_AI"] == "true"
    assert env["SEND_NOTIFICATION"] == "true"
    assert env["FORCE_RUN"] == "false"
    assert env["STOCK_NEWS_ENABLED"] == "false"

    run_step = next(step for step in workflow["jobs"]["run"]["steps"] if step["name"] == "Run scheduled selected stocks")
    script = run_step["run"]
    assert 'stock_args=(--stocks "$STOCKS" --no-market-review --single-notify)' in script
    assert 'python main.py "${stock_args[@]}"' in script
    assert "--force-run" not in script
    assert "--us-macro" not in script


def test_stock_scheduled_workflow_serializes_runs_and_keeps_manual_workflow_separate():
    workflow = _workflow()

    assert workflow["concurrency"] == {
        "group": "stock-analysis-scheduled-${{ github.ref }}",
        "cancel-in-progress": False,
    }

    manual_workflow = yaml.safe_load(MANUAL_WORKFLOW_PATH.read_text(encoding="utf-8"))
    manual_trigger = manual_workflow.get(True) or manual_workflow["on"]
    assert set(manual_trigger) == {"workflow_dispatch"}
    assert manual_workflow["concurrency"]["group"] == "stock-analysis-manual-${{ github.ref }}"


def test_stock_scheduled_workflow_has_no_us_macro_or_macro_notification_path():
    content = SCHEDULED_WORKFLOW_PATH.read_text(encoding="utf-8")

    assert "--us-macro" not in content
    assert "us-macro" not in content
    assert "FRED_API_KEY" not in content
