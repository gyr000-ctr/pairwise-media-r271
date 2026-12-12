# -*- coding: utf-8 -*-
"""验收：只断行为（与只读参照一致 / 非法输入被跳过且入口可用 / 资源与吞吐）。"""
import time
import tracemalloc

import cases
from core import ManifestStats
from core.gold import ManifestStats as GoldStats


def run(cls, data, sizes):
    st = cls()
    pos = 0
    for k in sizes:
        st.feed(data[pos:pos + k])
        pos += k
    st.finish()
    return st.snapshot(), st


def main():
    seen = 0
    for seed in (71, 72, 73):
        data = cases.manifest(seed, 400)
        want, _ = run(GoldStats, data, [len(data)])
        for step in (1, 3, 64, 4096):
            got, st = run(ManifestStats, data, cases.sizes_for(len(data), step))
            assert got == want, "切块 %d 下统计与参照不一致：%r != %r" % (step, got, want)
        seen += want[0]

    for data in (
            cases.long_line(400),
            b"1:2\r\n3:4",
            b"12:34\r",
            cases.entry(5, 6, True),
            b"",
            b"\n\n\n",
            b"1:2\x00\n5:6\n",
    ):
        want, _ = run(GoldStats, data, [len(data)])
        for step in (1, 2, 4096):
            got, st = run(ManifestStats, data, cases.sizes_for(len(data), step))
            assert got == want, "畸形语料切块 %d 下统计与参照不一致：%r != %r" % (
                step, got, want)

    st = ManifestStats()
    st.feed(b"100:200\nbad\x01line\n300:400\n")
    assert st.snapshot()[0] == 2, "畸形行影响了后续条目"
    st.feed(b"500:600\n")
    assert st.snapshot()[0] == 3, "畸形行之后入口不可用"
    assert st.snapshot()[6] >= 1, "畸形行未被拒绝"

    data = cases.big_manifest(4 << 20)
    small = cases.blocks(data, 2048)
    blocks = cases.blocks(data, 4096)
    total = sum(len(b) for b in blocks)
    del data

    tracemalloc.start()
    st = ManifestStats()
    for b in small:
        st.feed(b)
    st.finish()
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    del small
    assert peak <= 8 * 1024, "峰值额外内存 %d 字节超过 8 KB" % peak

    t0 = time.perf_counter()
    st = ManifestStats()
    for b in blocks:
        st.feed(b)
    st.finish()
    dt = time.perf_counter() - t0
    mbs = (total / 1048576.0) / dt
    assert mbs >= 4.0, "吞吐 %.2f MB/s 低于 4 MB/s" % mbs

    print("entries=%d peak=%.1f KiB throughput=%.1f MB/s bad=%d"
          % (seen, peak / 1024.0, mbs, st.bad))


if __name__ == "__main__":
    main()
