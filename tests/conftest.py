"""Fails a whole-suite run when the number of collected tests changes unnoticed."""

from pathlib import Path

EXPECTED_TESTS = 30


def pytest_collection_finish(session):
    # A run of chosen files or tests, or one whose collection already failed, is not checked.
    whole = not session.config.option.keyword and all(Path(a).is_dir() for a in session.config.args)
    if whole and not session.testsfailed and len(session.items) != EXPECTED_TESTS:
        raise RuntimeError(f"expected {EXPECTED_TESTS} tests, collected {len(session.items)}")
