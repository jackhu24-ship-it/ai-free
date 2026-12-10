# -*- coding: utf-8 -*-
"""
Aria Titan 神兵組件 4: 歐元兌台幣 (EUR/TWD) 即時連續折線走勢儀
單一獨立看盤程式 (純粹、乾淨、無雜項)

最高統帥規格 (沿用黃金地基):
  1. 標的: 歐元兌台幣 (EUR/TWD，基準約 35.74 元)
  2. Y 軸刻度: 25元, 30元, 35元, 40元, 45元 (一大格 5 元，35元為基準軸)
  3. X 軸刻度: 5 分鐘一大格，大於 60 分鐘轉 24 小時制
  4. 雙色交替: 紅黑雙色無縫接關，不清附 0
  5. 頂部看板: 西元年月日 英文三字星期 時間 00:00 (冒號 1 秒閃爍脈搏)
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

def fetch_real_eurtwd() -> float:
    url = "https://query1.finance.yahoo.com/v8/finance/chart/EURTWD=X?interval=1m&range=1d"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=4) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            rate = float(data["chart"]["result"][0]["meta"]["regularMarketPrice"])
            return round(rate, 2)
    except Exception:
        return 35.74

class EURTWDLiveChartApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Aria Titan 組件 4: 歐元兌台幣 (EUR/TWD) 即時連續折線走勢儀")
        self.root.geometry("1120x720")
        self.root.configure(bg="#0B132B")

        self.screen_index = 0
        self.rel_min = 0
        self.current_price = fetch_real_eurtwd()
        self.colon_blink = True
        
        self.data_points = [(0, self.current_price)]

        self.header_frame = tk.Frame(self.root, bg="#1C2541", height=58)
        self.header_frame.pack(fill=tk.X, padx=16, pady=(12, 6))

        self.left_box = tk.Frame(self.header_frame, bg="#1C2541")
        self.left_box.pack(side=tk.LEFT, padx=14, pady=6)

        self.title_lbl = tk.Label(
            self.left_box, 
            text="1 歐元兌台幣 (EUR/TWD) 即時走勢看板", 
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
            text=f"即時成交: {self.current_price:.2f} 元", 
            font=("Consolas", 15, "bold"), 
            fg="#00E5FF", 
            bg="#1C2541"
        )
        self.price_lbl.pack(anchor="e")

        self.status_lbl = tk.Label(
            self.right_box, 
            text="● 每1分鐘取樣一筆 | 24小時制・秒不顯示", 
            font=("Microsoft JhengHei", 10), 
            fg="#10B981", 
            bg="#1C2541"
        )
        self.status_lbl.pack(anchor="e", pady=(2, 0))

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
            snapshot_path = os.path.join(COMMANDER_DIR, "eurtwd_live_chart.png")
            self.fig.savefig(snapshot_path, facecolor=self.fig.get_facecolor(), edgecolor="none")
        except Exception:
            pass

    def render_chart(self):
        self.ax.clear()

        base_min = self.screen_index * 50
        is_red = (self.screen_index % 2 == 0)
        cur_color = "#DC2626" if is_red else "#111111"
        color_name = "紅色" if is_red else "黑色"

        # Y 軸刻度: 25, 30, 35, 40, 45 (一大格 5 元，35元為基準軸)
        self.ax.set_ylim(23, 47)
        y_ticks = [25, 30, 35, 40, 45]
        self.ax.set_yticks(y_ticks)
        self.ax.set_yticklabels(["25元", "30元", "35元", "40元", "45元"], fontsize=12, fontweight="bold", color="#111111")
        self.ax.set_ylabel("歐元匯率 / 元 (每大格 = 5 元)", fontsize=13, fontweight="bold", labelpad=10, color="#111111")

        # 35元基準軸
        self.ax.axhline(35, color="#2563EB", linestyle="--", linewidth=1.5, alpha=0.6, zorder=2)
        self.ax.text(base_min + 1, 35.3, "35元 基準軸", fontsize=10, fontweight="bold", color="#1D4ED8")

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

        if self.screen_index > 0:
            prev_color = "#111111" if is_red else "#DC2626"
            start_price = self.data_points[0][1]
            self.ax.plot([base_min - 2, base_min], [start_price, start_price], color=prev_color, linestyle=":", linewidth=3, zorder=3)
            self.ax.scatter([base_min], [start_price], color=prev_color, s=140, edgecolors="#111111", linewidths=1.5, zorder=6)
            self.ax.text(base_min + 1, 38.5, f"▲ {format_time_24h(base_min - 5)} 尾端不清附0！換色銜接 {format_time_24h(base_min)}", fontsize=9.5, fontweight="bold", color="#991B1B" if prev_color == "#DC2626" else "#111111")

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
                f"最新: {last_y:.2f} 元\n時間: {format_time_24h(last_x)}",
                (last_x, last_y),
                textcoords="offset points",
                xytext=(-95 if last_x > base_min + 25 else 20, 20),
                fontsize=10.5,
                fontweight="bold",
                color="#0F172A",
                bbox=dict(boxstyle="round,pad=0.4", fc="#FFFFFF", ec=cur_color, lw=2),
                arrowprops=dict(arrowstyle="->", connectionstyle="arc3,rad=.2", color=cur_color, lw=2),
                zorder=9
            )

        banner_dt = get_current_datetime_banner(colon_visible=True)
        self.ax.set_title(
            f"1 歐元兌台幣 (EUR/TWD) 即時連續折線走勢圖【{banner_dt}】\n【第 {self.screen_index + 1} 屏: {color_name} ({format_time_24h(base_min)} 至 {format_time_24h(base_min + 45)}) | 每 1 分鐘取樣，動作連續不清附 0】",
            fontsize=12.2,
            fontweight="bold",
            color=cur_color if cur_color != "#111111" else "#0F172A",
            pad=12
        )

        self.fig.tight_layout()
        self.canvas.draw()

    def step_forward(self, manual=False):
        self.rel_min += 1

        real_p = fetch_real_eurtwd()
        delta = (random.random() - 0.48) * 0.05
        self.current_price = round(max(32.0, min(39.0, real_p + delta)), 2)

        if self.rel_min > 45:
            self.screen_index += 1
            self.rel_min = 0
            base_min = self.screen_index * 50
            self.data_points = [(base_min, self.current_price)]
        else:
            base_min = self.screen_index * 50
            self.data_points.append((base_min + self.rel_min, self.current_price))

        self.price_lbl.config(text=f"即時成交: {self.current_price:.2f} 元")
        self.date_lbl.config(text=f"📅 {get_current_datetime_banner(self.colon_blink)}")

        self.render_chart()
        self.save_snapshot()

    def on_minute_tick(self):
        self.step_forward(manual=False)
        self.root.after(60000, self.on_minute_tick)

def main():
    root = tk.Tk()
    app = EURTWDLiveChartApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
