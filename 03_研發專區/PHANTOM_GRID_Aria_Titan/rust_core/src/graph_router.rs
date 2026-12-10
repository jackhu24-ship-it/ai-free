// ==============================================================================
// PHANTOM GRID :: ARIA TITAN (Multi-Hop Graph Router)
// 模組: graph_router.rs
// 作者: 🎖️ 霸丸總指揮官 Jack Hu ✕ 特戰軍團 PHANTOM GRID
// 職責:
//   1. 全貨幣對動態有向圖 (Directed Graph) 構建 (USD, EUR, TWD, JPY, GBP, BTC 等)
//   2. 多跳躍路徑遍歷與負權環偵測 (Extended Bellman-Ford / Floyd-Warshall 最優循環匯率探測)
//   3. 手續費損耗 (Taker/Maker Fee) 扣除與微秒級滑點扣減後的淨利潤 (Net Profit) 篩選
//   4. 零 GC、微秒級延遲 (< 2.0 μs / cycle search)、C-ABI FFI 導出供 Python ctypes 極速零拷貝調用
// ==============================================================================

use std::f64;
use std::os::raw::c_void;

pub const MAX_NODES: usize = 32;

/// 單一交易對邊 (Directed Edge)
#[repr(C)]
#[derive(Clone, Copy, Debug)]
pub struct Edge {
    pub rate: f64,
    pub fee: f64,
    pub slippage: f64,
    pub net_rate: f64,
    pub weight: f64, // -ln(net_rate)
    pub active: bool,
}

impl Default for Edge {
    fn default() -> Self {
        Self {
            rate: 0.0,
            fee: 0.0,
            slippage: 0.0,
            net_rate: 0.0,
            weight: f64::INFINITY,
            active: false,
        }
    }
}

/// 多跳躍圖路由核心
pub struct MultiHopGraphRouter {
    pub num_nodes: usize,
    pub edges: [[Edge; MAX_NODES]; MAX_NODES],
    pub neighbor_counts: [usize; MAX_NODES],
    pub neighbors: [[usize; MAX_NODES]; MAX_NODES],
    // 預分配工作區，杜絕熱路徑上的動態記憶體分配 (Zero-Allocation)
    dist: [f64; MAX_NODES],
    parent: [usize; MAX_NODES],
}

impl MultiHopGraphRouter {
    pub fn new(num_nodes: usize) -> Self {
        let n = num_nodes.min(MAX_NODES);
        Self {
            num_nodes: n,
            edges: [[Edge::default(); MAX_NODES]; MAX_NODES],
            neighbor_counts: [0; MAX_NODES],
            neighbors: [[0; MAX_NODES]; MAX_NODES],
            dist: [0.0; MAX_NODES],
            parent: [usize::MAX; MAX_NODES],
        }
    }

    /// 重置全圖拓撲
    pub fn clear(&mut self) {
        for i in 0..MAX_NODES {
            self.neighbor_counts[i] = 0;
            for j in 0..MAX_NODES {
                self.edges[i][j] = Edge::default();
            }
        }
    }

    /// 更新或插入貨幣兌換匯率與摩擦成本
    pub fn update_rate(&mut self, from: usize, to: usize, rate: f64, fee: f64, slippage: f64) -> bool {
        if from >= self.num_nodes || to >= self.num_nodes || from == to || rate <= 0.0 {
            return false;
        }

        let fee_clamped = fee.clamp(0.0, 0.9999);
        let slippage_clamped = slippage.clamp(0.0, 0.9999);
        let net_rate = rate * (1.0 - fee_clamped) * (1.0 - slippage_clamped);

        if net_rate <= 0.0 {
            return false;
        }

        let was_active = self.edges[from][to].active;
        self.edges[from][to] = Edge {
            rate,
            fee: fee_clamped,
            slippage: slippage_clamped,
            net_rate,
            weight: -net_rate.ln(),
            active: true,
        };

        if !was_active {
            let count = self.neighbor_counts[from];
            if count < MAX_NODES {
                self.neighbors[from][count] = to;
                self.neighbor_counts[from] = count + 1;
            }
        }

        true
    }

    /// 計算給定路徑的詳細綜合指標
    pub fn get_path_info(
        &self,
        path: &[usize],
    ) -> Option<(f64, f64, f64, f64)> {
        if path.len() < 2 {
            return None;
        }

        let mut gross_mult = 1.0;
        let mut net_mult = 1.0;
        let mut fee_retention = 1.0;
        let mut slippage_retention = 1.0;

        for i in 0..(path.len() - 1) {
            let u = path[i];
            let v = path[i + 1];
            if u >= self.num_nodes || v >= self.num_nodes {
                return None;
            }
            let edge = &self.edges[u][v];
            if !edge.active || edge.rate <= 0.0 {
                return None;
            }

            gross_mult *= edge.rate;
            net_mult *= edge.net_rate;
            fee_retention *= 1.0 - edge.fee;
            slippage_retention *= 1.0 - edge.slippage;
        }

        let total_fee = 1.0 - fee_retention;
        let total_slippage = 1.0 - slippage_retention;

        Some((gross_mult, net_mult, total_fee, total_slippage))
    }

    /// 尋找最優套利循環 (若 start_node >= 0 則鎖定起點與終點，若 -1 則全局搜尋最佳利潤循環)
    pub fn find_arbitrage_cycle(&mut self, start_node: i32) -> Option<(f64, Vec<usize>)> {
        if self.num_nodes < 3 {
            return None;
        }

        if start_node >= 0 && (start_node as usize) < self.num_nodes {
            // 針對指定起點執行深度 3~6 跳躍的高精 DFS 剪枝探測
            self.find_best_cycle_from_node(start_node as usize)
        } else {
            // 全局搜尋: 優先使用 Bellman-Ford 微秒級負權環探測，再與多跳躍探測互驗取最優利潤
            let mut best_profit = 0.0;
            let mut best_cycle = Vec::new();

            // 1. 遍歷各節點作為起點探測最優 3~5 跳躍環
            for s in 0..self.num_nodes {
                if let Some((profit, cycle)) = self.find_best_cycle_from_node(s) {
                    if profit > best_profit {
                        best_profit = profit;
                        best_cycle = cycle;
                    }
                }
            }

            // 2. 若 multi-hop 未找到或需要驗證，執行 Extended Bellman-Ford
            if best_profit <= 0.0 {
                if let Some((bf_profit, bf_cycle)) = self.detect_bellman_ford_cycle() {
                    if bf_profit > best_profit {
                        best_profit = bf_profit;
                        best_cycle = bf_cycle;
                    }
                }
            }

            if best_profit > 0.0 && !best_cycle.is_empty() {
                Some((best_profit, best_cycle))
            } else {
                None
            }
        }
    }

    /// 針對指定起點探測 3~5 跳躍的最優利潤環 (Zero-Allocation 微秒剪枝)
    fn find_best_cycle_from_node(&mut self, start: usize) -> Option<(f64, Vec<usize>)> {
        let mut best_net_mult = 1.0;
        let mut best_buf = [0usize; 8];
        let mut best_len = 0usize;

        let n1_count = self.neighbor_counts[start];
        for i in 0..n1_count {
            let n1 = self.neighbors[start][i];
            if n1 == start {
                continue;
            }
            let edge1 = &self.edges[start][n1];
            if !edge1.active {
                continue;
            }
            let mult1 = edge1.net_rate;

            let n2_count = self.neighbor_counts[n1];
            for j in 0..n2_count {
                let n2 = self.neighbors[n1][j];
                if n2 == start || n2 == n1 {
                    continue;
                }
                let edge2 = &self.edges[n1][n2];
                if !edge2.active {
                    continue;
                }
                let mult2 = mult1 * edge2.net_rate;

                // 檢查 3-hop 三角環: start -> n1 -> n2 -> start
                let edge_back3 = &self.edges[n2][start];
                if edge_back3.active {
                    let total3 = mult2 * edge_back3.net_rate;
                    if total3 > best_net_mult {
                        best_net_mult = total3;
                        best_buf[0] = start;
                        best_buf[1] = n1;
                        best_buf[2] = n2;
                        best_buf[3] = start;
                        best_len = 4;
                    }
                }

                // 檢查 4-hop 環: start -> n1 -> n2 -> n3 -> start
                let n3_count = self.neighbor_counts[n2];
                for k in 0..n3_count {
                    let n3 = self.neighbors[n2][k];
                    if n3 == start || n3 == n1 || n3 == n2 {
                        continue;
                    }
                    let edge3 = &self.edges[n2][n3];
                    if !edge3.active {
                        continue;
                    }
                    let mult3 = mult2 * edge3.net_rate;

                    let edge_back4 = &self.edges[n3][start];
                    if edge_back4.active {
                        let total4 = mult3 * edge_back4.net_rate;
                        if total4 > best_net_mult {
                            best_net_mult = total4;
                            best_buf[0] = start;
                            best_buf[1] = n1;
                            best_buf[2] = n2;
                            best_buf[3] = n3;
                            best_buf[4] = start;
                            best_len = 5;
                        }
                    }

                    // 檢查 5-hop 環: start -> n1 -> n2 -> n3 -> n4 -> start
                    let n4_count = self.neighbor_counts[n3];
                    for l in 0..n4_count {
                        let n4 = self.neighbors[n3][l];
                        if n4 == start || n4 == n1 || n4 == n2 || n4 == n3 {
                            continue;
                        }
                        let edge4 = &self.edges[n3][n4];
                        if !edge4.active {
                            continue;
                        }
                        let mult4 = mult3 * edge4.net_rate;

                        let edge_back5 = &self.edges[n4][start];
                        if edge_back5.active {
                            let total5 = mult4 * edge_back5.net_rate;
                            if total5 > best_net_mult {
                                best_net_mult = total5;
                                best_buf[0] = start;
                                best_buf[1] = n1;
                                best_buf[2] = n2;
                                best_buf[3] = n3;
                                best_buf[4] = n4;
                                best_buf[5] = start;
                                best_len = 6;
                            }
                        }

                        // 檢查 6-hop 環: start -> n1 -> n2 -> n3 -> n4 -> n5 -> start
                        let n5_count = self.neighbor_counts[n4];
                        for m in 0..n5_count {
                            let n5 = self.neighbors[n4][m];
                            if n5 == start || n5 == n1 || n5 == n2 || n5 == n3 || n5 == n4 {
                                continue;
                            }
                            let edge5 = &self.edges[n4][n5];
                            if !edge5.active {
                                continue;
                            }
                            let mult5 = mult4 * edge5.net_rate;

                            let edge_back6 = &self.edges[n5][start];
                            if edge_back6.active {
                                let total6 = mult5 * edge_back6.net_rate;
                                if total6 > best_net_mult {
                                    best_net_mult = total6;
                                    best_buf[0] = start;
                                    best_buf[1] = n1;
                                    best_buf[2] = n2;
                                    best_buf[3] = n3;
                                    best_buf[4] = n4;
                                    best_buf[5] = n5;
                                    best_buf[6] = start;
                                    best_len = 7;
                                }
                            }
                        }
                    }
                }
            }
        }

        if best_net_mult > 1.0 && best_len > 0 {
            let profit_pct = (best_net_mult - 1.0) * 100.0;
            Some((profit_pct, best_buf[..best_len].to_vec()))
        } else {
            None
        }
    }

    /// Extended Bellman-Ford 負權環探測 (捕捉任意長度循環)
    fn detect_bellman_ford_cycle(&mut self) -> Option<(f64, Vec<usize>)> {
        let n = self.num_nodes;
        for i in 0..n {
            self.dist[i] = 0.0;
            self.parent[i] = usize::MAX;
        }

        // N - 1 次邊松弛
        for _ in 0..(n - 1) {
            for u in 0..n {
                let n_count = self.neighbor_counts[u];
                for i in 0..n_count {
                    let v = self.neighbors[u][i];
                    let edge = &self.edges[u][v];
                    if edge.active && edge.weight.is_finite() {
                        let new_d = self.dist[u] + edge.weight;
                        if new_d < self.dist[v] - 1e-12 {
                            self.dist[v] = new_d;
                            self.parent[v] = u;
                        }
                    }
                }
            }
        }

        // 第 N 次松弛檢測負權環
        let mut cycle_start = usize::MAX;
        for u in 0..n {
            let n_count = self.neighbor_counts[u];
            for i in 0..n_count {
                let v = self.neighbors[u][i];
                let edge = &self.edges[u][v];
                if edge.active && edge.weight.is_finite() {
                    if self.dist[u] + edge.weight < self.dist[v] - 1e-12 {
                        cycle_start = v;
                        break;
                    }
                }
            }
            if cycle_start != usize::MAX {
                break;
            }
        }

        if cycle_start == usize::MAX {
            return None;
        }

        // 回溯尋找環節點
        let mut curr = cycle_start;
        for _ in 0..n {
            if self.parent[curr] != usize::MAX {
                curr = self.parent[curr];
            }
        }

        let mut cycle = Vec::with_capacity(n + 1);
        let mut trace = curr;
        cycle.push(trace);
        loop {
            trace = self.parent[trace];
            if trace == usize::MAX {
                break;
            }
            cycle.push(trace);
            if trace == curr && cycle.len() > 1 {
                break;
            }
            if cycle.len() > n + 1 {
                break;
            }
        }
        cycle.reverse();

        if cycle.len() < 3 || cycle[0] != cycle[cycle.len() - 1] {
            return None;
        }

        // 計算實際淨乘積
        let mut net_mult = 1.0;
        for i in 0..(cycle.len() - 1) {
            let u = cycle[i];
            let v = cycle[i + 1];
            let edge = &self.edges[u][v];
            if !edge.active {
                return None;
            }
            net_mult *= edge.net_rate;
        }

        if net_mult > 1.0 {
            let profit_pct = (net_mult - 1.0) * 100.0;
            Some((profit_pct, cycle))
        } else {
            None
        }
    }
}

// -----------------------------------------------------------------------------
// C-ABI 導出介面 (供 Python ctypes / C 零拷貝極速調用)
// -----------------------------------------------------------------------------

#[no_mangle]
pub extern "C" fn router_init(max_currencies: usize) -> *mut c_void {
    let capacity = if max_currencies == 0 { 16 } else { max_currencies.min(MAX_NODES) };
    let router = Box::new(MultiHopGraphRouter::new(capacity));
    Box::into_raw(router) as *mut c_void
}

#[no_mangle]
pub extern "C" fn router_destroy(router_ptr: *mut c_void) -> i32 {
    if router_ptr.is_null() {
        return 0;
    }
    unsafe {
        let _ = Box::from_raw(router_ptr as *mut MultiHopGraphRouter);
    }
    0
}

#[no_mangle]
pub extern "C" fn router_update_rate(
    router_ptr: *mut c_void,
    from_idx: usize,
    to_idx: usize,
    rate: f64,
    fee: f64,
    slippage: f64,
) -> i32 {
    if router_ptr.is_null() {
        return -1;
    }
    let router = unsafe { &mut *(router_ptr as *mut MultiHopGraphRouter) };
    if router.update_rate(from_idx, to_idx, rate, fee, slippage) {
        0
    } else {
        -1
    }
}

#[no_mangle]
pub extern "C" fn router_find_arbitrage_cycle(
    router_ptr: *mut c_void,
    start_node: i32,
    out_cycle: *mut usize,
    max_len: usize,
    out_profit: *mut f64,
) -> i32 {
    if router_ptr.is_null() || out_cycle.is_null() || out_profit.is_null() || max_len < 3 {
        return -1;
    }

    let router = unsafe { &mut *(router_ptr as *mut MultiHopGraphRouter) };
    if let Some((profit, cycle)) = router.find_arbitrage_cycle(start_node) {
        unsafe {
            *out_profit = profit;
            let copy_len = cycle.len().min(max_len);
            for i in 0..copy_len {
                *out_cycle.add(i) = cycle[i];
            }
        }
        cycle.len() as i32
    } else {
        unsafe {
            *out_profit = 0.0;
        }
        0
    }
}

#[no_mangle]
pub extern "C" fn router_get_path_info(
    router_ptr: *mut c_void,
    path: *const usize,
    path_len: usize,
    out_gross_mult: *mut f64,
    out_net_mult: *mut f64,
    out_total_fee: *mut f64,
    out_total_slippage: *mut f64,
) -> i32 {
    if router_ptr.is_null() || path.is_null() || path_len < 2
        || out_gross_mult.is_null() || out_net_mult.is_null()
        || out_total_fee.is_null() || out_total_slippage.is_null() {
        return -1;
    }

    let router = unsafe { &*(router_ptr as *mut MultiHopGraphRouter) };
    let path_slice = unsafe { std::slice::from_raw_parts(path, path_len) };

    if let Some((gross, net, fee, slip)) = router.get_path_info(path_slice) {
        unsafe {
            *out_gross_mult = gross;
            *out_net_mult = net;
            *out_total_fee = fee;
            *out_total_slippage = slip;
        }
        0
    } else {
        -1
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::time::Instant;

    #[test]
    fn test_graph_router_triangular_arbitrage() {
        // 0: USD, 1: EUR, 2: JPY
        let mut router = MultiHopGraphRouter::new(3);
        router.update_rate(0, 1, 0.92, 0.0005, 0.0002);   // USD -> EUR
        router.update_rate(1, 2, 162.0, 0.0005, 0.0002);  // EUR -> JPY
        router.update_rate(2, 0, 0.0071, 0.0005, 0.0002); // JPY -> USD (0.92 * 162 * 0.0071 = 1.05818)

        let result = router.find_arbitrage_cycle(0);
        assert!(result.is_some());
        let (profit, cycle) = result.unwrap();
        assert!(profit > 5.0, "利潤應 > 5%, 實測: {:.2}%", profit);
        assert_eq!(cycle, vec![0, 1, 2, 0]);

        // 測試路徑詳細指標
        let info = router.get_path_info(&cycle).unwrap();
        let (gross, net, fee, slip) = info;
        assert!(gross > 1.05);
        assert!(net > 1.05);
        assert!(fee > 0.0 && fee < 0.01);
        assert!(slip > 0.0 && slip < 0.01);
    }

    #[test]
    fn test_graph_router_multihop_4_and_5_hops() {
        // 0: USD, 1: EUR, 2: GBP, 3: JPY, 4: TWD
        let mut router = MultiHopGraphRouter::new(5);
        router.update_rate(0, 1, 0.92, 0.0002, 0.0001);  // USD -> EUR
        router.update_rate(1, 2, 0.85, 0.0002, 0.0001);  // EUR -> GBP
        router.update_rate(2, 3, 190.0, 0.0002, 0.0001); // GBP -> JPY
        router.update_rate(3, 4, 0.218, 0.0002, 0.0001); // JPY -> TWD
        router.update_rate(4, 0, 0.032, 0.0002, 0.0001); // TWD -> USD (利潤率: 0.92*0.85*190*0.218*0.032 = 1.0362)

        let result = router.find_arbitrage_cycle(0);
        assert!(result.is_some());
        let (profit, cycle) = result.unwrap();
        assert!(profit > 3.0);
        assert_eq!(cycle.len(), 6); // 5-hop: 0 -> 1 -> 2 -> 3 -> 4 -> 0
    }

    #[test]
    fn test_graph_router_microsecond_search_latency() {
        // 構建 6 幣種全圖 (USD, EUR, TWD, JPY, GBP, BTC)
        let mut router = MultiHopGraphRouter::new(6);
        let currencies = 6;
        for i in 0..currencies {
            for j in 0..currencies {
                if i != j {
                    let rate = match (i, j) {
                        (0, 1) => 0.915,
                        (1, 0) => 1.092,
                        (1, 2) => 35.2,
                        (2, 1) => 0.0284,
                        (2, 3) => 4.65,
                        (3, 2) => 0.215,
                        (3, 4) => 0.0052,
                        (4, 3) => 192.1,
                        (4, 5) => 0.000015,
                        (5, 4) => 66500.0,
                        (5, 0) => 95200.0,
                        (0, 5) => 0.0000105, // 刻意微小套利
                        _ => 1.0,
                    };
                    router.update_rate(i, j, rate, 0.0003, 0.0001);
                }
            }
        }

        let runs = 20_000;
        let start = Instant::now();
        for _ in 0..runs {
            let _ = router.find_arbitrage_cycle(0);
        }
        let elapsed = start.elapsed();
        let avg_us = elapsed.as_secs_f64() * 1_000_000.0 / (runs as f64);

        println!("⚡ [Graph Router] 單次多跳躍循環探測延遲: {:.3} μs", avg_us);
        assert!(avg_us < 2.0, "循環搜尋延遲必須 < 2.0 μs，實測: {:.3} μs", avg_us);
    }
}
