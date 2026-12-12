# -*- coding: utf-8 -*-
"""种子语料：灰度行像素与随机分段。"""
import random


def ramp(total):
    out = bytearray()
    while len(out) < total:
        out += bytes(range(256))
    return bytes(out[:total])


def random_pixels(seed, n=4096):
    rng = random.Random(seed)
    return bytes(rng.randrange(256) for _ in range(n))


def few_runs(seed, n=4096):
    rng = random.Random(seed)
    out = bytearray()
    while len(out) < n:
        val = rng.randrange(256)
        out += bytes((val,)) * rng.randrange(1, 40)
    return bytes(out[:n])


def uniform(val, n=1024):
    return bytes((val,)) * n


def alternating(n=1024):
    return bytes((0, 255) * (n // 2))


def segments(data, k, seed=0):
    rng = random.Random(seed)
    if k <= 1:
        return [data]
    cuts = sorted(rng.randrange(1, len(data)) for _ in range(k - 1))
    out = []
    prev = 0
    for cut in cuts:
        out.append(data[prev:cut])
        prev = cut
    out.append(data[prev:])
    return [seg for seg in out if seg] or [data]


def blocks(data, size):
    return [data[k:k + size] for k in range(0, len(data), size)]
