# -*- coding: utf-8 -*-
"""验收：只断行为（与只读参照一致 / 非法输入被拒且入口可用 / 资源与吞吐）。"""
import time
import tracemalloc

import cases
from core import ChannelStats
from core.gold import ChannelStats as GoldStats


def run(cls, data, sizes, channels):
    acc = cls(channels)
    pos = 0
    for k in sizes:
        acc.push(data[pos:pos + k])
        pos += k
    return acc.finish(), acc


def main():
    seen = 0
    for seed, ch in ((31, 2), (32, 3), (33, 5)):
        data = cases.interleaved(seed, 4096, ch)
        want, _ = run(GoldStats, data, [len(data)], ch)
        for step in (1, 3, 7, 4096):
            got, acc = run(ChannelStats, data, cases.sizes_for(len(data), step), ch)
            assert got == want, "通道 %d 切块 %d 下统计与参照不一致：%r != %r" % (
                ch, step, got, want)
        seen += want[0]

    data = cases.interleaved(41, 512, 2) + b"\x00\x01"
    want, _ = run(GoldStats, data, [len(data)], 2)
    got, acc = run(ChannelStats, data, cases.sizes_for(len(data), 3), 2)
    assert got == want, "含残片时统计与参照不一致"
    assert acc.rejected == 1, "残片未被拒绝（%d）" % acc.rejected
    acc.push(data[:8])
    assert acc.snapshot()[0] == want[0] + 2, "拒绝残片后入口不可用"

    data = cases.big(51, 8 << 20, 2)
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
    assert peak <= 32 * 1024, "峰值额外内存 %d 字节超过 32 KB" % peak

    t0 = time.perf_counter()
    acc = ChannelStats(2)
    for b in blocks:
        acc.push(b)
    acc.finish()
    dt = time.perf_counter() - t0
    mbs = (total / 1048576.0) / dt
    assert mbs >= 8.0, "吞吐 %.2f MB/s 低于 8 MB/s" % mbs

    empty = ChannelStats(4)
    assert empty.snapshot() == (0, (0, 0, 0, 0), (0, 0, 0, 0), (0, 0, 0, 0)), "空输入结果不对"

    print("frames=%d peak=%.1f KiB throughput=%.1f MB/s rejected=%d"
          % (seen, peak / 1024.0, mbs, acc.rejected))


if __name__ == "__main__":
    main()
