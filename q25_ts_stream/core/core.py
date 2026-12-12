# -*- coding: utf-8 -*-
"""传输流扫描组件（桩）。

线上是 188 字节定长的传输流包，字段顺序排列、包之间无空隙：

    b0       同步字节，固定 0x47
    b1       标志字节（bit7 传输错误、bit6 载荷起始，其余保留）
    b2, b3   包标识，大端 16 位
    b4       连续计数，取值 0..15，每包逐次加一后回绕
    b5       变长填充段的长度，0..183 合法
    b6..187  填充段与载荷；载荷自 b6 加上填充段长度 起直到包尾

调用方把同一段流按任意字节数切成若干块依次传入 feed()，结束后调用 finish()。

同步字节对不上时逐字节后移重新找同步；填充段长度超过 183 的包算坏包，
同样后移一个字节重新找。块尾不足一个包的部分留待后续字节。
"""


class TsScanner:
    def __init__(self):
        raise NotImplementedError

    def feed(self, chunk):
        """接纳一块字节。"""
        raise NotImplementedError

    def finish(self):
        """结束输入；仍残留不足一个包的字节算一个坏包。"""
        raise NotImplementedError

    def accepted(self):
        """返回已接纳的包数。"""
        raise NotImplementedError

    def rejected(self):
        """返回坏包数（含结尾残片）。"""
        raise NotImplementedError

    def payload_bytes(self):
        """返回已接纳包的载荷总字节数。"""
        raise NotImplementedError

    def discontinuity(self):
        """返回同一包标识上连续计数跳变的次数。"""
        raise NotImplementedError

    def pid_counts(self):
        """返回 {包标识: 包数}。"""
        raise NotImplementedError
