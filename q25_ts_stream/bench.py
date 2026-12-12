# -*- coding: utf-8 -*-
"""只打印指标：包吞吐与峰值额外内存。"""
import time
import tracemalloc

import cases
from core import TsScanner


def main():
    data = cases.big_stream(7, 8 << 20)
    blocks = cases.blocks(data, 4096)
    total = sum(len(b) for b in blocks)
    del data

    tracemalloc.start()
    sc = TsScanner()
    for b in blocks:
        sc.feed(b)
    sc.finish()
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()

    t0 = time.perf_counter()
    sc = TsScanner()
    for b in blocks:
        sc.feed(b)
    sc.finish()
    dt = time.perf_counter() - t0

    print("packets=%d rejected=%d jumps=%d" % (sc.accepted(), sc.rejected(), sc.discontinuity()))
    print("throughput=%.2f MB/s" % ((total / 1048576.0) / dt))
    print("peak_extra=%.1f KiB" % (peak / 1024.0))


if __name__ == "__main__":
    main()
