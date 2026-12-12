# -*- coding: utf-8 -*-
"""验收：只断行为（与只读参照一致 / 非法输入被拒且入口可用 / 资源与吞吐）。"""
import time
import tracemalloc

import cases
from core import TsScanner
from core.gold import TsScanner as GoldScanner


def run(cls, data, sizes):
    sc = cls()
    pos = 0
    for k in sizes:
        sc.feed(data[pos:pos + k])
        pos += k
    sc.finish()
    return (
        sorted(sc.pid_counts().items()),
        sc.payload_bytes(),
        sc.rejected(),
        sc.accepted(),
        sc.discontinuity(),
    )


def main():
    seen = 0
    for seed in (11, 12, 13):
        data = cases.make_stream(seed, 48, 9, 2)
        want = run(GoldScanner, data, [len(data)])
        for step in (1, 7, 188, 4096):
            got = run(TsScanner, data, cases.sizes_for(len(data), step))
            assert got == want, "切块 %d 下统计与参照不一致：%r != %r" % (step, got, want)
        seen += want[3]

    data = cases.big_stream(21, 8 << 20)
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
    assert peak <= 64 * 1024, "峰值额外内存 %d 字节超过 64 KB" % peak

    t0 = time.perf_counter()
    sc = TsScanner()
    for b in blocks:
        sc.feed(b)
    sc.finish()
    dt = time.perf_counter() - t0
    mbs = (total / 1048576.0) / dt
    assert mbs >= 8.0, "吞吐 %.2f MB/s 低于 8 MB/s" % mbs

    bad = cases.packet(0x0100, 3, 200)
    good = cases.packet(0x0201, 4, 8, b"\xaa\xbb")
    sc = TsScanner()
    sc.feed(b"zz" + bad + good)
    assert sc.accepted() == 1, "坏包之后的好包未被接纳"
    assert sc.rejected() >= 1, "坏包未被拒绝"
    sc.feed(good)
    assert sc.pid_counts().get(0x0201) == 2, "拒绝坏包之后入口不可用"

    sc = TsScanner()
    sc.feed(good[:-1])
    sc.finish()
    assert sc.accepted() == 0, "半个包不该被接纳"
    assert sc.rejected() == 1, "结尾残片未被拒绝"

    print("packets=%d rejected=%d jumps=%d peak=%.1f KiB throughput=%.1f MB/s"
          % (seen, sc.rejected(), sc.discontinuity(), peak / 1024.0, mbs))


if __name__ == "__main__":
    main()
