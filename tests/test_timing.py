"""Limits of the pauses between key and pointer events."""

from __future__ import annotations

import pytest

from vnc_remote_control.domain.timing import RfbTimings


@pytest.mark.os_agnostic
@pytest.mark.parametrize("seconds", [-0.1, float("nan"), float("inf"), 3600.1])
def test_a_pause_nobody_can_wait_for_is_refused(seconds: float) -> None:
    """time.sleep would refuse or never return, with the key already held down."""
    with pytest.raises(ValueError, match="key_up_gap must be between 0 and 3600 seconds"):
        RfbTimings(key_up_gap=seconds)


@pytest.mark.os_agnostic
@pytest.mark.parametrize("seconds", [0.0, 3600.0])
def test_the_limits_themselves_are_accepted(seconds: float) -> None:
    """No pause and a whole hour are both possible."""
    assert RfbTimings(key_up_gap=seconds).key_up_gap == seconds
