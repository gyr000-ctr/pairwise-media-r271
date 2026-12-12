//! 指标打印：吞吐、堆分配次数、内核输出。
use std::alloc::{GlobalAlloc, Layout, System};
use std::hint::black_box;
use std::sync::atomic::{AtomicUsize, Ordering};
use std::time::Instant;

use q25_audio_kernel::SampleScan;

struct Counting;

static ALLOCS: AtomicUsize = AtomicUsize::new(0);

unsafe impl GlobalAlloc for Counting {
    unsafe fn alloc(&self, layout: Layout) -> *mut u8 {
        ALLOCS.fetch_add(1, Ordering::Relaxed);
        System.alloc(layout)
    }

    unsafe fn dealloc(&self, ptr: *mut u8, layout: Layout) {
        System.dealloc(ptr, layout)
    }

    unsafe fn realloc(&self, ptr: *mut u8, layout: Layout, new_size: usize) -> *mut u8 {
        ALLOCS.fetch_add(1, Ordering::Relaxed);
        System.realloc(ptr, layout, new_size)
    }
}

#[global_allocator]
static GLOBAL: Counting = Counting;

const MIN_GBPS: f64 = 1.0;

fn main() {
    const BYTES: usize = 1 << 20;
    const ROUNDS: usize = 64;

    let mut buf = std::vec![0u8; BYTES];
    let mut x: u64 = 0x243F_6A88_85A3_08D3;
    for b in buf.iter_mut() {
        x ^= x << 13;
        x ^= x >> 7;
        x ^= x << 17;
        *b = (x & 0xFF) as u8;
    }

    let view: &[u8] = black_box(&buf[..]);
    let mut scan = SampleScan::new();
    let before = ALLOCS.load(Ordering::Relaxed);
    let start = Instant::now();
    for _ in 0..ROUNDS {
        scan.push(black_box(view));
    }
    let elapsed = start.elapsed();
    let allocs = ALLOCS.load(Ordering::Relaxed) - before;

    let gbps = (BYTES * ROUNDS) as f64 / elapsed.as_secs_f64() / 1e9;
    std::println!("samples={} bytes={}", scan.samples(), scan.accepted_bytes());
    std::println!("allocs_during_push={}", allocs);
    std::println!("throughput={:.2} GB/s", gbps);
    std::println!(
        "sum={} peak={} crossings={}",
        scan.sum(),
        scan.peak(),
        scan.crossings()
    );

    assert_eq!(scan.accepted_bytes(), (BYTES * ROUNDS) as u64, "字节数不对");
    assert_eq!(allocs, 0, "处理期间出现 {} 次堆分配", allocs);
    assert!(gbps >= MIN_GBPS, "吞吐 {:.2} GB/s 低于 {} GB/s", gbps, MIN_GBPS);
    assert!(!scan.push(&[]), "空块未被拒绝");
}

