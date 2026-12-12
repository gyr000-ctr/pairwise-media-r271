# -*- coding: utf-8 -*-
"""清单行统计组件（桩）。

每段清单是一串文本行，行结束符是 LF，行尾的 CR 属于结束符的一部分。每行三类之一：

    空行      去掉行尾 CR 后长度为 0
    注释行    以 # 开头
    条目行    <a>:<b> 两段十进制数字、各 1 到 9 位、值小于 2 的 31 次方

其余一律算畸形行。单行去掉 CR 后超过 256 字节也算畸形行，该行余下部分不再参与解析。
调用方把同一份清单按任意字节数切成若干块依次传入 feed()，结束后调用 finish()；
结束时若没有结尾换行，残留字节按最后一行处理。

snapshot() 返回 (entries, sum_a, sum_b, max_b, comments, blanks, bad)。
"""


class ManifestStats:
    def __init__(self):
        raise NotImplementedError

    def feed(self, chunk):
        """接纳一块字节。"""
        raise NotImplementedError

    def finish(self):
        """结束输入，把残留字节按最后一行处理。"""
        raise NotImplementedError

    def snapshot(self):
        """返回 (entries, sum_a, sum_b, max_b, comments, blanks, bad)。"""
        raise NotImplementedError
