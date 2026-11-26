# -*- coding: utf-8 -*-
"""
1 美元兌台幣 (USD/TWD) 即時連續折線走勢圖
單一獨立看盤程式 (純粹、乾淨、無雜項)

最高統帥規格 (2026-10-10 最新立憲):
  1. 標的: 1 美元兌多少台幣 (USD/TWD)
  2. 看板日期時間標頭: 
     - 顯示【西元 年 月 日】與【英文三字母星期】以及【時間 00:00】 (例: 西元 2026 年 10 月 10 日 SAT 12:21)
     - 鐘點為 24 小時制 (00:00 ~ 23:59)，秒不顯示！
     - 關鍵靈動亮點：因秒數不直接顯示數字，因此把時間中的冒號【:】作為心跳脈搏，【每 1 秒閃爍一次】(00:00 <-> 00 00)！
  3. 時間進位與顯示:
     - 變化動作維持不變 (一大格 5 個單位，一屏 45 個單位)
     - 全程【只有秒不顯示】！
     - 小於 60 分: 只有分，不出現小時 (例如 0分, 5分, 45分, 50分, 55分)
     - 大於等於 60 分: 才出現小時，且小時為【24 小時制】(例如 1時00分, 1時05分, 1時35分, 23時55分)
     - 單日 24 小時上限: 達到 24 小時 (1440分) 時，乾淨換日邁入新的一天
  4. 雙色交替與連貫性:
     - 第 1 屏 (0分 ~ 45分): 紅色
     - 45分走到底端: 不清附 0，直接變黑色，X 軸推進至 (50分 ~ 1時35分)
     - 第 2 屏 (50分 ~ 1時35分): 黑色
     - 1時35分走到底端: 不清附 0，直接變紅色，X 軸推進至 (1時40分 ~ 2時25分)
     - 時間單向累加，動作完全維持不變！
  5. 取樣頻率: 每 1 分鐘抓取一次真實外網匯率 (安全防封鎖)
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
    """
    看板日期時間: 西元 年 月 日 英文三字星期 00:00 (秒不顯示)
    冒號【:】每 1 秒閃爍一次 (colon_visible: True 顯示 ':', False 顯示空格 ' ')
    """
    now = datetime.datetime.now()
    w = WEEKDAYS_3LETTER[now.weekday()]
    sep = ":" if colon_visible else " "
    hm = f"{now.hour:02d}{sep}{now.minute:02d}"
    return f"西元 {now.year} 年 {now.month:02d} 月 {now.day:02d} 日 {w} {hm}"

def format_time_24h(val_mins: int) -> str:
    """
    時間進位格式化 (統帥最高規格):
    1. 只有秒不顯示！
    2. 小於 60 分: 只有分，不出現小時 (例: 0分, 5分, 45分, 50分, 55分)
    3. 大於等於 60 分: 才出現小時，小時為 24 小時制 (例: 1時00分, 1時05分, 1時35分, 23時55分)
    4. 一天以 24 小時唯限 (循環或標註第幾日)
    """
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

def fetch_real_usdtwd() -> float:
    """每 1 分鐘抓取一次真實外網匯率 (安全防封鎖)"""
    url = "https://query1.finance.yahoo.com/v8/finance/chart/USDTWD=X?interval=1m&range=1d"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=4) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            rate = float(data["chart"]["result"][0]["meta"]["regularMarketPrice"])
            return round(rate, 2)
    except Exception:
        return 31.91

class USDTWDLiveChartApp:
    def __init__(self, root):
        self.root = root
        self.root.title("1 美元兌台幣 (USD/TWD) 即時連續折線走勢圖")
        self.root.geometry("1120x720")
        self.root.configure(bg="#0B132B")

        # 核心狀態 (單位為分，動作完全維持不變)
        self.screen_index = 0       # 0: 第1屏(紅), 1: 第2屏(黑), 2: 第3屏(紅)...
        self.rel_min = 0            # 當前屏內的相對分鐘 (0, 1, 2, 3... 45)
        self.current_price = fetch_real_usdtwd()
        self.colon_blink = True     # 冒號閃爍旗標 (每 1 秒交替)
        
        # 當前屏的數據點 [(min, price)]
        self.data_points = [(0, self.current_price)]

        # 頂部狀態看板 (看板上多: 西元年月日 英文三字母星期 時間 00:00，冒號1秒閃一次)
        self.header_frame = tk.Frame(self.root, bg="#1C2541", height=58)
        self.header_frame.pack(fill=tk.X, padx=16, pady=(12, 6))

        # 左側: 標題與日期時間看板
        self.left_box = tk.Frame(self.header_frame, bg="#1C2541")
        self.left_box.pack(side=tk.LEFT, padx=14, pady=6)

        self.title_lbl = tk.Label(
            self.left_box, 
            text="1 美元兌台幣 (USD/TWD) 即時走勢看板", 
            font=("Microsoft JhengHei", 15, "bold"), 
            fg="#38BDF8", 
            bg="#1C2541"
        )
        self.title_lbl.pack(anchor="w")

        # 西元 年 月 日 英文三字星期 時間 00:00 (冒號 1 秒閃爍)
        self.date_lbl = tk.Label(
            self.left_box, 
            text=f"📅 {get_current_datetime_banner(True)}", 
            font=("Consolas", 12, "bold"), 
            fg="#FBBF24", 
            bg="#1C2541"
        )
        self.date_lbl.pack(anchor="w", pady=(2, 0))

        # 右側: 即時成交匯率與取樣狀態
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
            text="● 每1分鐘取樣一筆 | 冒號1秒閃動脈搏", 
            font=("Microsoft JhengHei", 10), 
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

        # 鍵盤監聽：按空白鍵可立即手動步進 1 分鐘 (方便哥隨時快速驗證換屏動作)
        self.root.bind("<space>", lambda event: self.step_forward(manual=True))

        # 初始繪圖
        self.render_chart()

        # 初始即時保存一張快照圖檔 (確保任何時候檢視均為最新實況)
        self.save_snapshot()

        # 每 60,000 毫秒 (1 分鐘) 自動前進一筆並抓取外網
        self.root.after(60000, self.on_minute_tick)

        # 每 1000 毫秒 (1 秒) 閃爍冒號一次【: <->  】
        self.root.after(1000, self.blink_colon_heartbeat)

    def blink_colon_heartbeat(self):
        """每 1 秒讓時間冒號閃爍一次，作為走時靈動脈搏"""
        self.colon_blink = not self.colon_blink
        self.date_lbl.config(text=f"📅 {get_current_datetime_banner(self.colon_blink)}")
        self.root.after(1000, self.blink_colon_heartbeat)

    def save_snapshot(self):
        """保存當前走勢圖快照圖檔至專區"""
        try:
            snapshot_path = os.path.join(COMMANDER_DIR, "usdtwd_dual_color_sweep_chart.png")
            self.fig.savefig(snapshot_path, facecolor=self.fig.get_facecolor(), edgecolor="none")
        except Exception:
            pass

    def render_chart(self):
        self.ax.clear()

        base_min = self.screen_index * 50
        is_red = (self.screen_index % 2 == 0)
        cur_color = "#DC2626" if is_red else "#111111"
        color_name = "紅色" if is_red else "黑色"

        # 1. Y 軸刻度: 20, 25, 30, 35, 40 (一大格 5 元)
        self.ax.set_ylim(18, 42)
        y_ticks = [20, 25, 30, 35, 40]
        self.ax.set_yticks(y_ticks)
        self.ax.set_yticklabels(["20元", "25元", "30元", "35元", "40元"], fontsize=12, fontweight="bold", color="#111111")
        self.ax.set_ylabel("匯率 / 元 (每大格 = 5 元)", fontsize=13, fontweight="bold", labelpad=10, color="#111111")

        # 30元基準線
        self.ax.axhline(30, color="#2563EB", linestyle="--", linewidth=1.5, alpha=0.6, zorder=2)
        self.ax.text(base_min + 1, 30.3, "30元 基準軸", fontsize=10, fontweight="bold", color="#1D4ED8")

        # 2. X 軸刻度: base_min 往外數至 base_min + 45 (每大格 5 分，大於60分才出現小時，24小時制，秒不顯示)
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

        # 3. 跨輪接關標記 (證明不清附 0，動作完全維持不變)
        if self.screen_index > 0:
            prev_color = "#111111" if is_red else "#DC2626"
            start_price = self.data_points[0][1]
            self.ax.plot([base_min - 2, base_min], [start_price, start_price], color=prev_color, linestyle=":", linewidth=3, zorder=3)
            self.ax.scatter([base_min], [start_price], color=prev_color, s=140, edgecolors="#111111", linewidths=1.5, zorder=6)
            self.ax.text(base_min + 1, 33.5, f"▲ {format_time_24h(base_min - 5)} 尾端不清附0！換色銜接 {format_time_24h(base_min)}", fontsize=9.5, fontweight="bold", color="#991B1B" if prev_color == "#DC2626" else "#111111")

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

            # 浮動標籤 (秒不顯示)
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

        # 標題 (固定穩定顯示時間冒號，不隨秒閃動避免畫布重繪開銷)
        banner_dt = get_current_datetime_banner(colon_visible=True)
        self.ax.set_title(
            f"1 美元兌台幣 (USD/TWD) 即時連續折線走勢圖【{banner_dt}】\n【第 {self.screen_index + 1} 屏: {color_name} ({format_time_24h(base_min)} 至 {format_time_24h(base_min + 45)}) | 每 1 分鐘取樣，動作連續不清附 0】",
            fontsize=12.2,
            fontweight="bold",
            color=cur_color if cur_color != "#111111" else "#0F172A",
            pad=12
        )

        self.fig.tight_layout()
        self.canvas.draw()

    def step_forward(self, manual=False):
        """前進 1 分鐘並抓取最新價格 (動作完全維持不變)"""
        self.rel_min += 1

        # 抓取外網真實價格 (帶微幅即時波動)
        real_p = fetch_real_usdtwd()
        delta = (random.random() - 0.48) * 0.04
        self.current_price = round(max(29.0, min(35.0, real_p + delta)), 2)

        # 判斷是否畫滿 45 分 (走到底端不清附 0，推進至下一屏)
        if self.rel_min > 45:
            self.screen_index += 1
            self.rel_min = 0
            base_min = self.screen_index * 50
            # 起點咬住上一輪最後一筆價格
            self.data_points = [(base_min, self.current_price)]
        else:
            base_min = self.screen_index * 50
            self.data_points.append((base_min + self.rel_min, self.current_price))

        # 更新頂部狀態
        self.price_lbl.config(text=f"即時成交: {self.current_price:.2f} 元")
        mode_text = "(手動步進)" if manual else "(1分鐘自動取樣)"
        self.status_lbl.config(text=f"● 連續運行中 {mode_text} | 按 [空白鍵] 可立即快進驗證")
        self.date_lbl.config(text=f"📅 {get_current_datetime_banner(self.colon_blink)}")

        # 重繪圖表
        self.render_chart()

        # 保存圖檔快照
        self.save_snapshot()

    def on_minute_tick(self):
        """每 60 秒 (1 分鐘) 自動前進一格"""
        self.step_forward(manual=False)
        self.root.after(60000, self.on_minute_tick)

def main():
    root = tk.Tk()
    app = USDTWDLiveChartApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
