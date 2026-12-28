from datetime import time

from dayctl.models import SCHEDULE_PROFILES
from dayctl.schedule_parse import parse_block


def test_every_profile_line_parses():
    assert parse_block("4:30–6:00 PM  Gym") == (time(16, 30), "Gym")
    assert parse_block("7:00–8:00 AM  App Work") == (time(7), "App Work")
    assert parse_block("4:30  Gym") is None

    for name, profile in SCHEDULE_PROFILES.items():
        for line in profile["schedule"]:
            assert parse_block(line) is not None, (name, line)
