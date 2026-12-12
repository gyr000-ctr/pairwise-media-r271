//! 交错采样内核（桩）。
//!
//! 采样流按字节送入，每两个字节是一个小端 16 位有符号样本；块边界可能落在
//! 半个样本中间，残字节留到下一块拼起来。空块与超过 2 MiB 的块算一次拒绝。
//! 结束时的残留半样本也算一次拒绝。

#[derive(Clone, Debug)]
pub struct SampleScan {
    _priv: (),
}

impl Default for SampleScan {
    fn default() -> Self {
        Self::new()
    }
}

impl SampleScan {
    pub fn new() -> Self {
        todo!("构造扫描器")
    }

    /// 送入一块字节；空块或超长块返回 false 并计一次拒绝。
    pub fn push(&mut self, block: &[u8]) -> bool {
        todo!("接纳一块字节")
    }

    /// 结束输入；残留半样本计一次拒绝，返回是否没有残留。
    pub fn finish(&mut self) -> bool {
        todo!("收尾")
    }

    /// 已接纳的样本数。
    pub fn samples(&self) -> u64 {
        todo!("样本数")
    }

    /// 已接纳样本的有符号合计。
    pub fn sum(&self) -> i64 {
        todo!("合计")
    }

    /// 已接纳样本的峰值绝对值（-32768 计 32768）。
    pub fn peak(&self) -> u32 {
        todo!("峰值")
    }

    /// 相邻样本符号位不同的次数。
    pub fn crossings(&self) -> u64 {
        todo!("过零次数")
    }

    /// 已接纳的样本字节数。
    pub fn accepted_bytes(&self) -> u64 {
        todo!("字节数")
    }

    /// 被拒绝的块数与残片数。
    pub fn rejected(&self) -> u64 {
        todo!("拒绝数")
    }

    pub fn reset(&mut self) {
        todo!("清空状态")
    }
}
