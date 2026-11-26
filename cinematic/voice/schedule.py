"""Fits the voiced lines to the film by stretching the timeline where a take runs long.

The film's action keeps its own clock ("old" time, as cinematic.py is written).
The finished film runs on "new" time. Knots (old, new) pin each line's start;
between knots time runs linearly, so where a take is longer than the gap the
action before it slows a little instead of the line being rushed or cut.
Both films share one timeline: a radiographer line is timed by the longer of
the two takes.

  python schedule.py      writes schedule.json and prints the knots
"""
import json
import os
import subprocess

from gen import takes, OUT, HERE

GAP = .22                       # breath between consecutive lines
# (old moment, line t0): that moment waits until that line has been said.
# The lieutenants' shot ends at 95.4 and must hold the whole "bones ... organs" line;
# Doc steps into the portal at 119.2 and must have finished speaking.
PINS = [(95.25, 90.0), (119.1, 114.7)]
LENGTH = 135.0                  # the film, old time


def duration(tid):
    with open(os.path.join(OUT, tid + '.json'), encoding='utf-8') as f:
        al = json.load(f)['alignment']
    return al['character_end_times_seconds'][-1]


def build():
    rows = {}
    for tid, vkey, text, t0, t1, who in takes():
        key = round(t0, 3)
        r = rows.setdefault(key, dict(t0=t0, t1=t1, who=who, text=text, ids={}, dur=0.0))
        r['ids'][vkey] = tid
        r['dur'] = max(r['dur'], duration(tid))
    rows = [rows[k] for k in sorted(rows)]
    knots = [(0.0, 0.0)]
    prev_end = 0.0
    done = {}
    pinned = set()
    for r in rows:
        for po, lt0 in PINS:                         # a moment that must wait for a line to finish
            if po < r['t0'] and po not in pinned and lt0 in done:
                o0, n0 = knots[-1]
                knots.append((po, max(n0 + po - o0, done[lt0] + .15)))
                pinned.add(po)
        o0, n0 = knots[-1]
        natural = n0 + (r['t0'] - o0)                # where it falls with no stretch
        start = max(natural, prev_end + GAP)
        knots.append((r['t0'], start))
        r['start'] = start
        r['end'] = start + r['dur']
        if r['ids'].keys() != {'doc'}:               # laugh and lines may overlap nothing else
            pass
        prev_end = r['end']
        done[round(r['t0'], 3)] = r['end']
    for po, lt0 in PINS:
        if po not in pinned and lt0 in done:
            o0, n0 = knots[-1]
            knots.append((po, max(n0 + po - o0, done[lt0] + .15)))
    o, n = knots[-1]
    knots.append((LENGTH, n + LENGTH - o))
    return rows, protect(knots)


# action that must keep its pace (old time): walks, the run in, the page burst and
# the sky, the portal's implosion. Stretch goes into the still moments around them.
KEEP = [(14.0, 23.2), (38.0, 41.0), (64.6, 75.6), (95.2, 97.0), (111.8, 114.8), (119.2, 120.6), (121.6, 124.6)]


def protect(knots):
    out = [knots[0]]
    for (o0, n0), (o1, n1) in zip(knots, knots[1:]):
        span, need = o1 - o0, n1 - n0
        if need <= span + 1e-6:
            out.append((o1, n1))
            continue
        cuts = sorted({o0, o1} | {x for a, b in KEEP for x in (a, b) if o0 < x < o1})
        parts = [(a, b, any(ka <= a and b <= kb for ka, kb in KEEP)) for a, b in zip(cuts, cuts[1:])]
        kept = sum(b - a for a, b, k in parts if k)
        free = span - kept
        slope = (need - kept) / free if free > .05 else need / span
        n = n0
        for a, b, k in parts:
            n += (b - a) * (1.0 if k and free > .05 else slope)
            out.append((b, n))
    return out


def warp_new(knots, t_old):
    for (o0, n0), (o1, n1) in zip(knots, knots[1:]):
        if t_old <= o1:
            return n0 + (t_old - o0) * (n1 - n0) / max(o1 - o0, 1e-9)
    o, n = knots[-1]
    return n + t_old - o


def main():
    rows, knots = build()
    prev = knots[0]
    for (o, n) in knots[1:]:
        so, sn = o - prev[0], n - prev[1]
        slow = sn / so if so > 0 else 1
        mark = f'  x{slow:.2f} slower' if slow > 1.01 else ''
        print(f'old {prev[0]:6.2f}-{o:6.2f} -> new {prev[1]:6.2f}-{n:6.2f}{mark}')
        prev = (o, n)
    print('length', round(knots[-1][1], 2))
    with open(os.path.join(HERE, 'schedule.json'), 'w', encoding='utf-8') as f:
        json.dump(dict(knots=knots, lines=rows), f, indent=1)


if __name__ == '__main__':
    main()
