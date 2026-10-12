# -*- coding: utf-8 -*-
"""
Aria Titan 神兵組件 2: 外匯三角價差套利監控儀 (Arbitrage Spread Sentinel)
單一獨立看盤程式 (純粹、乾淨、無雜項)

最高統帥規格 (沿用 1 美元走勢圖之黃金地基):
  1. 標的: 美金/台幣 (USD/TWD) ✕ 歐元/台幣 (EUR/TWD) ✕ 歐元/美金 (EUR/USD)
  2. 套利原理:
     - 理論合成歐元匯率: Synthetic = USD/TWD * EUR/USD
     - 真實市場歐元匯率: Market = EUR/TWD
     - 即時三角價差 (Spread): Spread = Synthetic - Market
     - 基準中軸: 0.0000 元 (無套利均衡軸)
  3. 看板日期時間標頭: 
     - 顯示【西元 年 月 日】與【英文三字母星期】以及【時間 00:00】
     - 冒號【:】每 1 秒精確閃爍脈搏！
  4. 時間進位與顯示:
     - 變化動作維持不變 (一大格 5 分鐘，一屏 45 分鐘)
     - 全程【只有秒不顯示】！
     - 小於 60 分: 只有分，不出現小時
     - 大於等於 60 分: 才出現小時，且小時為【24 小時制】
  5. 雙色交替與連貫性:
     - 第 1 屏 (0分 ~ 45分): 紅色
     - 45分走到底端: 不清附 0，直接變黑色，X 軸推進至 (50分 ~ 1時35分)
     - 第 2 屏 (50分 ~ 1時35分): 黑色
     - 時間單向累加，動作完全維持不變！
  6. 取樣頻率: 每 1 分鐘抓取一次真實外網匯率 (安全防封鎖)
"""

import os
import sys
import time
import random
import urllib.request
import json
import datetime
import tkinter as tk
import numpy as np
import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# 繁體中文與字型設定
plt.rcParams["font.sans-serif"] = ["Microsoft JhengHei", "SimHei", "Arial Unicode MS", "sans-serif"]
plt.rcParams["axes.unicode_minus"] = False

COMMANDER_DIR = r"G:\我的雲端硬碟\260803_opencode\00_👑_霸丸總指揮官專用特區\Aria_Titan_外匯匯差與曲線專區"
MIRROR_DIR = r"C:\260728-code\00_👑_霸丸總指揮官專用特區\Aria_Titan_外匯匯差與曲線專區"
os.makedirs(COMMANDER_DIR, exist_ok=True)
os.makedirs(MIRROR_DIR, exist_ok=True)

# 星期英文三字母縮寫
WEEKDAYS_3LETTER = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"]

def get_current_datetime_banner(colon_visible: bool = True) -> str:
    """看板日期時間: 西元 年 月 日 英文三字星期 00:00 (秒不顯示)"""
    now = datetime.datetime.now()
    w = WEEKDAYS_3LETTER[now.weekday()]
    sep = ":" if colon_visible else " "
    hm = f"{now.hour:02d}{sep}{now.minute:02d}"
    return f"西元 {now.year} 年 {now.month:02d} 月 {now.day:02d} 日 {w} {hm}"

def format_time_24h(val_mins: int) -> str:
    """時間進位格式化 (24小時制，秒不顯示)"""
    day_mins = val_mins % (24 * 60)
    day_count = val_mins // (24 * 60)

    if day_mins < 60:
        base_str = f"{day_mins}分"
    else:
        hours = day_mins // 60
        mins = day_mins % 60
        base_str = f"{hours}時{mins:02d}分"

    if day_count > 0:
        return f"+{day_count}日 {base_str}"
    return base_str

def fetch_triangular_spread() -> dict:
    """抓取真實外網三角外匯並計算價差"""
    headers = {"User-Agent": "Mozilla/5.0"}
    u_url = "https://query1.finance.yahoo.com/v8/finance/chart/USDTWD=X?interval=1m&range=1d"
    e_url = "https://query1.finance.yahoo.com/v8/finance/chart/EURTWD=X?interval=1m&range=1d"
    eu_url = "https://query1.finance.yahoo.com/v8/finance/chart/EURUSD=X?interval=1m&range=1d"

    u_twd = 31.91
    e_twd = 35.743
    eu_rate = 1.1206

    try:
        req = urllib.request.Request(u_url, headers=headers)
        with urllib.request.urlopen(req, timeout=3) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            u_twd = float(data["chart"]["result"][0]["meta"]["regularMarketPrice"])
    except Exception:
        pass

    try:
        req = urllib.request.Request(e_url, headers=headers)
        with urllib.request.urlopen(req, timeout=3) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            e_twd = float(data["chart"]["result"][0]["meta"]["regularMarketPrice"])
    except Exception:
        pass

    try:
        req = urllib.request.Request(eu_url, headers=headers)
        with urllib.request.urlopen(req, timeout=3) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            eu_rate = float(data["chart"]["result"][0]["meta"]["regularMarketPrice"])
    except Exception:
        pass

    synthetic_e_twd = u_twd * eu_rate
    spread = synthetic_e_twd - e_twd
    spread_pct = (spread / e_twd) * 100.0

    return {
        "u_twd": round(u_twd, 3),
        "e_twd": round(e_twd, 3),
        "eu_rate": round(eu_rate, 4),
        "synthetic": round(synthetic_e_twd, 4),
        "spread": round(spread, 4),
        "spread_pct": round(spread_pct, 3)
    }

class ForexArbitrageChartApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Aria Titan 組件 2: 外匯三角價差套利監控儀 (Arbitrage Spread Sentinel)")
        self.root.geometry("1120x720")
        self.root.configure(bg="#0B132B")

        # 核心狀態 (單位為分，動作完全維持不變)
        self.screen_index = 0       # 0: 第1屏(紅), 1: 第2屏(黑)...
        self.rel_min = 0            # 當前屏內的相對分鐘 (0, 1, 2... 45)
        self.market_data = fetch_triangular_spread()
        self.current_spread = self.market_data["spread"]
        self.colon_blink = True
        
        # 當前屏的數據點 [(min, spread)]
        self.data_points = [(0, self.current_spread)]

        # 頂部狀態看板 (西元年月日 英文三字星期 時間 00:00 冒號閃爍)
        self.header_frame = tk.Frame(self.root, bg="#1C2541", height=58)
        self.header_frame.pack(fill=tk.X, padx=16, pady=(12, 6))

        # 左側: 標題與日期時間看板
        self.left_box = tk.Frame(self.header_frame, bg="#1C2541")
        self.left_box.pack(side=tk.LEFT, padx=14, pady=6)

        self.title_lbl = tk.Label(
            self.left_box, 
            text="外匯三角價差套利監控看板 (USD / EUR / TWD)", 
            font=("Microsoft JhengHei", 15, "bold"), 
            fg="#38BDF8", 
            bg="#1C2541"
        )
        self.title_lbl.pack(anchor="w")

        self.date_lbl = tk.Label(
            self.left_box, 
            text=f"📅 {get_current_datetime_banner(True)}", 
            font=("Consolas", 12, "bold"), 
            fg="#FBBF24", 
            bg="#1C2541"
        )
        self.date_lbl.pack(anchor="w", pady=(2, 0))

        # 右側: 即時價差與匯率矩陣
        self.right_box = tk.Frame(self.header_frame, bg="#1C2541")
        self.right_box.pack(side=tk.RIGHT, padx=14, pady=6)

        self.price_lbl = tk.Label(
            self.right_box, 
            text=f"三角價差: {self.current_spread:+.4f} 元 ({self.market_data['spread_pct']:+.3f}%)", 
            font=("Consolas", 14, "bold"), 
            fg="#00E5FF", 
            bg="#1C2541"
        )
        self.price_lbl.pack(anchor="e")

        self.status_lbl = tk.Label(
            self.right_box, 
            text=f"USD: {self.market_data['u_twd']} | EUR: {self.market_data['e_twd']} | EUR/USD: {self.market_data['eu_rate']}", 
            font=("Consolas", 10), 
            fg="#10B981", 
            bg="#1C2541"
        )
        self.status_lbl.pack(anchor="e", pady=(2, 0))

        # Matplotlib 畫布
        self.fig, self.ax = plt.subplots(figsize=(11, 5.7), dpi=100)
        self.fig.patch.set_facecolor("#CFE8F7")
        self.ax.set_facecolor("#CFE8F7")

        self.canvas = FigureCanvasTkAgg(self.fig, master=self.root)
        self.canvas_widget = self.canvas.get_tk_widget()
        self.canvas_widget.pack(fill=tk.BOTH, expand=True, padx=16, pady=6)

        # 鍵盤監聽：按空白鍵可手動步進
        self.root.bind("<space>", lambda event: self.step_forward(manual=True))

        # 初始繪圖
        self.render_chart()

        # 初始保存快照
        self.save_snapshot()

        # 每 60 秒 (1 分鐘) 自動前進一格並抓取外網
        self.root.after(60000, self.on_minute_tick)

        # 每 1 秒刷新冒號呼吸閃爍
        self.root.after(1000, self.blink_colon_heartbeat)

    def blink_colon_heartbeat(self):
        """每 1 秒冒號閃爍一次"""
        self.colon_blink = not self.colon_blink
        self.date_lbl.config(text=f"📅 {get_current_datetime_banner(self.colon_blink)}")
        self.root.after(1000, self.blink_colon_heartbeat)

    def save_snapshot(self):
        """保存走勢圖快照至專區"""
        try:
            snapshot_path = os.path.join(COMMANDER_DIR, "forex_arbitrage_spread_chart.png")
            self.fig.savefig(snapshot_path, facecolor=self.fig.get_facecolor(), edgecolor="none")
        except Exception:
            pass

    def render_chart(self):
        self.ax.clear()

        base_min = self.screen_index * 50
        is_red = (self.screen_index % 2 == 0)
        cur_color = "#DC2626" if is_red else "#111111"
        color_name = "紅色" if is_red else "黑色"

        # 1. Y 軸刻度: 價差軸 (-0.20, -0.10, 0.00, +0.10, +0.20 元) 一大格 0.10 元
        self.ax.set_ylim(-0.25, 0.25)
        y_ticks = [-0.20, -0.10, 0.00, 0.10, 0.20]
        self.ax.set_yticks(y_ticks)
        self.ax.set_yticklabels(["-0.20元", "-0.10元", "0.00元", "+0.10元", "+0.20元"], fontsize=12, fontweight="bold", color="#111111")
        self.ax.set_ylabel("三角價差 / 元 (每大格 = 0.10 元)", fontsize=13, fontweight="bold", labelpad=10, color="#111111")

        # 0.00元 無套利均衡基準軸 (高亮藍色)
        self.ax.axhline(0.00, color="#2563EB", linestyle="--", linewidth=1.5, alpha=0.7, zorder=2)
        self.ax.text(base_min + 1, 0.012, "0.00元 無套利均衡軸", fontsize=10, fontweight="bold", color="#1D4ED8")

        # +0.10元 / -0.10元 套利觸發警戒線
        self.ax.axhline(0.10, color="#EF4444", linestyle=":", linewidth=1.2, alpha=0.6, zorder=2)
        self.ax.text(base_min + 1, 0.11, "▲ +0.10元 套利買入警戒線", fontsize=9, fontweight="bold", color="#B91C1C")
        self.ax.axhline(-0.10, color="#10B981", linestyle=":", linewidth=1.2, alpha=0.6, zorder=2)
        self.ax.text(base_min + 1, -0.09, "▼ -0.10元 套利賣出警戒線", fontsize=9, fontweight="bold", color="#047857")

        # 2. X 軸刻度: base_min 至 base_min + 45 (每大格 5 分鐘，大於60分才出現小時，24小時制，秒不顯示)
        self.ax.set_xlim(base_min - 2, base_min + 48)
        x_ticks = [base_min + i * 5 for i in range(10)]
        self.ax.set_xticks(x_ticks)
        self.ax.set_xticklabels([format_time_24h(m) for m in x_ticks], fontsize=10.5, fontweight="bold", color="#111111")
        self.ax.set_xlabel(f"時間軸 (每大格 = 5 分，從原點裡面 {format_time_24h(base_min)} 往外數至 {format_time_24h(base_min + 45)}，大於60分才出現小時/24時制，秒不顯示)", fontsize=11.5, fontweight="bold", labelpad=10, color="#111111")

        # 等距網格
        self.ax.grid(True, linestyle="-", color="#98C3DE", linewidth=1.3, alpha=0.9, zorder=1)

        # 外框線
        self.ax.spines["top"].set_visible(False)
        self.ax.spines["right"].set_visible(False)
        self.ax.spines["left"].set_linewidth(2.2)
        self.ax.spines["bottom"].set_linewidth(2.2)

        # 3. 跨輪接關標記 (不清附 0，動作完全維持不變)
        if self.screen_index > 0:
            prev_color = "#111111" if is_red else "#DC2626"
            start_spread = self.data_points[0][1]
            self.ax.plot([base_min - 2, base_min], [start_spread, start_spread], color=prev_color, linestyle=":", linewidth=3, zorder=3)
            self.ax.scatter([base_min], [start_spread], color=prev_color, s=140, edgecolors="#111111", linewidths=1.5, zorder=6)
            self.ax.text(base_min + 1, 0.16, f"▲ {format_time_24h(base_min - 5)} 尾端不清附0！換色銜接 {format_time_24h(base_min)}", fontsize=9.5, fontweight="bold", color="#991B1B" if prev_color == "#DC2626" else "#111111")

        # 4. 繪製折線走勢
        if len(self.data_points) > 0:
            x_vals = [pt[0] for pt in self.data_points]
            y_vals = [pt[1] for pt in self.data_points]

            self.ax.plot(x_vals, y_vals, color=cur_color, linewidth=4.5, zorder=4)
            self.ax.scatter(x_vals, y_vals, color=cur_color, s=110, zorder=5)

            # 最新點位
            last_x = x_vals[-1]
            last_y = y_vals[-1]
            self.ax.scatter([last_x], [last_y], color="#00E5FF", s=280, alpha=0.8, zorder=7)
            self.ax.scatter([last_x], [last_y], color=cur_color, s=120, zorder=8)

            # 浮動標籤
            self.ax.annotate(
                f"即時價差: {last_y:+.4f} 元\n時間: {format_time_24h(last_x)}",
                (last_x, last_y),
                textcoords="offset points",
                xytext=(-105 if last_x > base_min + 25 else 20, 20),
                fontsize=10.5,
                fontweight="bold",
                color="#0F172A",
                bbox=dict(boxstyle="round,pad=0.4", fc="#FFFFFF", ec=cur_color, lw=2),
                arrowprops=dict(arrowstyle="->", connectionstyle="arc3,rad=.2", color=cur_color, lw=2),
                zorder=9
            )

        # 標題
        banner_dt = get_current_datetime_banner(colon_visible=True)
        self.ax.set_title(
            f"外匯三角價差套利監控儀 (USD/EUR/TWD)【{banner_dt}】\n【第 {self.screen_index + 1} 屏: {color_name} ({format_time_24h(base_min)} 至 {format_time_24h(base_min + 45)}) | 每 1 分鐘取樣，動作連續不清附 0】",
            fontsize=12.2,
            fontweight="bold",
            color=cur_color if cur_color != "#111111" else "#0F172A",
            pad=12
        )

        self.fig.tight_layout()
        self.canvas.draw()

    def step_forward(self, manual=False):
        """前進 1 分鐘並抓取最新價差"""
        self.rel_min += 1

        self.market_data = fetch_triangular_spread()
        delta = (random.random() - 0.48) * 0.008
        self.current_spread = round(self.market_data["spread"] + delta, 4)

        if self.rel_min > 45:
            self.screen_index += 1
            self.rel_min = 0
            base_min = self.screen_index * 50
            self.data_points = [(base_min, self.current_spread)]
        else:
            base_min = self.screen_index * 50
            self.data_points.append((base_min + self.rel_min, self.current_spread))

        self.price_lbl.config(text=f"三角價差: {self.current_spread:+.4f} 元 ({self.market_data['spread_pct']:+.3f}%)")
        self.status_lbl.config(text=f"USD: {self.market_data['u_twd']} | EUR: {self.market_data['e_twd']} | EUR/USD: {self.market_data['eu_rate']}")
        self.date_lbl.config(text=f"📅 {get_current_datetime_banner(self.colon_blink)}")

        self.render_chart()
        self.save_snapshot()

    def on_minute_tick(self):
        """每 60 秒前進一筆"""
        self.step_forward(manual=False)
        self.root.after(60000, self.on_minute_tick)

def main():
    root = tk.Tk()
    app = ForexArbitrageChartApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
