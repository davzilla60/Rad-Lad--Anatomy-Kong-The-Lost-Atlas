"""The voiced film's clock against the action's.

cinematic.py is written in "old" time. The voiced lines (cinematic/voice/schedule.json)
stretch it where a take runs long, so the finished film runs on "new" time.
Without a schedule both clocks are the same.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SCHEDULE = os.path.join(HERE, '..', 'voice', 'schedule.json')
KNOTS = [(0.0, 0.0)]
LINES = []
if os.path.exists(SCHEDULE):
    with open(SCHEDULE, encoding='utf-8') as f:
        _s = json.load(f)
    KNOTS = [tuple(k) for k in _s['knots']]
    LINES = _s['lines']


def _map(t, a, b):
    pts = [(k[a], k[b]) for k in KNOTS]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if t <= x1:
            return y0 + (t - x0) * (y1 - y0) / max(x1 - x0, 1e-9)
    x, y = pts[-1]
    return y + t - x


def old_of(t_new):
    return _map(t_new, 1, 0)


def new_of(t_old):
    return _map(t_old, 0, 1)


def length(old_length=135.0):
    return new_of(old_length)
