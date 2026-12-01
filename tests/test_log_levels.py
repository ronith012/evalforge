# Copyright YEAR_OF_INITIAL_PUBLICATION Bodepudi Ronith
# SPDX-License-Identifier: Apache-2.0
"""Log message levels (TRD-191): each library message is logged at the level the spec assigns it.

INFO: run lifecycle. WARNING: recoverable problems (interruption, timeouts, threads still running).
ERROR: an engine fault that ends the run. DEBUG: one line per case, and tracebacks (TRD-193).
"""

from __future__ import annotations

import logging
import time

import pytest

from evalforge.datasets import Dataset
from evalforge.evaluators.builtin import ExactMatch
from evalforge.models import Case
from evalforge.runner import RunOptions, run_cases
from evalforge.targets import from_callable


def _dataset(*ids: str) -> Dataset:
    return Dataset.from_cases([Case(id=item, input={"q": "x"}, expected="x") for item in ids])


def _messages(caplog: pytest.LogCaptureFixture, level: int) -> list[str]:
    return [
        item.getMessage()
        for item in caplog.records
        if item.levelno == level and item.name.startswith("evalforge")
    ]


def test_lifecycle_is_info_and_each_case_is_debug(caplog: pytest.LogCaptureFixture) -> None:
    with caplog.at_level(logging.DEBUG, logger="evalforge"):
        run_cases(_dataset("c1"), from_callable(lambda value: "x"), (ExactMatch(name="exact"),))
    info = _messages(caplog, logging.INFO)
    assert any("started" in item and "1 of 1 cases selected" in item for item in info)
    assert any("finished: COMPLETED" in item for item in info)
    debug = _messages(caplog, logging.DEBUG)
    assert any("case c1 PASS" in item for item in debug)
    assert not _messages(caplog, logging.WARNING)
    assert not _messages(caplog, logging.ERROR)


def test_timeouts_and_threads_still_running_are_warnings(caplog: pytest.LogCaptureFixture) -> None:
    def slow(value: object) -> object:
        time.sleep(0.6)
        return "late"

    with caplog.at_level(logging.DEBUG, logger="evalforge"):
        run_cases(
            _dataset("c1"),
            from_callable(slow),
            (ExactMatch(name="exact"),),
            RunOptions(timeout_seconds=0.05, grace_seconds=0),
        )
    warnings = _messages(caplog, logging.WARNING)
    assert any("c1 timed out" in item for item in warnings)
    assert any("still be running" in item for item in warnings)


def test_interruption_is_a_warning(
    monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    import evalforge.runner as runner

    real = runner._execute
    calls: list[int] = []

    def stop_on_second(*args: object, **kwargs: object) -> object:
        calls.append(1)
        if len(calls) == 2:
            raise KeyboardInterrupt
        return real(*args, **kwargs)  # type: ignore[arg-type]

    monkeypatch.setattr(runner, "_execute", stop_on_second)
    with caplog.at_level(logging.DEBUG, logger="evalforge"):
        run_cases(
            _dataset("c1", "c2", "c3"),
            from_callable(lambda value: "x"),
            (ExactMatch(name="exact"),),
        )
    assert any("interrupted" in item for item in _messages(caplog, logging.WARNING))
    assert not _messages(caplog, logging.ERROR)


def test_engine_fault_is_an_error_and_its_traceback_is_debug(
    monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    def explode(*args: object, **kwargs: object) -> object:
        raise RuntimeError("engine fault")

    monkeypatch.setattr("evalforge.runner.apply_evaluator", explode)
    with caplog.at_level(logging.DEBUG, logger="evalforge"):
        run_cases(_dataset("c1"), from_callable(lambda value: "x"), (ExactMatch(name="exact"),))
    assert any(
        "failed: unexpected RuntimeError" in item for item in _messages(caplog, logging.ERROR)
    )
    assert any("traceback" in item for item in _messages(caplog, logging.DEBUG))
