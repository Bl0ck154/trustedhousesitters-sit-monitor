"""Use the active housing window before general observation-only results."""
import datetime as dt

import housing_plan as plan


def alert_lane(item, window, stays, permanent=False):
    try:
        arrival = dt.date.fromisoformat(str(item["start"]))
        if window[0] <= arrival <= window[1] and not any(
                plan.overlaps(item, stay) for stay in stays):
            return 0
    except (KeyError, TypeError, ValueError):
        pass
    return 2 if permanent else 1
