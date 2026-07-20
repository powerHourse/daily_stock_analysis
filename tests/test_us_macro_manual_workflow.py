from pathlib import Path

import yaml


WORKFLOW_PATH = Path(".github/workflows/us-macro-manual.yml")


def test_manual_workflow_preserves_comma_separated_stock_default():
    workflow = yaml.safe_load(WORKFLOW_PATH.read_text(encoding="utf-8"))
    trigger = workflow.get(True) or workflow["on"]
    stocks = trigger["workflow_dispatch"]["inputs"]["stocks"]
    default = stocks["default"]

    assert isinstance(default, str)
    assert default == "600584,300255,000560"
    assert default.count(",") == 2
    assert default.split(",") == ["600584", "300255", "000560"]
    assert default != "600584300255000560"
    assert len(default) != 18


def test_manual_workflow_passes_stock_input_as_one_quoted_cli_argument():
    workflow = yaml.safe_load(WORKFLOW_PATH.read_text(encoding="utf-8"))
    run_step = next(
        step for step in workflow["jobs"]["run"]["steps"]
        if step["name"] == "Run selected stocks and US macro report"
    )
    script = run_step["run"]

    assert 'stock_args=(--stocks "${{ inputs.stocks }}" --no-market-review)' in script
    assert 'python main.py "${stock_args[@]}"' in script
