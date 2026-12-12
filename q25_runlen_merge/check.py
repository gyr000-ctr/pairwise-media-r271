# -*- coding: utf-8 -*-
"""验收：只断行为（与只读参照一致 / 合并顺序无关 / 非法输入被拒 / 资源与吞吐）。"""
import time
import tracemalloc

import cases
from core import RunStats
from core.gold import RunStats as GoldStats


def feed(cls, segs, declared=None):
    st = cls()
    for seg in segs:
        if declared is None:
            st.push(seg)
        else:
            st.push(seg, declared)
    return st


def main():
    seen = 0
    for seed, maker, k in (
            (61, cases.ramp, 5), (62, cases.random_pixels, 6), (63, cases.few_runs, 4)):
        data = maker(seed, 4096) if maker is not cases.ramp else maker(4096)
        want = feed(GoldStats, [data]).finish()
        for kk in (1, k, k * 3):
            segs = cases.segments(data, kk, seed + kk)
            got = feed(RunStats, segs).finish()
            assert got == want, "分段 %d 下统计与参照不一致：%r != %r" % (kk, got, want)
        seen += want[0]

    data = cases.few_runs(64, 4096)
    parts = [data[:1000], data[1000:1700], data[1700:3000], data[3000:]]
    want = feed(GoldStats, [data]).finish()
    assert feed(RunStats, parts).finish() == want, "分段送入后的统计与参照不一致"
    # 逐级合成的路径怎么选，结果都要与参照一致
    states = [feed(RunStats, [p]) for p in parts]
    states[0].merge(states[1])
    states[2].merge(states[3])
    states[0].merge(states[2])
    assert states[0].finish() == want, "两两合成路径下统计与参照不一致"
    folded = feed(RunStats, [parts[0]])
    for p in parts[1:]:
        folded.merge(feed(RunStats, [p]))
    assert folded.finish() == want, "逐段累加路径下统计与参照不一致"

    st = RunStats()
    st.push(cases.uniform(9, 512))
    st.push(b"", 0)
    st.push(b"\x01\x02", 5)
    st.push(b"\x07" * (1048576 + 1))
    assert st.rejected == 3, "畸形段未被拒绝（%d）" % st.rejected
    assert st.snapshot() == (512, 1, 512), "拒绝畸形段后状态被改动"
    st.push(b"\x0a" * 4)
    assert st.snapshot() == (516, 2, 512), "拒绝畸形段后入口不可用"
    assert feed(RunStats, [cases.alternating(1024)]).finish() == (1024, 1024, 1), "交替值游程不对"
    assert feed(RunStats, [b""]).finish() == (0, 0, 0), "空输入结果不对"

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
    assert peak <= 16 * 1024, "峰值额外内存 %d 字节超过 16 KB" % peak

    t0 = time.perf_counter()
    st = RunStats()
    for s in segs:
        st.push(s)
    st.finish()
    dt = time.perf_counter() - t0
    mbs = (total / 1048576.0) / dt
    assert mbs >= 3.0, "吞吐 %.2f MB/s 低于 3 MB/s" % mbs

    print("pixels=%d runs=%d peak=%.1f KiB throughput=%.1f MB/s rejected=%d"
          % (seen, st.snapshot()[1], peak / 1024.0, mbs, st.rejected))


if __name__ == "__main__":
    main()
