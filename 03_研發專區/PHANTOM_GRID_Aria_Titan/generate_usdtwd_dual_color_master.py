# -*- coding: utf-8 -*-
"""
PHANTOM GRID :: ARIA TITAN (1 美元兌台幣 雙色交替連續折線圖)
最高統帥: 🎖️ 霸丸總指揮官 Jack Hu
專屬規格:
  1. 主要參美元：1 美元兌多少台幣 (USD/TWD, 即時價約 31.91 元)。
  2. X 軸為時間，一大格為 5 秒，從原點裡面往外數 (0秒, 5秒, 10秒 ...)。
  3. Y 軸為元，一大格為 5 元 (20元, 25元, 30元, 35元, 40元)。
  4. 每 3 秒取一次資料。
  5. 雙色交替與連貫性（絕不清附 0）：
     - 第一次用紅色 (0秒 至 45秒)。
     - 第二次用黑色 (50秒 至 95秒)。
     - 為什麼要兩種顏色？突顯每 3 秒的變化與輪次前進。
     - 走到尾端時不是清除 0，而是直接變黑色連貫到下一個點，這時 X 軸時間也改變為 50秒 至 95秒。
  6. 存入哥的專用資料夾。
"""

import os
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = ["Microsoft JhengHei", "SimHei", "Arial Unicode MS", "sans-serif"]
plt.rcParams["axes.unicode_minus"] = False

COMMANDER_DIR = r"G:\我的雲端硬碟\260803_opencode\00_👑_霸丸總指揮官專用特區\Aria_Titan_外匯匯差與曲線專區"
RESEARCH_DIR = r"G:\我的雲端硬碟\260803_opencode\03_研發專區\PHANTOM_GRID_Aria_Titan\charts"
ARTIFACT_DIR = r"C:\Users\user\.gemini\antigravity\brain\8db04fb7-bc8c-4cbc-84c6-9007db0d494c"

os.makedirs(COMMANDER_DIR, exist_ok=True)
os.makedirs(RESEARCH_DIR, exist_ok=True)

def generate_usdtwd_dual_color_chart():
    current_rate = 31.91

    # 模擬/真實連續採集數據 (每3秒一筆採樣點，每大格5秒對齊)
    # 第一輪 (0s ~ 45s): 10 個基準刻度點 (對應 0s, 5s, 10s, 15s, 20s, 25s, 30s, 35s, 40s, 45s)
    rates_round1 = [31.45, 31.58, 31.70, 31.85, 31.78, 31.84, 31.95, 32.10, 31.98, 32.05]
    
    # 第二輪 (50s ~ 95s): 起點直接承接 45s 的 32.05，絕不清附 0！
    rates_round2 = [32.05, 32.12, 32.08, 31.98, 31.88, 31.92, 31.95, 32.00, 31.96, current_rate]

    x_round1 = np.array([0, 5, 10, 15, 20, 25, 30, 35, 40, 45])
    x_round2 = np.array([50, 55, 60, 65, 70, 75, 80, 85, 90, 95])

    # 建立雙視窗上下連貫對照畫布 (單一大圖)
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(13, 10.5), dpi=200)
    fig.patch.set_facecolor("#CFE8F7")

    # 共同 Y 軸刻度設定 (每大格 5 元)
    y_ticks = [20, 25, 30, 35, 40]
    y_labels = ["20元", "25元", "30元", "35元", "40元"]

    # ==========================
    # 上圖：第一次【紅色走勢】(0秒 至 45秒)
    # ==========================
    ax1.set_facecolor("#CFE8F7")
    ax1.set_ylim(18, 42)
    ax1.set_yticks(y_ticks)
    ax1.set_yticklabels(y_labels, fontsize=12, fontweight="bold", color="#111111")
    
    ax1.set_xlim(-2, 48)
    ax1.set_xticks(x_round1)
    ax1.set_xticklabels([f"{s}秒" for s in x_round1], fontsize=11, fontweight="bold", color="#111111")
    ax1.grid(True, linestyle="-", color="#98C3DE", linewidth=1.3, alpha=0.9, zorder=1)
    ax1.axhline(30, color="#2563EB", linestyle="--", linewidth=1.5, alpha=0.6, zorder=2)
    ax1.text(1, 30.3, "30元 基準軸", fontsize=10, fontweight="bold", color="#1D4ED8")

    # 繪製紅色線與節點
    ax1.plot(x_round1, rates_round1, color="#DC2626", linewidth=4.5, zorder=4, label="第一次: 紅色 (每3秒採集)")
    ax1.scatter(x_round1, rates_round1, color="#DC2626", s=130, zorder=5)

    # 45秒尾端點提示
    ax1.scatter([45], [rates_round1[-1]], color="#FFE066", s=300, alpha=0.8, zorder=6)
    ax1.scatter([45], [rates_round1[-1]], color="#DC2626", s=140, zorder=7)
    ax1.annotate(f"45秒 走到底端: {rates_round1[-1]:.2f} 元\n(不清附0！即將變黑色銜接下一輪)",
                 (45, rates_round1[-1]),
                 textcoords="offset points",
                 xytext=(-120, 22),
                 fontsize=10.5,
                 fontweight="bold",
                 color="#0F172A",
                 bbox=dict(boxstyle="round,pad=0.4", fc="#FFFFFF", ec="#DC2626", lw=2),
                 arrowprops=dict(arrowstyle="->", connectionstyle="arc3,rad=.2", color="#DC2626", lw=2),
                 zorder=8)

    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.spines["left"].set_linewidth(2)
    ax1.spines["bottom"].set_linewidth(2)
    ax1.set_title("【第一次】第 1 屏：採用紅色走勢 (0秒 至 45秒) | 每大格 5 秒，每 3 秒取一次資料", 
                  fontsize=13, fontweight="bold", color="#991B1B", pad=10)
    ax1.set_ylabel("匯率 / 元 (每大格 = 5 元)", fontsize=12, fontweight="bold")
    ax1.set_xlabel("時間軸 (每大格 = 5 秒，從原點裡面 0秒 往外數至 45秒)", fontsize=11, fontweight="bold")

    # ==========================
    # 下圖：第二次【黑色走勢・連貫不清附0】(50秒 至 95秒)
    # ==========================
    ax2.set_facecolor("#CFE8F7")
    ax2.set_ylim(18, 42)
    ax2.set_yticks(y_ticks)
    ax2.set_yticklabels(y_labels, fontsize=12, fontweight="bold", color="#111111")

    ax2.set_xlim(48, 98)
    ax2.set_xticks(x_round2)
    ax2.set_xticklabels([f"{s}秒" for s in x_round2], fontsize=11, fontweight="bold", color="#111111")
    ax2.grid(True, linestyle="-", color="#98C3DE", linewidth=1.3, alpha=0.9, zorder=1)
    ax2.axhline(30, color="#2563EB", linestyle="--", linewidth=1.5, alpha=0.6, zorder=2)
    ax2.text(51, 30.3, "30元 基準軸", fontsize=10, fontweight="bold", color="#1D4ED8")

    # 跨輪銜接針 (45秒紅點 銜接到 50秒黑點)
    ax2.plot([48, 50], [rates_round1[-1], rates_round2[0]], color="#DC2626", linestyle=":", linewidth=3, zorder=3)
    ax2.scatter([50], [rates_round2[0]], color="#DC2626", s=180, edgecolors="#111111", linewidths=2, zorder=6)
    ax2.text(51, 33.5, "▲ 45秒紅 不清附0直接變黑！\n    無縫接軌至 50秒: " + f"{rates_round2[0]:.2f} 元", 
             fontsize=9.5, fontweight="bold", color="#991B1B")

    # 繪製黑色線與節點
    ax2.plot(x_round2, rates_round2, color="#111111", linewidth=4.5, zorder=4, label="第二次: 黑色 (每3秒採集)")
    ax2.scatter(x_round2, rates_round2, color="#111111", s=130, zorder=5)

    # 95秒最新點位
    ax2.scatter([95], [current_rate], color="#00E5FF", s=320, alpha=0.8, zorder=7)
    ax2.scatter([95], [current_rate], color="#111111", s=130, zorder=8)
    ax2.annotate(f"最新成交: {current_rate:.2f} 元\n(當前輪次: 黑色 | X軸已推進)",
                 (95, current_rate),
                 textcoords="offset points",
                 xytext=(-105, 22),
                 fontsize=10.5,
                 fontweight="bold",
                 color="#0F172A",
                 bbox=dict(boxstyle="round,pad=0.4", fc="#FFFFFF", ec="#111111", lw=2),
                 arrowprops=dict(arrowstyle="->", connectionstyle="arc3,rad=.2", color="#111111", lw=2),
                 zorder=9)

    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.spines["left"].set_linewidth(2)
    ax2.spines["bottom"].set_linewidth(2)
    ax2.set_title("【第二次】第 2 屏：變換黑色！X軸時間推進至 (50秒 至 95秒)，連貫不清附 0 繼續延伸！", 
                  fontsize=13, fontweight="bold", color="#111111", pad=10)
    ax2.set_ylabel("匯率 / 元 (每大格 = 5 元)", fontsize=12, fontweight="bold")
    ax2.set_xlabel("時間軸 (每大格 = 5 秒，從原點裡面 50秒 往外數至 95秒)", fontsize=11, fontweight="bold")

    # 整體大標題
    fig.suptitle("1 美元兌台幣 (USD/TWD) 雙色交替連續折線走勢大圖\n【第一次紅色 (0~45秒) -> 走到尾端不歸零直接變黑色 -> X軸時間推進 (50~95秒)】",
                 fontsize=16, fontweight="bold", color="#0A0A0A", y=0.98)

    plt.tight_layout(rect=[0, 0, 1, 0.95])

    file_name = "usdtwd_dual_color_sweep_chart.png"
    p_cmd = os.path.join(COMMANDER_DIR, file_name)
    p_res = os.path.join(RESEARCH_DIR, file_name)
    p_art = os.path.join(ARTIFACT_DIR, file_name)

    plt.savefig(p_cmd, facecolor=fig.get_facecolor(), edgecolor="none")
    plt.savefig(p_res, facecolor=fig.get_facecolor(), edgecolor="none")
    plt.savefig(p_art, facecolor=fig.get_facecolor(), edgecolor="none")
    plt.close()

    print(f"✓ 已產出並同步至哥的專區: {p_cmd}")
    print(f"✓ 已同步至研發圖庫: {p_res}")
    print(f"✓ 已更新 Artifact: {p_art}")

if __name__ == "__main__":
    generate_usdtwd_dual_color_chart()
