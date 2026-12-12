//! 性质测试：与金标逐项一致、与朴素实现一致、任意切分不变、非法块被拒。
use q25_audio_kernel::SampleScan;

fn stream(seed: u64, nbytes: usize) -> Vec<u8> {
    let mut x = seed;
    let mut out = Vec::with_capacity(nbytes);
    for _ in 0..nbytes {
        x ^= x << 13;
        x ^= x >> 7;
        x ^= x << 17;
        out.push((x & 0xFF) as u8);
    }
    out
}

fn naive(data: &[u8]) -> (u64, i64, u32, u64) {
    let mut vals = Vec::new();
    let mut i = 0;
    while i + 1 < data.len() {
        vals.push(i16::from_le_bytes([data[i], data[i + 1]]));
        i += 2;
    }
    let sum: i64 = vals.iter().map(|&v| v as i64).sum();
    let peak = vals.iter().map(|v| v.unsigned_abs()).max().unwrap_or(0) as u32;
    let mut cross = 0u64;
    for k in 1..vals.len() {
        if (vals[k - 1] ^ vals[k]) < 0 {
            cross += 1;
        }
    }
    (vals.len() as u64, sum, peak, cross)
}

fn feed_split(parts: &[&[u8]]) -> SampleScan {
    let mut scan = SampleScan::new();
    for p in parts {
        assert!(scan.push(p), "正常块被拒绝");
    }
    scan.finish();
    scan
}

#[test]
fn golden_rows_match() {
    let text = include_str!("gold_rows.txt");
    let mut rows = 0;
    for line in text.lines() {
        let line = line.trim();
        if line.is_empty() || line.starts_with('#') {
            continue;
        }
        let f: Vec<&str> = line.split_whitespace().collect();
        let seed: u64 = f[0].parse().unwrap();
        let nbytes: usize = f[1].parse().unwrap();
        let want_samples: u64 = f[2].parse().unwrap();
        let want_sum: i64 = f[3].parse().unwrap();
        let want_peak: u64 = f[4].parse().unwrap();
        let want_cross: u64 = f[5].parse().unwrap();
        let data = stream(seed, nbytes);
        let mut scan = SampleScan::new();
        assert!(scan.push(&data), "seed={} 块被拒绝", seed);
        assert!(scan.finish(), "seed={} 收尾报告有残片", seed);
        assert_eq!(scan.samples(), want_samples, "seed={} 样本数", seed);
        assert_eq!(scan.sum(), want_sum, "seed={} 合计", seed);
        assert_eq!(scan.peak() as u64, want_peak, "seed={} 峰值", seed);
        assert_eq!(scan.crossings(), want_cross, "seed={} 过零", seed);
        rows += 1;
    }
    assert!(rows >= 6, "金标行数不足：{}", rows);
}

#[test]
fn matches_naive_over_many_sizes() {
    for nbytes in 0..=90usize {
        let data = stream(0x1234_5678_9ABC_DEF0 ^ nbytes as u64, nbytes);
        let mut scan = SampleScan::new();
        if nbytes > 0 {
            assert!(scan.push(&data));
        }
        let no_residue = scan.finish();
        let (n, sum, peak, cross) = naive(&data);
        assert_eq!(scan.samples(), n, "bytes={} 样本数", nbytes);
        assert_eq!(scan.sum(), sum, "bytes={} 合计", nbytes);
        assert_eq!(scan.peak(), peak, "bytes={} 峰值", nbytes);
        assert_eq!(scan.crossings(), cross, "bytes={} 过零", nbytes);
        assert_eq!(no_residue, nbytes % 2 == 0, "bytes={} 收尾标志", nbytes);
        assert_eq!(scan.rejected(), (nbytes % 2) as u64, "bytes={} 残片计数", nbytes);
    }
    let big = stream(99, 100_000);
    let mut scan = SampleScan::new();
    assert!(scan.push(&big));
    assert!(scan.finish());
    let (n, sum, peak, cross) = naive(&big);
    assert_eq!(
        (scan.samples(), scan.sum(), scan.peak(), scan.crossings()),
        (n, sum, peak, cross)
    );
}

#[test]
fn any_split_gives_same_result() {
    let data = stream(0xABCD_EF01_2345_6789, 1000);
    let want = naive(&data);
    for step in [1usize, 2, 3, 5, 7, 64, 999, 1000] {
        let parts: Vec<&[u8]> = data.chunks(step).collect();
        let scan = feed_split(&parts);
        assert_eq!(
            (scan.samples(), scan.sum(), scan.peak(), scan.crossings()),
            want,
            "step={} 切分后结果与朴素实现不一致",
            step
        );
        assert_eq!(scan.rejected(), 0, "step={} 正常切分被判残片", step);
    }
    let mut one = SampleScan::new();
    for b in &data {
        assert!(one.push(std::slice::from_ref(b)));
    }
    assert!(one.finish());
    assert_eq!(
        (one.samples(), one.sum(), one.peak(), one.crossings()),
        want,
        "逐字节送入结果不一致"
    );
}

#[test]
fn malformed_blocks_are_rejected_without_corrupting_state() {
    let data = stream(7, 64);
    let (n, sum, _peak, _cross) = naive(&data);
    let mut scan = SampleScan::new();
    assert!(scan.push(&data));
    assert!(!scan.push(&[]), "空块未被拒绝");
    assert_eq!(scan.rejected(), 1);
    assert_eq!(scan.samples(), n, "空块改动了样本数");
    let huge = std::vec![0u8; (1 << 21) + 2];
    assert!(!scan.push(&huge), "超长块未被拒绝");
    assert_eq!(scan.rejected(), 2);
    assert_eq!(scan.sum(), sum, "超长块改动了合计");
    let extra = stream(8, 30);
    assert!(scan.push(&extra), "拒绝之后入口不可用");
    assert!(scan.finish());
    let joined = [data, extra].concat();
    let (jn, jsum, jpeak, jcross) = naive(&joined);
    assert_eq!(scan.samples(), jn, "拒绝之后样本数不对");
    assert_eq!(scan.sum(), jsum, "拒绝之后合计不对");
    assert_eq!(scan.peak(), jpeak, "拒绝之后峰值不对");
    assert_eq!(scan.crossings(), jcross, "拒绝之后过零次数不对");
    scan.reset();
    assert_eq!((scan.samples(), scan.sum(), scan.peak(), scan.crossings()), (0, 0, 0, 0));
    assert_eq!(scan.rejected(), 0);
}

#[test]
fn extremes_and_silence_are_counted() {
    let mut scan = SampleScan::new();
    let mut bytes = Vec::new();
    for v in [-32768i16, 32767, 0, 0, -1, 1] {
        bytes.extend_from_slice(&v.to_le_bytes());
    }
    assert!(scan.push(&bytes));
    assert!(scan.finish());
    assert_eq!(scan.samples(), 6);
    assert_eq!(scan.peak(), 32768);
    assert_eq!(scan.sum(), -32768 + 32767 - 1 + 1);
    // -32768 -> 32767 变号, 32767 -> 0 不变号（零按正号算）, 0 -> 0 不变,
    // 0 -> -1 变号, -1 -> 1 变号
    assert_eq!(scan.crossings(), 3);
}
