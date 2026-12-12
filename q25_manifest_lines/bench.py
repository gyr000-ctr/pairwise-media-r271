# -*- coding: utf-8 -*-
"""只打印指标：文本吞吐与峰值额外内存。"""
import time
import tracemalloc

import cases
from core import ManifestStats


def main():
    data = cases.big_manifest(4 << 20)
    blocks = cases.blocks(data, 4096)
    total = sum(len(b) for b in blocks)
    del data

    tracemalloc.start()
    st = ManifestStats()
    for b in blocks:
        st.feed(b)
    st.finish()
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()

    t0 = time.perf_counter()
    st = ManifestStats()
    for b in blocks:
        st.feed(b)
    st.finish()
    dt = time.perf_counter() - t0

    print("entries=%d comments=%d bad=%d" % (st.entries, st.comments, st.bad))
    print("throughput=%.2f MB/s" % ((total / 1048576.0) / dt))
    print("peak_extra=%.1f KiB" % (peak / 1024.0))


if __name__ == "__main__":
    main()
