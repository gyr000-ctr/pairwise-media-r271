# -*- coding: utf-8 -*-
"""只打印指标：像素吞吐与峰值额外内存。"""
import time
import tracemalloc

import cases
from core import RunStats


def main():
    data = cases.ramp(4 << 20)
    segs = cases.blocks(data, 4096)
    total = sum(len(s) for s in segs)
    del data

    tracemalloc.start()
    st = RunStats()
    for s in segs:
        st.push(s)
    st.finish()
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()

    t0 = time.perf_counter()
    st = RunStats()
    for s in segs:
        st.push(s)
    st.finish()
    dt = time.perf_counter() - t0

    print("pixels=%d runs=%d longest=%d rejected=%d" % (
        st.snapshot() + (st.rejected,)))
    print("throughput=%.2f MB/s" % ((total / 1048576.0) / dt))
    print("peak_extra=%.1f KiB" % (peak / 1024.0))


if __name__ == "__main__":
    main()
