# Copyright YEAR_OF_INITIAL_PUBLICATION Bodepudi Ronith
# SPDX-License-Identifier: Apache-2.0
"""Logging (TRD-190 to TRD-194; CLI_SPECIFICATION §1.1).

The library logs under the ``evalforge`` logger and adds a ``NullHandler``. It prints nothing unless
the application configures logging. The command line configures one handler on standard error.

What is logged: run IDs, case IDs, statuses, counts, and timings. Never case inputs, outputs,
expected values, or evaluator details (TRD-192). Tracebacks are logged at DEBUG only (TRD-193).
"""

from __future__ import annotations

import logging
import sys
from typing import Final

ROOT: Final = "evalforge"
_CLI_MARK: Final = "_evalforge_cli_handler"


def get_logger(name: str) -> logging.Logger:
    """The logger for one part of the library, for example ``get_logger("runner")``."""
    return logging.getLogger(f"{ROOT}.{name}")


def level_for(verbosity: int, quiet: bool) -> int:
    """Map flags to a level: -q errors; default warnings; -v lifecycle; -vv per case."""
    if quiet:
        return logging.ERROR
    if verbosity >= 2:
        return logging.DEBUG
    if verbosity == 1:
        return logging.INFO
    return logging.WARNING


def configure_cli(verbosity: int, quiet: bool) -> None:
    """Install the command line's handler on standard error. A second call replaces the first."""
    logger = logging.getLogger(ROOT)
    for handler in list(logger.handlers):
        if getattr(handler, _CLI_MARK, False):
            logger.removeHandler(handler)
    handler = logging.StreamHandler(sys.stderr)
    handler.setFormatter(logging.Formatter("%(levelname)s %(name)s: %(message)s"))
    setattr(handler, _CLI_MARK, True)
    logger.addHandler(handler)
    logger.setLevel(level_for(verbosity, quiet))
