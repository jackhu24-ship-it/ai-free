// ==============================================================================
// PHANTOM GRID :: ARIA TITAN (Microsecond OrderBook L2/L3 Matcher)
// 模組: orderbook.rs
// 作者: 🎖️ 霸丸總指揮官 Jack Hu ✕ 特戰軍團 PHANTOM GRID
// 職責:
//   1. 雙向價格檔位 BTreeMap (Bids 降序 / Asks 升序) 毫秒/微秒級掛單簿
//   2. 限價單 (Limit Order)、市價單 (Market Order)、撤單 (Cancel)
//   3. 冰山訂單 (Iceberg Orders) 峰值暴露與自動隊列輪轉補齊
//   4. 實時成交均價 (VWAP) 與執行滑點 (Slippage) 微秒級度量
//   5. C-ABI FFI 導出，提供 Python ctypes 零拷貝微秒級調用
// ==============================================================================

use std::collections::{BTreeMap, HashMap, VecDeque};

pub const PRICE_SCALE: f64 = 100_000.0;

#[inline(always)]
pub fn to_price_key(price: f64) -> i64 {
    (price * PRICE_SCALE).round() as i64
}

#[inline(always)]
pub fn from_price_key(key: i64) -> f64 {
    key as f64 / PRICE_SCALE
}

/// 訂單方向
pub const SIDE_BID: u8 = 0; // 買單 (Bid)
pub const SIDE_ASK: u8 = 1; // 賣單 (Ask)

/// 訂單類型
pub const ORDER_LIMIT: u8 = 0;   // 限價單
pub const ORDER_MARKET: u8 = 1;  // 市價單
pub const ORDER_ICEBERG: u8 = 2; // 冰山訂單

/// 單一訂單結構體 (L3 顆粒度)
#[derive(Debug, Clone)]
pub struct Order {
    pub order_id: u64,
    pub side: u8,
    pub order_type: u8,
    pub price: f64,
    pub total_qty: f64,    // 總未成交量 (包含可見與隱藏)
    pub visible_qty: f64,  // 當前掛在簿記上的可見量
    pub hidden_qty: f64,   // 尚未暴露的隱藏量 (冰山專屬)
    pub peak_size: f64,    // 冰山每批次暴露上限
    pub timestamp_ns: u64,
}

/// 撮合成交紀錄
#[derive(Debug, Clone)]
pub struct Trade {
    pub maker_order_id: u64,
    pub taker_side: u8,
    pub price: f64,
    pub qty: f64,
}

/// 撮合結果
#[derive(Debug, Clone, Default)]
pub struct MatchResult {
    pub matched_qty: f64,
    pub avg_price: f64,
    pub slippage: f64,     // 相對最佳初始報價之滑點比率
    pub slippage_abs: f64, // 絕對價差滑點 |avg_price - best_price|
    pub trades: Vec<Trade>,
}

/// L2/L3 撮合引擎主結構體
pub struct OrderBook {
    pub bids: BTreeMap<i64, VecDeque<Order>>, // 買盤: 鍵為價格 (BTreeMap 升序排列，查詢時用 rev())
    pub asks: BTreeMap<i64, VecDeque<Order>>, // 賣盤: 鍵為價格 (BTreeMap 升序排列，查詢時用 iter())
    pub order_map: HashMap<u64, (u8, i64)>,   // order_id -> (side, price_key)
    pub sequence_id: u64,
}

impl OrderBook {
    pub fn new() -> Self {
        OrderBook {
            bids: BTreeMap::new(),
            asks: BTreeMap::new(),
            order_map: HashMap::with_capacity(16384),
            sequence_id: 0,
        }
    }

    /// 最佳買價 (Best Bid)
    #[inline]
    pub fn best_bid(&self) -> Option<f64> {
        self.bids.keys().next_back().map(|&k| from_price_key(k))
    }

    /// 最佳賣價 (Best Ask)
    #[inline]
    pub fn best_ask(&self) -> Option<f64> {
        self.asks.keys().next().map(|&k| from_price_key(k))
    }

    /// 中間價 (Mid Price)
    #[inline]
    pub fn mid_price(&self) -> Option<f64> {
        match (self.best_bid(), self.best_ask()) {
            (Some(b), Some(a)) => Some((b + a) * 0.5),
            (Some(b), None) => Some(b),
            (None, Some(a)) => Some(a),
            (None, None) => None,
        }
    }

    /// 點差 (Spread)
    #[inline]
    pub fn spread(&self) -> Option<f64> {
        match (self.best_bid(), self.best_ask()) {
            (Some(b), Some(a)) => Some(a - b),
            _ => None,
        }
    }

    /// 總掛單數
    #[inline]
    pub fn total_orders(&self) -> usize {
        self.order_map.len()
    }

    /// 插入掛單 (Limit Order / Iceberg Order)
    pub fn insert_order(
        &mut self,
        order_id: u64,
        side: u8,
        order_type: u8,
        price: f64,
        qty: f64,
        peak_size: f64,
    ) -> bool {
        if qty <= 1e-9 || price <= 0.0 {
            return false;
        }

        // 避免重複 order_id
        if self.order_map.contains_key(&order_id) {
            return false;
        }

        self.sequence_id += 1;
        let p_key = to_price_key(price);

        let (visible_qty, hidden_qty, effective_peak) = if order_type == ORDER_ICEBERG && peak_size > 0.0 && peak_size < qty {
            (peak_size, qty - peak_size, peak_size)
        } else {
            (qty, 0.0, qty)
        };

        let order = Order {
            order_id,
            side,
            order_type,
            price,
            total_qty: qty,
            visible_qty,
            hidden_qty,
            peak_size: effective_peak,
            timestamp_ns: self.sequence_id,
        };

        self.order_map.insert(order_id, (side, p_key));

        if side == SIDE_BID {
            self.bids.entry(p_key).or_default().push_back(order);
        } else {
            self.asks.entry(p_key).or_default().push_back(order);
        }

        true
    }

    /// 撤單 (Cancel Order)
    pub fn cancel_order(&mut self, order_id: u64) -> bool {
        if let Some((side, p_key)) = self.order_map.remove(&order_id) {
            let tree = if side == SIDE_BID {
                &mut self.bids
            } else {
                &mut self.asks
            };

            let mut remove_price = false;
            if let Some(queue) = tree.get_mut(&p_key) {
                if let Some(pos) = queue.iter().position(|o| o.order_id == order_id) {
                    queue.remove(pos);
                }
                if queue.is_empty() {
                    remove_price = true;
                }
            }

            if remove_price {
                tree.remove(&p_key);
            }
            true
        } else {
            false
        }
    }

    /// 微秒級吃單撮合 (Match Order: Limit or Market)
    pub fn match_order(
        &mut self,
        side: u8,
        order_type: u8,
        price: f64,
        mut taker_qty: f64,
    ) -> MatchResult {
        let mut result = MatchResult::default();
        if taker_qty <= 1e-9 {
            return result;
        }

        let initial_best_price = if side == SIDE_BID {
            self.best_ask()
        } else {
            self.best_bid()
        };

        let best_ref_price = match initial_best_price {
            Some(p) => p,
            None => return result, // 無對手盤流動性
        };

        let mut total_cost = 0.0;
        let mut filled_qty = 0.0;

        if side == SIDE_BID {
            // 買方吃單 -> 撮合 Asks (由低到高)
            let mut empty_price_keys = Vec::new();

            for (&ask_key, queue) in self.asks.iter_mut() {
                let ask_price = from_price_key(ask_key);

                // 若為限價買單，價格高於對手賣價則停止撮合
                if order_type == ORDER_LIMIT && ask_price > price + 1e-9 {
                    break;
                }

                while taker_qty > 1e-9 && !queue.is_empty() {
                    let front = queue.front_mut().unwrap();
                    let match_amount = taker_qty.min(front.visible_qty);
                    if match_amount > 1e-9 {
                        taker_qty -= match_amount;
                        front.visible_qty -= match_amount;
                        front.total_qty -= match_amount;
                        filled_qty += match_amount;
                        total_cost += match_amount * ask_price;

                        result.trades.push(Trade {
                            maker_order_id: front.order_id,
                            taker_side: side,
                            price: ask_price,
                            qty: match_amount,
                        });
                    }

                    if front.total_qty <= 1e-9 {
                        let finished = queue.pop_front().unwrap();
                        self.order_map.remove(&finished.order_id);
                    } else if front.visible_qty <= 1e-9 && front.hidden_qty > 1e-9 {
                        // 冰山訂單補齊可見量並輪轉至隊列末尾 (FIFO 優先級)
                        let replenish = front.hidden_qty.min(front.peak_size);
                        front.visible_qty = replenish;
                        front.hidden_qty -= replenish;
                        let rotated = queue.pop_front().unwrap();
                        queue.push_back(rotated);
                    } else if front.visible_qty <= 1e-9 {
                        let finished = queue.pop_front().unwrap();
                        self.order_map.remove(&finished.order_id);
                    }
                }

                if queue.is_empty() {
                    empty_price_keys.push(ask_key);
                }

                if taker_qty <= 1e-9 {
                    break;
                }
            }

            for k in empty_price_keys {
                self.asks.remove(&k);
            }
        } else {
            // 賣方吃單 -> 撮合 Bids (由高到低)
            let mut empty_price_keys = Vec::new();

            for (&bid_key, queue) in self.bids.iter_mut().rev() {
                let bid_price = from_price_key(bid_key);

                // 若為限價賣單，價格低於對手買價則停止撮合
                if order_type == ORDER_LIMIT && bid_price < price - 1e-9 {
                    break;
                }

                while taker_qty > 1e-9 && !queue.is_empty() {
                    let front = queue.front_mut().unwrap();
                    let match_amount = taker_qty.min(front.visible_qty);
                    if match_amount > 1e-9 {
                        taker_qty -= match_amount;
                        front.visible_qty -= match_amount;
                        front.total_qty -= match_amount;
                        filled_qty += match_amount;
                        total_cost += match_amount * bid_price;

                        result.trades.push(Trade {
                            maker_order_id: front.order_id,
                            taker_side: side,
                            price: bid_price,
                            qty: match_amount,
                        });
                    }

                    if front.total_qty <= 1e-9 {
                        let finished = queue.pop_front().unwrap();
                        self.order_map.remove(&finished.order_id);
                    } else if front.visible_qty <= 1e-9 && front.hidden_qty > 1e-9 {
                        let replenish = front.hidden_qty.min(front.peak_size);
                        front.visible_qty = replenish;
                        front.hidden_qty -= replenish;
                        let rotated = queue.pop_front().unwrap();
                        queue.push_back(rotated);
                    } else if front.visible_qty <= 1e-9 {
                        let finished = queue.pop_front().unwrap();
                        self.order_map.remove(&finished.order_id);
                    }
                }

                if queue.is_empty() {
                    empty_price_keys.push(bid_key);
                }

                if taker_qty <= 1e-9 {
                    break;
                }
            }

            for k in empty_price_keys {
                self.bids.remove(&k);
            }
        }

        result.matched_qty = filled_qty;
        if filled_qty > 1e-9 {
            result.avg_price = total_cost / filled_qty;
            result.slippage_abs = (result.avg_price - best_ref_price).abs();
            if best_ref_price > 1e-9 {
                result.slippage = result.slippage_abs / best_ref_price;
            }
        }

        result
    }

    /// 提取 L2 市場深度 (Top N 檔可見量)
    pub fn get_depth(&self, max_levels: usize) -> (Vec<(f64, f64)>, Vec<(f64, f64)>) {
        let mut bid_depth = Vec::with_capacity(max_levels);
        for (&p_key, queue) in self.bids.iter().rev().take(max_levels) {
            let price = from_price_key(p_key);
            let total_vis: f64 = queue.iter().map(|o| o.visible_qty).sum();
            if total_vis > 1e-9 {
                bid_depth.push((price, total_vis));
            }
        }

        let mut ask_depth = Vec::with_capacity(max_levels);
        for (&p_key, queue) in self.asks.iter().take(max_levels) {
            let price = from_price_key(p_key);
            let total_vis: f64 = queue.iter().map(|o| o.visible_qty).sum();
            if total_vis > 1e-9 {
                ask_depth.push((price, total_vis));
            }
        }

        (bid_depth, ask_depth)
    }
}

// -----------------------------------------------------------------------------
// C-ABI FFI 介面導出
// -----------------------------------------------------------------------------

#[no_mangle]
pub extern "C" fn orderbook_init() -> *mut OrderBook {
    let book = Box::new(OrderBook::new());
    Box::into_raw(book)
}

#[no_mangle]
pub extern "C" fn orderbook_destroy(book_ptr: *mut OrderBook) -> i32 {
    if book_ptr.is_null() {
        return 0;
    }
    unsafe {
        drop(Box::from_raw(book_ptr));
    }
    0
}

#[no_mangle]
pub extern "C" fn orderbook_insert_order(
    book_ptr: *mut OrderBook,
    order_id: u64,
    side: u8,
    order_type: u8,
    price: f64,
    qty: f64,
    peak_size: f64,
) -> i32 {
    if book_ptr.is_null() {
        return -1;
    }
    let book = unsafe { &mut *book_ptr };
    if book.insert_order(order_id, side, order_type, price, qty, peak_size) {
        0
    } else {
        -2
    }
}

#[no_mangle]
pub extern "C" fn orderbook_cancel_order(
    book_ptr: *mut OrderBook,
    order_id: u64,
) -> i32 {
    if book_ptr.is_null() {
        return -1;
    }
    let book = unsafe { &mut *book_ptr };
    if book.cancel_order(order_id) {
        0
    } else {
        -2
    }
}

#[no_mangle]
pub extern "C" fn orderbook_match(
    book_ptr: *mut OrderBook,
    side: u8,
    order_type: u8,
    price: f64,
    qty: f64,
    out_matched_qty: *mut f64,
    out_avg_price: *mut f64,
    out_slippage: *mut f64,
) -> i32 {
    if book_ptr.is_null() || out_matched_qty.is_null() || out_avg_price.is_null() || out_slippage.is_null() {
        return -1;
    }
    let book = unsafe { &mut *book_ptr };
    let res = book.match_order(side, order_type, price, qty);

    unsafe {
        *out_matched_qty = res.matched_qty;
        *out_avg_price = res.avg_price;
        *out_slippage = res.slippage;
    }

    if res.matched_qty > 1e-9 {
        res.trades.len() as i32
    } else {
        0
    }
}

#[no_mangle]
pub extern "C" fn orderbook_get_depth(
    book_ptr: *mut OrderBook,
    max_levels: usize,
    out_bid_prices: *mut f64,
    out_bid_qtys: *mut f64,
    out_bid_count: *mut usize,
    out_ask_prices: *mut f64,
    out_ask_qtys: *mut f64,
    out_ask_count: *mut usize,
) -> i32 {
    if book_ptr.is_null()
        || out_bid_prices.is_null()
        || out_bid_qtys.is_null()
        || out_bid_count.is_null()
        || out_ask_prices.is_null()
        || out_ask_qtys.is_null()
        || out_ask_count.is_null()
    {
        return -1;
    }

    let book = unsafe { &*book_ptr };
    let (bids, asks) = book.get_depth(max_levels);

    let b_count = bids.len().min(max_levels);
    let a_count = asks.len().min(max_levels);

    unsafe {
        *out_bid_count = b_count;
        for i in 0..b_count {
            *out_bid_prices.add(i) = bids[i].0;
            *out_bid_qtys.add(i) = bids[i].1;
        }

        *out_ask_count = a_count;
        for i in 0..a_count {
            *out_ask_prices.add(i) = asks[i].0;
            *out_ask_qtys.add(i) = asks[i].1;
        }
    }

    0
}

#[no_mangle]
pub extern "C" fn orderbook_get_spread(
    book_ptr: *mut OrderBook,
    out_best_bid: *mut f64,
    out_best_ask: *mut f64,
    out_spread: *mut f64,
) -> i32 {
    if book_ptr.is_null() || out_best_bid.is_null() || out_best_ask.is_null() || out_spread.is_null() {
        return -1;
    }
    let book = unsafe { &*book_ptr };
    let bb = book.best_bid().unwrap_or(0.0);
    let ba = book.best_ask().unwrap_or(0.0);
    let sp = book.spread().unwrap_or(0.0);

    unsafe {
        *out_best_bid = bb;
        *out_best_ask = ba;
        *out_spread = sp;
    }
    0
}

// -----------------------------------------------------------------------------
// 單元測試與微秒基準測試
// -----------------------------------------------------------------------------

#[cfg(test)]
mod tests {
    use super::*;
    use std::time::Instant;

    #[test]
    fn test_orderbook_limit_match_and_depth() {
        let mut book = OrderBook::new();

        // 插入 3 檔買單: 100.0, 99.5, 99.0
        assert!(book.insert_order(1, SIDE_BID, ORDER_LIMIT, 100.0, 10.0, 0.0));
        assert!(book.insert_order(2, SIDE_BID, ORDER_LIMIT, 99.5, 20.0, 0.0));
        assert!(book.insert_order(3, SIDE_BID, ORDER_LIMIT, 99.0, 30.0, 0.0));

        // 插入 3 檔賣單: 101.0, 101.5, 102.0
        assert!(book.insert_order(4, SIDE_ASK, ORDER_LIMIT, 101.0, 15.0, 0.0));
        assert!(book.insert_order(5, SIDE_ASK, ORDER_LIMIT, 101.5, 25.0, 0.0));
        assert!(book.insert_order(6, SIDE_ASK, ORDER_LIMIT, 102.0, 35.0, 0.0));

        assert_eq!(book.best_bid(), Some(100.0));
        assert_eq!(book.best_ask(), Some(101.0));
        assert_eq!(book.spread(), Some(1.0));

        let (bids, asks) = book.get_depth(5);
        assert_eq!(bids.len(), 3);
        assert_eq!(bids[0], (100.0, 10.0));
        assert_eq!(asks.len(), 3);
        assert_eq!(asks[0], (101.0, 15.0));

        // 市價買單吃 20 單位 -> 應吃完 101.0 (15單位) + 101.5 (5單位)
        let res = book.match_order(SIDE_BID, ORDER_MARKET, 0.0, 20.0);
        assert!((res.matched_qty - 20.0).abs() < 1e-6);
        // VWAP = (15 * 101.0 + 5 * 101.5) / 20 = (1515 + 507.5) / 20 = 2022.5 / 20 = 101.125
        assert!((res.avg_price - 101.125).abs() < 1e-4);
        assert!(res.slippage > 0.0);
        assert_eq!(book.best_ask(), Some(101.5));
    }

    #[test]
    fn test_orderbook_iceberg_order() {
        let mut book = OrderBook::new();

        // 插入冰山賣單: 總量 100 單位，每批暴露 20 單位，價格 105.0
        assert!(book.insert_order(100, SIDE_ASK, ORDER_ICEBERG, 105.0, 100.0, 20.0));

        // 檢查 L2 可見深度: 只有 20 單位！
        let (_, asks) = book.get_depth(1);
        assert_eq!(asks[0], (105.0, 20.0));

        // 買單吃掉 30 單位
        let res = book.match_order(SIDE_BID, ORDER_MARKET, 0.0, 30.0);
        assert_eq!(res.matched_qty, 30.0);
        assert_eq!(res.avg_price, 105.0);

        // 剩餘總量 70 單位，第 2 批 20 單位中已被吃掉 10 單位，故當前可見量為 10 單位
        let (_, asks_after) = book.get_depth(1);
        assert_eq!(asks_after[0], (105.0, 10.0));
    }

    #[test]
    fn test_orderbook_cancel() {
        let mut book = OrderBook::new();
        book.insert_order(1, SIDE_BID, ORDER_LIMIT, 50.0, 10.0, 0.0);
        assert_eq!(book.total_orders(), 1);
        assert!(book.cancel_order(1));
        assert_eq!(book.total_orders(), 0);
        assert_eq!(book.best_bid(), None);
    }

    #[test]
    fn test_microsecond_matching_latency() {
        let mut book = OrderBook::new();
        // 預鋪 1,000 檔流動性
        for i in 1..=1000 {
            let price = 100.0 + (i as f64) * 0.01;
            book.insert_order(i, SIDE_ASK, ORDER_LIMIT, price, 100.0, 0.0);
        }

        let runs = 500;
        let start = Instant::now();
        for _ in 0..runs {
            let res = book.match_order(SIDE_BID, ORDER_MARKET, 0.0, 10.0);
            assert!(res.matched_qty > 0.0);
        }
        let elapsed = start.elapsed();
        let avg_us = elapsed.as_secs_f64() * 1_000_000.0 / (runs as f64);

        println!("⚡ OrderBook 單次撮合均耗: {:.3} μs", avg_us);
        assert!(avg_us < 5.0, "撮合延遲必須 < 5.0 μs，實測: {:.3} μs", avg_us);
    }
}
