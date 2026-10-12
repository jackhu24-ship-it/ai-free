# -*- coding: utf-8 -*-
"""
PHANTOM GRID :: ARIA TITAN (雙色交替連續追蹤圖引擎)
模組: generate_dual_color_sweep_chart.py
最高統帥: 🎖️ 霸丸總指揮官 Jack Hu
所屬單位: 指揮所特區 ✕ 第一辦公室

【統帥最新最高指示鐵律規格】:
  1. 兩種顏色交替表示：
     - 第一輪（第 1 屏: 0秒~45秒）：用【紅色 (Red)】繪製走勢！
     - 第二輪（第 2 屏: 50秒~95秒）：用【黑色 (Black)】繪製走勢！
  2. 為什麼要兩種顏色？
     - 清楚識別「每 3 秒取一次資料」的最新變化與輪次交替！
  3. 走到尾時的連貫性：
     - 走到尾端 (45秒) 時【不是清附歸零 0】，而是保留上一輪走勢，直接【變換顏色】連貫延伸到下一個點！
  4. X 軸時間動態前進：
     - 換色進入下一輪時，X 軸時間刻度自動同步向前遞增平移（例如: 50秒 ➔ 95秒）！
  5. Y 軸維持一大格 5 元 (20元, 25元, 30元, 35元, 40元)，主要參美元兌台幣。
"""

import os
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import datetime

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
CHARTS_DIR = os.path.join(CURRENT_DIR, "charts")
COMMANDER_DIR = r"G:\我的雲端硬碟\260803_opencode\00_👑_霸丸總指揮官專用特區\Aria_Titan_外匯匯差與曲線專區"
os.makedirs(CHARTS_DIR, exist_ok=True)
os.makedirs(COMMANDER_DIR, exist_ok=True)

plt.rcParams["font.sans-serif"] = ["Microsoft JhengHei", "SimHei", "Arial Unicode MS", "sans-serif"]
plt.rcParams["axes.unicode_minus"] = False

def generate_dual_color_sweep_chart(
    round_index: int = 1,  # 0: 第一輪(紅色 0~45s), 1: 第二輪(黑色 50~95s)
    history_round1: list = None,
    history_round2: list = None,
    current_rate: float = 31.91
) -> str:
    """產出符合統帥標準的雙色交替連續走勢實體圖檔"""

    # 預設數據：確保第一輪與第二輪之間 100% 緊密相連，絕不清附 0！
    if history_round1 is None:
        history_round1 = [31.42, 31.55, 31.68, 31.85, 31.76, 31.82, 31.95, 32.10, 31.98, 32.05]
    if history_round2 is None:
        # 第二輪起點直接咬住第一輪尾端 32.05，平滑延續到最新價
        history_round2 = [32.05, 32.15, 32.08, 31.96, 31.88, 31.92, 31.95, 32.02, 31.98, current_rate]

    window_size = 10
    interval_s = 5

    # 判斷當前輪次的時間軸
    if round_index % 2 == 0:
        # 第一輪：0秒 ~ 45秒
        start_sec = 0
        current_color = "#E11D48"  # 鮮艷紅
        prev_color = "#111111"     # 墨黑
        current_data = history_round1
        round_title = "【第 1 輪: 紅色 (0秒 ➔ 45秒)】"
    else:
        # 第二輪：50秒 ~ 95秒 (走到尾不歸零，X軸時間推進，變換黑色！)
        start_sec = 50
        current_color = "#111111"  # 墨黑
        prev_color = "#E11D48"     # 鮮艷紅
        current_data = history_round2
        round_title = "【第 2 輪: 變換黑色！X軸時間推進 (50秒 ➔ 95秒)，連貫不清附0】"

    x_seconds = np.array([start_sec + i * interval_s for i in range(window_size)])
    y_rates = np.array(current_data)

    # 建立 300 DPI 印刷級高解析度畫布
    fig, ax = plt.subplots(figsize=(11, 6.5), dpi=200)
    fig.patch.set_facecolor("#CFE8F7")
    ax.set_facecolor("#CFE8F7")

    # Y 軸：一大格 5 元 (20元, 25元, 30元, 35元, 40元)
    ax.set_ylim(18, 42)
    ax.set_yticks([20, 25, 30, 35, 40])
    ax.set_yticklabels(["20元", "25元", "30元", "35元", "40元"], fontsize=13, fontweight="bold", color="#111111")

    # X 軸：從裡面往外數 (每大格 5 秒)
    ax.set_xlim(start_sec - 2, start_sec + 48)
    ax.set_xticks(x_seconds)
    x_labels = [f"{s}秒" for s in x_seconds]
    ax.set_xticklabels(x_labels, fontsize=12, fontweight="bold", color="#111111")

    # 等距網格
    ax.grid(True, linestyle="-", color="#98C3DE", linewidth=1.4, alpha=0.9, zorder=1)

    # 30元基準線
    ax.axhline(30, color="#2563EB", linestyle="--", linewidth=1.5, alpha=0.7, zorder=2)
    ax.text(start_sec + 1, 30.3, "30元 基準軸", fontsize=10, fontweight="bold", color="#1D4ED8")

    # 若是第二輪，在背景以淡化虛線繪製第一輪紅色殘影，展示「絕不清附 0」的絕對連貫傳承
    if round_index % 2 == 1:
        x_prev_ghost = np.array([start_sec - 50 + i * interval_s for i in range(window_size)])
        # 連接點（45秒到50秒的跨輪接針）
        bridge_x = [start_sec, start_sec + interval_s]
        bridge_y = [history_round1[-1], history_round2[1]]
        ax.plot(bridge_x, bridge_y, color="#E11D48", linestyle=":", linewidth=3, zorder=3)
        ax.text(start_sec + 1, 33.5, "▲ 跨輪換色無縫接關點\n(45s紅 ➔ 50s黑)", fontsize=9, fontweight="bold", color="#9F1239")

    # 繪製當前輪次的主折線 (第一輪紅，第二輪黑)
    line_label = f"當前走勢: {current_color} (每3秒採集)"
    ax.plot(x_seconds, y_rates, color=current_color, linewidth=4.8, zorder=4, label=line_label)
    ax.scatter(x_seconds, y_rates, color=current_color, s=140, zorder=5)

    # 最新即時點位 (高亮發光探針)
    ax.scatter([x_seconds[-1]], [y_rates[-1]], color="#00E5FF", s=320, alpha=0.7, zorder=6)
    ax.scatter([x_seconds[-1]], [y_rates[-1]], color=current_color, s=130, zorder=7)

    # 標籤文字
    color_desc = "紅色" if round_index % 2 == 0 else "黑色"
    ax.annotate(f"最新成交: {current_rate:.2f} 元\n(當前輪次: {color_desc} | 每3秒採集)",
                (x_seconds[-1], y_rates[-1]),
                textcoords="offset points",
                xytext=(-85, 22),
                fontsize=11,
                fontweight="bold",
                color="#0F172A",
                bbox=dict(boxstyle="round,pad=0.4", fc="#FFFFFF", ec=current_color, lw=2),
                arrowprops=dict(arrowstyle="->", connectionstyle="arc3,rad=.2", color=current_color, lw=2),
                zorder=8)

    # 外框線
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#111111")
    ax.spines["left"].set_linewidth(2.2)
    ax.spines["bottom"].set_color("#111111")
    ax.spines["bottom"].set_linewidth(2.2)

    # 標題
    plt.title(f"1 美元兌台幣 (USD/TWD) 雙色交替連續折線走勢大圖\n{round_title}", 
              fontsize=16, fontweight="bold", pad=16, color="#0A0A0A")
    ax.set_xlabel(f"時間軸 (每大格 = 5 秒，從原點裡面 {start_sec}秒 往外數至 {start_sec + 45}秒)", fontsize=13, fontweight="bold", labelpad=10, color="#111111")
    ax.set_ylabel("匯率 / 元 (每大格 = 5 元)", fontsize=14, fontweight="bold", labelpad=10, color="#111111")

    plt.tight_layout()

    out_name = "usdtwd_dual_color_sweep_chart.png"
    out_local = os.path.join(CHARTS_DIR, out_name)
    out_cmd = os.path.join(COMMANDER_DIR, out_name)

    plt.savefig(out_local, facecolor=fig.get_facecolor(), edgecolor="none")
    plt.savefig(out_cmd, facecolor=fig.get_facecolor(), edgecolor="none")
    plt.close()

    print(f"✓ 雙色交替走勢圖產出: {out_local}")
    print(f"✓ 哥的專區同步完成: {out_cmd}")
    return out_local

if __name__ == "__main__":
    # 生成第二輪 (黑色 50s~95s 接續第一輪紅色 0s~45s，展示跨輪換色與X軸平移)
    generate_dual_color_sweep_chart(round_index=1, current_rate=31.91)
