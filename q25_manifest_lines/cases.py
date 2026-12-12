# -*- coding: utf-8 -*-
"""种子语料：混排正常行、注释、空行、畸形行与超长行的清单。"""
import random


def entry(a, b, crlf=False):
    line = b"%d:%d" % (a, b)
    return line + (b"\r\n" if crlf else b"\n")


def manifest(seed, n_lines=400):
    rng = random.Random(seed)
    out = bytearray()
    for i in range(n_lines):
        r = rng.random()
        crlf = (i % 3) == 0
        if r < 0.55:
            out += entry(rng.randrange(0, 100000), rng.randrange(0, 1 << 20), crlf)
        elif r < 0.65:
            out += b"\r\n" if crlf else b"\n"
        elif r < 0.78:
            out += b"# seg " + b"%d" % rng.randrange(1000) + (b"\r\n" if crlf else b"\n")
        elif r < 0.86:
            out += b"broken-line" + (b"\r\n" if crlf else b"\n")
        elif r < 0.93:
            out += b"%d:%d\x01\n" % (rng.randrange(1000), rng.randrange(1000))
        else:
            out += b"7:" + b"9" * rng.randrange(1, 12) + b"\n"
    return bytes(out)


def big_manifest(total):
    out = bytearray()
    i = 0
    while len(out) < total:
        out += b"%d:%d\r\n" % (i & 0xFFF, (i * 37) & 0xFFFFF)
        i += 1
    return bytes(out[:total])


def long_line(n=400):
    return b"1:" + b"3" * n + b"\n"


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
