# -*- coding: utf-8 -*-
"""只打印指标：吞吐与峰值额外内存。"""
import time
import tracemalloc

import cases
from core import ChannelStats


def main():
    data = cases.big(5, 8 << 20, 2)
    blocks = cases.blocks(data, 1 << 16)
    total = sum(len(b) for b in blocks)
    del data

    tracemalloc.start()
    acc = ChannelStats(2)
    for b in blocks:
        acc.push(b)
    acc.finish()
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()

    t0 = time.perf_counter()
    acc = ChannelStats(2)
    for b in blocks:
        acc.push(b)
    acc.finish()
    dt = time.perf_counter() - t0

    frames, sums, mins, maxs = acc.snapshot()
    print("frames=%d sums=%r" % (frames, sums))
    print("mins=%r maxs=%r rejected=%d" % (mins, maxs, acc.rejected))
    print("throughput=%.2f MB/s" % ((total / 1048576.0) / dt))
    print("peak_extra=%.1f KiB" % (peak / 1024.0))


if __name__ == "__main__":
    main()
