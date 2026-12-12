# -*- coding: utf-8 -*-
"""交错定点采样统计组件（桩）。

上游把同一份多通道交错样本按任意字节数切块推送：每个样本是小端 16 位有符号整数，
通道按 0,1,...,channels-1 循环交错。块边界可能落在半个样本或半个交错帧中间。

snapshot() 返回 (frames, sums, mins, maxs)：

    frames  已接纳的完整交错帧数（一帧 channels 个样本）
    sums    各通道样本合计（元组，长度 channels，整数精确值）
    mins    各通道最小值（尚无帧时为 0）
    maxs    各通道最大值（尚无帧时为 0）

finish() 时仍残留不足一个交错帧的字节算一次拒绝；非字节输入也算一次拒绝。
"""


class ChannelStats:
    def __init__(self, channels=2):
        raise NotImplementedError

    def push(self, block):
        """接纳一块任意长度的字节。"""
        raise NotImplementedError

    def snapshot(self):
        """返回 (frames, sums, mins, maxs)。"""
        raise NotImplementedError

    def finish(self):
        """结束输入，返回最终的四元组。"""
        raise NotImplementedError
