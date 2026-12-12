# -*- coding: utf-8 -*-
"""游程统计组件（桩）。

每个像素是一个 0..255 的字节，一行像素按段送入：push(block, declared) 里
declared 是上游声明的像素数。块内相邻同值字节构成一个游程。

snapshot() 返回 (pixels, runs, longest)：

    pixels   已接纳的像素总数
    runs     游程总数
    longest  最长游程的像素数

两段之间若前段末值与后段首值相同，它们属于同一个游程。
merge(other) 把另一份统计并入自身，结果应与把两段像素按同一顺序
喂给单个统计一致。

declared 与实际字节数不符、空段、单段超过 1048576 字节，都算一次拒绝且该段不作数。
"""


class RunStats:
    def __init__(self):
        raise NotImplementedError

    def push(self, block, declared=None):
        """接纳一段像素。"""
        raise NotImplementedError

    def merge(self, other):
        """把另一份统计并入自身。"""
        raise NotImplementedError

    def snapshot(self):
        """返回 (pixels, runs, longest)。"""
        raise NotImplementedError

    def finish(self):
        """结束输入，返回最终的三元组。"""
        raise NotImplementedError
