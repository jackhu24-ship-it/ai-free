// ==============================================================================
// PHANTOM GRID :: ARIA TITAN (Rust Microsecond Quant Engine)
// 模組: lib.rs
// 作者: 🎖️ 霸丸總指揮官 Jack Hu ✕ 特戰軍團 PHANTOM GRID
// 職責:
//   1. Bellman-Ford 負權環微秒級外匯/加密貨幣三角套利檢測
//   2. 夏農熵 (Shannon Entropy) 市場噪聲與秩序過濾器
//   3. 微積分回歸斜率 (Calculus Linear Regression Slope & R^2)
//   4. 零 GC、記憶體安全、C-ABI 導出供 Python ctypes 極速零拷貝調用
// ==============================================================================

use std::f64;

pub mod orderbook;
#[path = "../../src/hardware/vram_sentry.rs"]
pub mod vram_sentry;
pub use orderbook::*;

pub mod graph_router;
pub use graph_router::*;

/// ---------------------------------------------------------------------------
/// 1. 負權環三角套利計算核心 (Bellman-Ford Negative Cycle Detection)
/// ---------------------------------------------------------------------------
/// 給定貨幣間兌換匯率矩陣 rates[N][N]，其中 rates[i * N + j] 代表 1 單位貨幣 i 兌換貨幣 j 的比率。
/// 邊權重定義為: weight(i, j) = -ln(rates[i, j] * (1.0 - fee))
/// 若存在負權環，則沿著環兌換的乘積 > 1.0 (套利獲利)。
pub fn detect_negative_cycle(
    rates: &[f64],
    n: usize,
    fee_rate: f64,
) -> (bool, f64, Vec<usize>) {
    if n < 3 || rates.len() < n * n {
        return (false, 0.0, Vec::new());
    }

    // 建立權重矩陣
    let mut weights = vec![0.0; n * n];
    for i in 0..n {
        for j in 0..n {
            let idx = i * n + j;
            let r = rates[idx];
            if i == j {
                weights[idx] = 0.0;
            } else if r > 0.0 {
                let net_rate = r * (1.0 - fee_rate);
                if net_rate > 0.0 {
                    weights[idx] = -net_rate.ln();
                } else {
                    weights[idx] = f64::INFINITY;
                }
            } else {
                weights[idx] = f64::INFINITY;
            }
        }
    }

    // Bellman-Ford 演算法
    let mut dist = vec![0.0; n];
    let mut parent = vec![usize::MAX; n];

    // 松弛 N - 1 次
    for _ in 0..(n - 1) {
        for u in 0..n {
            for v in 0..n {
                if u == v {
                    continue;
                }
                let w = weights[u * n + v];
                if w.is_finite() && dist[u] + w < dist[v] - 1e-9 {
                    dist[v] = dist[u] + w;
                    parent[v] = u;
                }
            }
        }
    }

    // 第 N 次松弛檢測負權環
    let mut cycle_start = usize::MAX;
    for u in 0..n {
        for v in 0..n {
            if u == v {
                continue;
            }
            let w = weights[u * n + v];
            if w.is_finite() && dist[u] + w < dist[v] - 1e-9 {
                cycle_start = v;
                break;
            }
        }
        if cycle_start != usize::MAX {
            break;
        }
    }

    if cycle_start == usize::MAX {
        return (false, 0.0, Vec::new());
    }

    // 回溯尋找環節點
    let mut curr = cycle_start;
    for _ in 0..n {
        if parent[curr] != usize::MAX {
            curr = parent[curr];
        }
    }

    let mut cycle = Vec::new();
    let mut trace = curr;
    cycle.push(trace);
    loop {
        trace = parent[trace];
        if trace == usize::MAX {
            break;
        }
        cycle.push(trace);
        if trace == curr && cycle.len() > 1 {
            break;
        }
    }
    cycle.reverse();

    // 計算套利利潤比率
    let mut total_multiplier = 1.0;
    for i in 0..(cycle.len() - 1) {
        let u = cycle[i];
        let v = cycle[i + 1];
        let r = rates[u * n + v] * (1.0 - fee_rate);
        total_multiplier *= r;
    }

    let profit_pct = (total_multiplier - 1.0) * 100.0;
    (profit_pct > 0.0, profit_pct, cycle)
}

/// ---------------------------------------------------------------------------
/// 2. 夏農熵 (Shannon Entropy) 市場噪聲計算核心
/// ---------------------------------------------------------------------------
pub fn compute_shannon_entropy(returns: &[f64], bins: usize) -> f64 {
    let len = returns.len();
    if len < bins || bins < 2 {
        return 1.0; // 樣本不足視為完全混亂 (1.0)
    }

    let mut min_val = f64::INFINITY;
    let mut max_val = f64::NEG_INFINITY;
    for &x in returns {
        if x < min_val {
            min_val = x;
        }
        if x > max_val {
            max_val = x;
        }
    }

    if (max_val - min_val).abs() < 1e-12 {
        return 0.0; // 無波動，熵為 0
    }

    let range = max_val - min_val;
    let mut counts = vec![0usize; bins];

    for &x in returns {
        let mut b = (((x - min_val) / range) * (bins as f64)).floor() as usize;
        if b >= bins {
            b = bins - 1;
        }
        counts[b] += 1;
    }

    let mut entropy = 0.0;
    let total = len as f64;
    for &c in &counts {
        if c > 0 {
            let p = (c as f64) / total;
            entropy -= p * p.log2();
        }
    }

    let max_entropy = (bins as f64).log2();
    if max_entropy > 0.0 {
        (entropy / max_entropy).clamp(0.0, 1.0)
    } else {
        0.0
    }
}

/// ---------------------------------------------------------------------------
/// 3. 微積分線性回歸斜率 (Calculus Least Squares Slope & R^2)
/// ---------------------------------------------------------------------------
pub fn compute_linear_regression(x: &[f64], y: &[f64]) -> (f64, f64, f64) {
    let n = x.len().min(y.len());
    if n < 2 {
        return (0.0, 0.0, 0.0);
    }

    let mut sum_x = 0.0;
    let mut sum_y = 0.0;
    let mut sum_xy = 0.0;
    let mut sum_xx = 0.0;
    let mut sum_yy = 0.0;

    for i in 0..n {
        let xi = x[i];
        let yi = y[i];
        sum_x += xi;
        sum_y += yi;
        sum_xy += xi * yi;
        sum_xx += xi * xi;
        sum_yy += yi * yi;
    }

    let nf = n as f64;
    let denominator_m = nf * sum_xx - sum_x * sum_x;
    if denominator_m.abs() < 1e-12 {
        return (0.0, sum_y / nf, 0.0);
    }

    let slope = (nf * sum_xy - sum_x * sum_y) / denominator_m;
    let intercept = (sum_y - slope * sum_x) / nf;

    // 計算 R^2 決定係數
    let denominator_r = (denominator_m * (nf * sum_yy - sum_y * sum_y)).sqrt();
    let r2 = if denominator_r.abs() > 1e-12 {
        let r = (nf * sum_xy - sum_x * sum_y) / denominator_r;
        (r * r).clamp(0.0, 1.0)
    } else {
        0.0
    };

    (slope, intercept, r2)
}

/// ---------------------------------------------------------------------------
/// 4. C-ABI 導出介面 (供 Python ctypes / C 零拷貝調用)
/// ---------------------------------------------------------------------------

#[no_mangle]
pub extern "C" fn titan_detect_triangular_arbitrage(
    rates_ptr: *const f64,
    n: usize,
    fee_rate: f64,
    out_profit: *mut f64,
    out_path: *mut i32,
    max_path_len: usize,
) -> i32 {
    if rates_ptr.is_null() || out_profit.is_null() || out_path.is_null() || n < 3 {
        return -1;
    }

    let rates_slice = unsafe { std::slice::from_raw_parts(rates_ptr, n * n) };
    let (found, profit, path) = detect_negative_cycle(rates_slice, n, fee_rate);

    unsafe {
        *out_profit = profit;
        let copy_len = path.len().min(max_path_len);
        for i in 0..copy_len {
            *out_path.add(i) = path[i] as i32;
        }
        if copy_len < max_path_len {
            *out_path.add(copy_len) = -1; // 標記結尾
        }
    }

    if found {
        path.len() as i32
    } else {
        0
    }
}

#[no_mangle]
pub extern "C" fn titan_calculate_shannon_entropy(
    returns_ptr: *const f64,
    len: usize,
    bins: usize,
) -> f64 {
    if returns_ptr.is_null() || len == 0 {
        return 1.0;
    }
    let slice = unsafe { std::slice::from_raw_parts(returns_ptr, len) };
    compute_shannon_entropy(slice, bins)
}

#[no_mangle]
pub extern "C" fn titan_calculate_slope_regression(
    x_ptr: *const f64,
    y_ptr: *const f64,
    len: usize,
    out_slope: *mut f64,
    out_intercept: *mut f64,
    out_r2: *mut f64,
) -> i32 {
    if x_ptr.is_null() || y_ptr.is_null() || out_slope.is_null() || out_intercept.is_null() || out_r2.is_null() || len < 2 {
        return -1;
    }
    let x_slice = unsafe { std::slice::from_raw_parts(x_ptr, len) };
    let y_slice = unsafe { std::slice::from_raw_parts(y_ptr, len) };
    let (slope, intercept, r2) = compute_linear_regression(x_slice, y_slice);

    unsafe {
        *out_slope = slope;
        *out_intercept = intercept;
        *out_r2 = r2;
    }
    0
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_bellman_ford_arbitrage_profitable() {
        // 3 貨幣: 0:USD, 1:EUR, 2:JPY
        // 刻意製造套利環: USD -> EUR (0.9), EUR -> JPY (160), JPY -> USD (0.0075)
        // 乘積: 0.9 * 160 * 0.0075 = 1.08 (+8.0% 利潤)
        let n = 3;
        let mut rates = vec![1.0; n * n];
        rates[0 * n + 1] = 0.9;
        rates[1 * n + 2] = 160.0;
        rates[2 * n + 0] = 0.0075;

        let (found, profit, path) = detect_negative_cycle(&rates, n, 0.0005);
        assert!(found);
        assert!(profit > 7.0);
        assert!(!path.is_empty());
    }

    #[test]
    fn test_shannon_entropy_order_vs_chaos() {
        let orderly_returns = vec![0.01; 100];
        let ent_order = compute_shannon_entropy(&orderly_returns, 10);
        assert_eq!(ent_order, 0.0); // 純秩序，熵為 0

        let mut noisy_returns = Vec::new();
        for i in 0..100 {
            noisy_returns.push((i as f64) * 0.01);
        }
        let ent_noisy = compute_shannon_entropy(&noisy_returns, 10);
        assert!(ent_noisy > 0.8); // 混亂分佈，熵接近 1.0
    }

    #[test]
    fn test_calculus_linear_regression() {
        let x = vec![0.0, 1.0, 2.0, 3.0, 4.0];
        let y = vec![30.0, 30.5, 31.0, 31.5, 32.0];
        let (slope, intercept, r2) = compute_linear_regression(&x, &y);
        assert!((slope - 0.5).abs() < 1e-9);
        assert!((intercept - 30.0).abs() < 1e-9);
        assert!((r2 - 1.0).abs() < 1e-9);
    }
}

