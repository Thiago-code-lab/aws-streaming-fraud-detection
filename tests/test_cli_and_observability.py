import json
import logging

import pytest

from fraud_detection.cli import main
from fraud_detection.observability.logging import JsonFormatter
from fraud_detection.observability.metrics import PipelineMetrics


def test_demo_command_prints_summary_and_writes_files(tmp_path, capsys) -> None:  # type: ignore[no-untyped-def]
    exit_code = main(["demo", "--transactions", "20", "--seed", "42", "--output-dir", str(tmp_path)])

    summary = json.loads(capsys.readouterr().out)
    assert exit_code == 0
    assert summary["transactions_analyzed"] == 20
    assert list(tmp_path.rglob("*.parquet"))


def test_command_is_required() -> None:
    with pytest.raises(SystemExit):
        main([])


def test_log_lines_are_valid_json() -> None:
    record = logging.LogRecord("fraud", logging.WARNING, __file__, 1, "lote %s", ("a",), None)
    assert json.loads(JsonFormatter().format(record)) == {"level": "WARNING", "logger": "fraud", "message": "lote a"}


def test_suspicious_rate_handles_empty_batch() -> None:
    assert PipelineMetrics(0, 0, {}).suspicious_rate == 0.0
    assert PipelineMetrics(200, 50, {}).suspicious_rate == 0.25
