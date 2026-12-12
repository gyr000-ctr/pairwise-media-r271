# -*- coding: utf-8 -*-
"""种子语料：带填充段、假同步与坏填充长度的传输流。"""
import random

MAGIC = 0x47
SIZE = 188
MAX_ADAPT = 183
PIDS = (0x0100, 0x0101, 0x0200, 0x1FFF)


def packet(pid, cc, adapt, payload=b"", corrupt=None):
    body = bytearray(SIZE)
    body[0] = MAGIC
    body[1] = 0x40
    body[2] = (pid >> 8) & 0xFF
    body[3] = pid & 0xFF
    body[4] = cc & 0x0F
    body[5] = adapt
    room = MAX_ADAPT - adapt
    data = bytes(payload)[:room].ljust(room, b"\x00")
    body[6:6 + room] = data
    if corrupt == "sync":
        body[0] = 0x46
    elif corrupt == "adapt":
        body[5] = 200
    return bytes(body)


def make_stream(seed, n_packets=48, corrupt_every=9, garbage=2):
    rng = random.Random(seed)
    cc = dict((p, 0) for p in PIDS)
    out = bytearray()
    for i in range(n_packets):
        pid = PIDS[i % len(PIDS)]
        cur = cc[pid]
        cc[pid] = (cur + 1) & 0x0F
        adapt = rng.randrange(0, 26)
        room = MAX_ADAPT - adapt
        payload = bytes(rng.randrange(256) for _ in range(room))
        bad = None
        if corrupt_every and i and i % corrupt_every == 0:
            bad = "adapt" if (i // corrupt_every) % 2 else "sync"
        out += packet(pid, cur, adapt, payload, bad)
        if garbage and i and i % 11 == 5:
            out += bytes(rng.randrange(1, 0x40) for _ in range(garbage))
    if garbage:
        out += b"\x01\x02\x03"
    return bytes(out)


def big_stream(seed, total):
    rng = random.Random(seed)
    out = bytearray()
    i = 0
    while len(out) < total:
        pid = PIDS[i % len(PIDS)]
        adapt = rng.randrange(0, 26)
        room = MAX_ADAPT - adapt
        out += packet(pid, i & 0x0F, adapt, bytes(rng.randrange(256) for _ in range(room)))
        i += 1
    return bytes(out[:total])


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
