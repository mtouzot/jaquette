"""Everything under tests/live talks to the real API: mark it automatically."""

from pathlib import Path

import pytest

HERE = Path(__file__).parent


def pytest_collection_modifyitems(items):
    # This hook receives the tests of the *whole* session, not only this folder.
    for item in items:
        if HERE in item.path.parents:
            item.add_marker(pytest.mark.network)
