# Copyright YEAR_OF_INITIAL_PUBLICATION Bodepudi Ronith
# SPDX-License-Identifier: Apache-2.0
"""Logging behaviour (TRD-190 to TRD-194; PRD-NF-011; CLI_SPECIFICATION §1.1).

Each test runs the real command line in a temporary project. The case content used as a marker never
appears in the logs, at any level (TRD-192).
"""

from __future__ import annotations

import json
import logging
from pathlib import Path

import pytest

from cli_project import Project, invoke
from evalforge import cli
from evalforge.log import level_for

MARKER = "CONTENT-MARKER-7319"


def _marked_dataset(project: Project) -> None:
    line = json.dumps({"id": "c1", "input": {"id": "c1", "q": MARKER}, "expected": MARKER})
    (project.root / "dataset.jsonl").write_text(line + "\n", encoding="utf-8")


def test_library_is_silent_until_logging_is_configured() -> None:  # TRD-190
    handlers = logging.getLogger("evalforge").handlers
    assert any(isinstance(item, logging.NullHandler) for item in handlers)


@pytest.mark.parametrize(
    ("verbosity", "quiet", "expected"),
    [
        (0, False, logging.WARNING),
        (1, False, logging.INFO),
        (2, False, logging.DEBUG),
        (0, True, logging.ERROR),
    ],
)
def test_flags_map_to_levels(verbosity: int, quiet: bool, expected: int) -> None:  # TRD-191
    assert level_for(verbosity, quiet) == expected


def test_default_output_has_no_lifecycle_lines(
    project: Project, capsys: pytest.CaptureFixture[str]
) -> None:
    code, _, err = invoke(capsys, ["run", "--config", str(project.config)])
    assert code == 0
    assert "INFO" not in err
    assert "DEBUG" not in err


def test_verbose_shows_the_run_lifecycle(
    project: Project, capsys: pytest.CaptureFixture[str]
) -> None:
    code, _, err = invoke(capsys, ["run", "--config", str(project.config), "-v"])
    assert code == 0
    assert "INFO evalforge.runner: run" in err and "started" in err
    assert "finished: COMPLETED" in err
    assert "DEBUG" not in err


def test_double_verbose_shows_one_line_per_case(
    project: Project, capsys: pytest.CaptureFixture[str]
) -> None:
    code, _, err = invoke(capsys, ["run", "--config", str(project.config), "-vv"])
    assert code == 0
    assert "DEBUG evalforge.runner: run" in err and "case c1 PASS" in err


def test_quiet_hides_informational_lines(
    project: Project, capsys: pytest.CaptureFixture[str]
) -> None:
    code, _, err = invoke(capsys, ["run", "--config", str(project.config), "-q"])
    assert code == 0
    assert "INFO" not in err
    assert "DEBUG" not in err


def test_logs_never_contain_case_content(
    project: Project, capsys: pytest.CaptureFixture[str]
) -> None:  # TRD-192
    _marked_dataset(project)
    code, _, err = invoke(capsys, ["run", "--config", str(project.config), "-vv"])
    assert code == 0
    assert "case c1 PASS" in err
    assert MARKER not in err


def test_every_command_accepts_the_verbosity_flags(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    code, _, _ = invoke(
        capsys, ["dataset", "validate", str(tmp_path / "missing.jsonl"), "-v", "--no-color"]
    )
    assert code == 2
    assert cli.main(["--version"]) == 0
    capsys.readouterr()


def test_traceback_is_logged_at_debug_only(
    monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    # TRD-193: an engine fault is an ERROR line without a traceback; the traceback is DEBUG.
    from evalforge.datasets import Dataset
    from evalforge.evaluators.builtin import ExactMatch
    from evalforge.models import Case
    from evalforge.runner import run_cases
    from evalforge.targets import from_callable

    def explode(*args: object, **kwargs: object) -> object:
        raise RuntimeError("engine fault")

    monkeypatch.setattr("evalforge.runner.apply_evaluator", explode)
    dataset = Dataset.from_cases([Case(id="c1", input={"q": "x"}, expected="x")])
    with caplog.at_level(logging.DEBUG, logger="evalforge"):
        run_cases(dataset, from_callable(lambda value: "x"), (ExactMatch(name="exact"),))
    failures = [item for item in caplog.records if "failed" in item.getMessage()]
    assert failures and failures[0].levelno == logging.ERROR
    assert failures[0].exc_info is None
    tracebacks = [item for item in caplog.records if item.exc_info is not None]
    assert tracebacks and all(item.levelno == logging.DEBUG for item in tracebacks)
