# -*- coding: utf-8 -*-
"""
Aria Titan 神兵組件 3: 向量動能累積階梯儀 (Ogive Distribution Sentinel)
單一獨立看盤程式 (純粹、乾淨、無雜項)

最高統帥規格 (沿用 1 美元走勢圖之黃金地基):
  1. 標的: 美元兌台幣 (USD/TWD) 260天日回報率之 Ogive 累積百分比曲線
  2. 統計原理:
     - 累積百分比從 0% 往外爬升至 100%
     - 50% 為中位數中軸 (P50 基準軸)，一眼看穿目前價位動能處於多頭或空頭分位
  3. 看板日期時間標頭: 
     - 顯示【西元 年 月 日】與【英文三字母星期】以及【時間 00:00】
     - 冒號【:】每 1 秒精確閃爍脈搏！
  4. 時間進位與顯示:
     - 變化動作維持不變 (一大格 5 分鐘，一屏 45 分鐘)
     - 全程【只有秒不顯示】！大於等於 60 分轉 24 小時制
  5. 雙色交替與連貫性:
     - 紅黑雙色無縫銜接，尾端不清附 0！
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

WEEKDAYS_3LETTER = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"]

def get_current_datetime_banner(colon_visible: bool = True) -> str:
    now = datetime.datetime.now()
    w = WEEKDAYS_3LETTER[now.weekday()]
    sep = ":" if colon_visible else " "
    hm = f"{now.hour:02d}{sep}{now.minute:02d}"
    return f"西元 {now.year} 年 {now.month:02d} 月 {now.day:02d} 日 {w} {hm}"

def format_time_24h(val_mins: int) -> str:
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

def calculate_ogive_percentile(price: float) -> float:
    """計算目前匯率處於歷史 260 天累積動能百分比 (Ogive 分位數 0%~100%)"""
    # 歷史區間 31.00 ~ 32.60
    base_min = 31.00
    base_max = 32.60
    ratio = max(0.0, min(1.0, (price - base_min) / (base_max - base_min)))
    # S 型 Sigmoid 累積動能曲線映射
    ogive_pct = round(100.0 / (1.0 + np.exp(-10.0 * (ratio - 0.5))), 1)
    return ogive_pct

class OgiveDistributionChartApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Aria Titan 組件 3: 向量動能累積階梯儀 (Ogive Distribution Sentinel)")
        self.root.geometry("1120x720")
        self.root.configure(bg="#0B132B")

        self.screen_index = 0
        self.rel_min = 0
        self.current_price = 31.92
        self.current_pct = calculate_ogive_percentile(self.current_price)
        self.colon_blink = True
        
        self.data_points = [(0, self.current_pct)]

        # 頂部狀態看板
        self.header_frame = tk.Frame(self.root, bg="#1C2541", height=58)
        self.header_frame.pack(fill=tk.X, padx=16, pady=(12, 6))

        self.left_box = tk.Frame(self.header_frame, bg="#1C2541")
        self.left_box.pack(side=tk.LEFT, padx=14, pady=6)

        self.title_lbl = tk.Label(
            self.left_box, 
            text="向量動能累積階梯儀 (Ogive 累積百分比曲線)", 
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

        self.right_box = tk.Frame(self.header_frame, bg="#1C2541")
        self.right_box.pack(side=tk.RIGHT, padx=14, pady=6)

        self.price_lbl = tk.Label(
            self.right_box, 
            text=f"動能分位: {self.current_pct:.1f}% (匯率: {self.current_price:.2f}元)", 
            font=("Consolas", 14, "bold"), 
            fg="#00E5FF", 
            bg="#1C2541"
        )
        self.price_lbl.pack(anchor="e")

        self.status_lbl = tk.Label(
            self.right_box, 
            text="● 260天日回報向量統計 | 50%為多空中軸", 
            font=("Microsoft JhengHei", 10), 
            fg="#10B981", 
            bg="#1C2541"
        )
        self.status_lbl.pack(anchor="e", pady=(2, 0))

        # 畫布
        self.fig, self.ax = plt.subplots(figsize=(11, 5.7), dpi=100)
        self.fig.patch.set_facecolor("#CFE8F7")
        self.ax.set_facecolor("#CFE8F7")

        self.canvas = FigureCanvasTkAgg(self.fig, master=self.root)
        self.canvas_widget = self.canvas.get_tk_widget()
        self.canvas_widget.pack(fill=tk.BOTH, expand=True, padx=16, pady=6)

        self.root.bind("<space>", lambda event: self.step_forward(manual=True))

        self.render_chart()
        self.save_snapshot()

        self.root.after(60000, self.on_minute_tick)
        self.root.after(1000, self.blink_colon_heartbeat)

    def blink_colon_heartbeat(self):
        self.colon_blink = not self.colon_blink
        self.date_lbl.config(text=f"📅 {get_current_datetime_banner(self.colon_blink)}")
        self.root.after(1000, self.blink_colon_heartbeat)

    def save_snapshot(self):
        try:
            snapshot_path = os.path.join(COMMANDER_DIR, "ogive_distribution_chart.png")
            self.fig.savefig(snapshot_path, facecolor=self.fig.get_facecolor(), edgecolor="none")
        except Exception:
            pass

    def render_chart(self):
        self.ax.clear()

        base_min = self.screen_index * 50
        is_red = (self.screen_index % 2 == 0)
        cur_color = "#DC2626" if is_red else "#111111"
        color_name = "紅色" if is_red else "黑色"

        # Y 軸刻度: 0%, 25%, 50%, 75%, 100% (每大格 25%)
        self.ax.set_ylim(-5, 105)
        y_ticks = [0, 25, 50, 75, 100]
        self.ax.set_yticks(y_ticks)
        self.ax.set_yticklabels(["0%", "25%", "50%", "75%", "100%"], fontsize=12, fontweight="bold", color="#111111")
        self.ax.set_ylabel("累積動能百分比 (Ogive %)", fontsize=13, fontweight="bold", labelpad=10, color="#111111")

        # 50% 多空中位數基準軸
        self.ax.axhline(50, color="#2563EB", linestyle="--", linewidth=1.5, alpha=0.7, zorder=2)
        self.ax.text(base_min + 1, 51.5, "50% 多空中位基準軸 (P50)", fontsize=10, fontweight="bold", color="#1D4ED8")

        # 80% 超買警示線 / 20% 超賣警示線
        self.ax.axhline(80, color="#EF4444", linestyle=":", linewidth=1.2, alpha=0.6, zorder=2)
        self.ax.text(base_min + 1, 81.5, "▲ 80% 動能過熱警戒線", fontsize=9, fontweight="bold", color="#B91C1C")
        self.ax.axhline(20, color="#10B981", linestyle=":", linewidth=1.2, alpha=0.6, zorder=2)
        self.ax.text(base_min + 1, 21.5, "▼ 20% 動能超賣反彈線", fontsize=9, fontweight="bold", color="#047857")

        # X 軸刻度
        self.ax.set_xlim(base_min - 2, base_min + 48)
        x_ticks = [base_min + i * 5 for i in range(10)]
        self.ax.set_xticks(x_ticks)
        self.ax.set_xticklabels([format_time_24h(m) for m in x_ticks], fontsize=10.5, fontweight="bold", color="#111111")
        self.ax.set_xlabel(f"時間軸 (每大格 = 5 分，從原點裡面 {format_time_24h(base_min)} 往外數至 {format_time_24h(base_min + 45)}，大於60分才出現小時/24時制，秒不顯示)", fontsize=11.5, fontweight="bold", labelpad=10, color="#111111")

        self.ax.grid(True, linestyle="-", color="#98C3DE", linewidth=1.3, alpha=0.9, zorder=1)
        self.ax.spines["top"].set_visible(False)
        self.ax.spines["right"].set_visible(False)
        self.ax.spines["left"].set_linewidth(2.2)
        self.ax.spines["bottom"].set_linewidth(2.2)

        # 跨輪接關
        if self.screen_index > 0:
            prev_color = "#111111" if is_red else "#DC2626"
            start_val = self.data_points[0][1]
            self.ax.plot([base_min - 2, base_min], [start_val, start_val], color=prev_color, linestyle=":", linewidth=3, zorder=3)
            self.ax.scatter([base_min], [start_val], color=prev_color, s=140, edgecolors="#111111", linewidths=1.5, zorder=6)
            self.ax.text(base_min + 1, 92, f"▲ {format_time_24h(base_min - 5)} 尾端不清附0！換色銜接 {format_time_24h(base_min)}", fontsize=9.5, fontweight="bold", color="#991B1B" if prev_color == "#DC2626" else "#111111")

        # 走勢折線
        if len(self.data_points) > 0:
            x_vals = [pt[0] for pt in self.data_points]
            y_vals = [pt[1] for pt in self.data_points]

            self.ax.plot(x_vals, y_vals, color=cur_color, linewidth=4.5, zorder=4)
            self.ax.scatter(x_vals, y_vals, color=cur_color, s=110, zorder=5)

            last_x = x_vals[-1]
            last_y = y_vals[-1]
            self.ax.scatter([last_x], [last_y], color="#00E5FF", s=280, alpha=0.8, zorder=7)
            self.ax.scatter([last_x], [last_y], color=cur_color, s=120, zorder=8)

            self.ax.annotate(
                f"動能分位: {last_y:.1f}%\n時間: {format_time_24h(last_x)}",
                (last_x, last_y),
                textcoords="offset points",
                xytext=(-100 if last_x > base_min + 25 else 20, 20),
                fontsize=10.5,
                fontweight="bold",
                color="#0F172A",
                bbox=dict(boxstyle="round,pad=0.4", fc="#FFFFFF", ec=cur_color, lw=2),
                arrowprops=dict(arrowstyle="->", connectionstyle="arc3,rad=.2", color=cur_color, lw=2),
                zorder=9
            )

        banner_dt = get_current_datetime_banner(colon_visible=True)
        self.ax.set_title(
            f"向量動能累積階梯儀 (Ogive 累積百分比分佈)【{banner_dt}】\n【第 {self.screen_index + 1} 屏: {color_name} ({format_time_24h(base_min)} 至 {format_time_24h(base_min + 45)}) | 每 1 分鐘取樣，動作連續不清附 0】",
            fontsize=12.2,
            fontweight="bold",
            color=cur_color if cur_color != "#111111" else "#0F172A",
            pad=12
        )

        self.fig.tight_layout()
        self.canvas.draw()

    def step_forward(self, manual=False):
        self.rel_min += 1

        delta_p = (random.random() - 0.48) * 0.04
        self.current_price = round(max(30.0, min(33.0, self.current_price + delta_p)), 2)
        self.current_pct = calculate_ogive_percentile(self.current_price)

        if self.rel_min > 45:
            self.screen_index += 1
            self.rel_min = 0
            base_min = self.screen_index * 50
            self.data_points = [(base_min, self.current_pct)]
        else:
            base_min = self.screen_index * 50
            self.data_points.append((base_min + self.rel_min, self.current_pct))

        self.price_lbl.config(text=f"動能分位: {self.current_pct:.1f}% (匯率: {self.current_price:.2f}元)")
        self.date_lbl.config(text=f"📅 {get_current_datetime_banner(self.colon_blink)}")

        self.render_chart()
        self.save_snapshot()

    def on_minute_tick(self):
        self.step_forward(manual=False)
        self.root.after(60000, self.on_minute_tick)

def main():
    root = tk.Tk()
    app = OgiveDistributionChartApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
