# -*- coding: utf-8 -*-
"""种子语料：多通道交错的小端定点样本流。"""
import array
import random
import sys


def interleaved(seed, frames=4096, channels=2):
    rng = random.Random(seed)
    vals = []
    for _ in range(frames * channels):
        r = rng.random()
        if r < 0.02:
            vals.append(-32768)
        elif r < 0.04:
            vals.append(32767)
        else:
            vals.append(rng.randrange(-2000, 2000))
    arr = array.array("h", vals)
    if sys.byteorder != "little":
        arr.byteswap()
    return arr.tobytes()


def big(seed, total, channels=2):
    rng = random.Random(seed)
    n = max(1, total // 2)
    arr = array.array("h", (rng.randrange(-30000, 30000) for _ in range(n)))
    if sys.byteorder != "little":
        arr.byteswap()
    data = arr.tobytes()
    return data[:len(data) - (len(data) % (2 * channels))]


def blocks(data, size):
    return [data[k:k + size] for k in range(0, len(data), size)]


def sizes_for(length, step):
    step = max(1, int(step))
    out = []
    left = length
    while left > 0:
        out.append(min(step, left))
        left -= step
    return out
