"""Leaves that something pushes through: each plant near a wolf's way leans aside as it comes, springs back and shivers. Worked out once, then looked up."""
import math

import bpy
import numpy as np
from mathutils import Quaternion, Vector


class Thicket:
    HZ = 60

    def __init__(self, plants, ways, t0, t1, wake, reach=.95, lean=58):
        """ways: functions w -> (x, y, _, speed, heading); wake: [when each begins to stir]"""
        self.t0, self.q = t0, []
        n = int((t1 - t0) * self.HZ) + 1
        P = np.array([(o.location.x, o.location.y) for o in plants])
        acc = np.zeros((len(plants), n, 2))
        rnd = np.random.default_rng(12)
        ph = rnd.uniform(0, 6.28, len(plants))
        for way, t_ in zip(ways, wake):
            for j in range(n):
                w = t0 + j / self.HZ
                x, y, _, v, h = way(w)
                h = np.array(h, float)
                m = np.linalg.norm(h)
                if m < 1e-6:
                    h = np.array(way(t_ + 1.2)[4], float)
                    m = np.linalg.norm(h)
                h /= m
                c = np.array((x, y))
                a = np.clip((P - c) @ h, -.55, 1.05)      # the nearest place along its body
                d = P - (c + a[:, None] * h)
                r = np.linalg.norm(d, axis=1)
                k = np.clip(1 - r / reach, 0, 1)
                k = k * k * (3 - 2 * k)
                side = np.where(r[:, None] > .04, d / np.maximum(r, 1e-6)[:, None], np.array((-h[1], h[0])))
                go = np.clip((w - t_) / .5, 0, 1)         # until it moves, it only stirs
                stir = .13 * np.sin(w * 17 + ph) * max(0, math.sin(w * 2.9 + t_)) ** 3 * (1 - go) * (w > t_ - 2.0)
                acc[:, j] += ((k * go + k * stir)[:, None] * (side + h * .35)) * math.radians(lean)
        x, v = np.zeros((len(plants), 2)), np.zeros((len(plants), 2))
        self.x = np.zeros((n, len(plants), 2))
        for j in range(n):                                # a springy stalk
            for _ in range(2):
                v += ((acc[:, j] - x) * 190 - v * 11) / (2 * self.HZ)
                x = x + v / (2 * self.HZ)
            self.x[j] = x
        for i, o in enumerate(plants):
            if np.abs(self.x[:, i]).max() > .01:
                o.rotation_mode = 'QUATERNION' if o.rotation_mode != 'QUATERNION' else o.rotation_mode
                self.q.append((i, o, o.rotation_euler.to_quaternion()))
        print('THICKET', len(self.q), 'plants stir', flush=True)

    def set(self, w):
        j = min(max((w - self.t0) * self.HZ, 0), len(self.x) - 1.001)
        i, k = int(j), j - int(j)
        X = self.x[i] * (1 - k) + self.x[i + 1] * k
        for n, o, q in self.q:
            a = float(np.hypot(*X[n]))
            o.rotation_quaternion = (Quaternion((-X[n][1] / a, X[n][0] / a, 0), a) @ q) if a > 1e-4 else q
