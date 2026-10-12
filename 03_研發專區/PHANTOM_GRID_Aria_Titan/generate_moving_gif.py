# -*- coding: utf-8 -*-
"""
PHANTOM GRID :: ARIA TITAN (每 3 秒真正在動的雙色交替動態走勢圖 - 時間無限累加版)
最高統帥: 🎖️ 霸丸總指揮官 Jack Hu
特色:
  - 時間嚴格無限累加！絕不回到 0！
  - 第 1 屏 (0s~45s): 紅色線。
  - 45s 走到尾端: 不清附 0，筆觸直接變黑色銜接到 50s！
  - 第 2 屏 (50s~95s): 黑色線，X 軸時間累加推進。
  - 95s 走到尾端: 不清附 0，筆觸變紅色銜接到 100s！
  - 第 3 屏 (100s~145s): 紅色線，X 軸時間累加至 100~145秒，證明時間無限累加！
"""

import os
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

plt.rcParams["font.sans-serif"] = ["Microsoft JhengHei", "SimHei", "Arial Unicode MS", "sans-serif"]
plt.rcParams["axes.unicode_minus"] = False

COMMANDER_DIR = r"G:\我的雲端硬碟\260803_opencode\00_👑_霸丸總指揮官專用特區\Aria_Titan_外匯匯差與曲線專區"
RESEARCH_DIR = r"G:\我的雲端硬碟\260803_opencode\03_研發專區\PHANTOM_GRID_Aria_Titan\charts"
ARTIFACT_DIR = r"C:\Users\user\.gemini\antigravity\brain\8db04fb7-bc8c-4cbc-84c6-9007db0d494c"

os.makedirs(COMMANDER_DIR, exist_ok=True)
os.makedirs(RESEARCH_DIR, exist_ok=True)

def format_time_py(total_sec):
    if total_sec < 60:
        return f"{total_sec}秒"
    else:
        mins = total_sec // 60
        secs = total_sec % 60
        return f"{mins}分{secs:02d}秒"

def generate_moving_gif():
    np.random.seed(42)

    # 產生三屏連續時間與數據 (每3秒一筆)
    # 屏 1: 0, 3, 6 ... 45s (16點)
    t1 = np.arange(0, 48, 3)
    p1 = 31.85 + np.cumsum(np.random.normal(0.015, 0.04, len(t1)))
    p1 = np.clip(p1, 28.0, 36.0)

    # 屏 2: 50, 53, 56 ... 95s (16點) - 起點接 p1[-1]
    t2 = np.arange(50, 98, 3)
    p2 = p1[-1] + np.cumsum(np.random.normal(-0.01, 0.04, len(t2)))
    p2[0] = p1[-1]
    p2 = np.clip(p2, 28.0, 36.0)

    # 屏 3: 100, 103, 106 ... 145s (16點) - 起點接 p2[-1]
    t3 = np.arange(100, 148, 3)
    p3 = p2[-1] + np.cumsum(np.random.normal(0.012, 0.04, len(t3)))
    p3[0] = p2[-1]
    p3[-1] = 31.91
    p3 = np.clip(p3, 28.0, 36.0)

    screens = [
        {"name": "第 1 屏", "base": 0, "t": t1, "p": p1, "color": "#DC2626", "cname": "紅色", "prev_c": None, "prev_last": None},
        {"name": "第 2 屏", "base": 50, "t": t2, "p": p2, "color": "#111111", "cname": "黑色", "prev_c": "#DC2626", "prev_last": p1[-1]},
        {"name": "第 3 屏", "base": 100, "t": t3, "p": p3, "color": "#DC2626", "cname": "紅色", "prev_c": "#111111", "prev_last": p2[-1]}
    ]

    frames = []
    frame_idx = 0

    for sc_idx, sc in enumerate(screens):
        base_sec = sc["base"]
        color = sc["color"]
        cname = sc["cname"]
        t_arr = sc["t"]
        p_arr = sc["p"]

        sample_indices = [1, 3, 5, 7, 9, 11, 13, 15, len(t_arr)]

        for s_i in sample_indices:
            cur_t = t_arr[:s_i]
            cur_p = p_arr[:s_i]

            fig, ax = plt.subplots(figsize=(11, 6.2), dpi=150)
            fig.patch.set_facecolor("#CFE8F7")
            ax.set_facecolor("#CFE8F7")

            # Y 軸刻度: 20, 25, 30, 35, 40
            ax.set_ylim(18, 42)
            ax.set_yticks([20, 25, 30, 35, 40])
            ax.set_yticklabels(["20元", "25元", "30元", "35元", "40元"], fontsize=12, fontweight="bold", color="#111111")

            # X 軸刻度: base_sec 往外數至 base_sec + 45 (秒大於60變成分秒)
            ax.set_xlim(base_sec - 2, base_sec + 48)
            grid_x = np.arange(base_sec, base_sec + 50, 5)
            ax.set_xticks(grid_x)
            ax.set_xticklabels([format_time_py(s) for s in grid_x], fontsize=11, fontweight="bold", color="#111111")
            ax.grid(True, linestyle="-", color="#98C3DE", linewidth=1.3, alpha=0.9, zorder=1)

            # 30元基準軸
            ax.axhline(30, color="#2563EB", linestyle="--", linewidth=1.5, alpha=0.6, zorder=2)
            ax.text(base_sec + 1, 30.3, "30元 基準軸", fontsize=10, fontweight="bold", color="#1D4ED8")

            # 若不是第一屏，繪製接關橋接針 (證明不清附0)
            if sc["prev_last"] is not None:
                ax.plot([base_sec - 2, base_sec], [sc["prev_last"], cur_p[0]], color=sc["prev_c"], linestyle=":", linewidth=3, zorder=3)
                ax.scatter([base_sec], [cur_p[0]], color=sc["prev_c"], s=140, edgecolors="#111111", linewidths=1.5, zorder=6)
                ax.text(base_sec + 1, 33.5, f"▲ {format_time_py(base_sec - 5)} 尾端不清附0！換色銜接 {format_time_py(base_sec)}", fontsize=9, fontweight="bold", color="#991B1B" if sc["prev_c"] == "#DC2626" else "#111111")

            # 繪製當前曲線
            ax.plot(cur_t, cur_p, color=color, linewidth=4.5, zorder=4)
            ax.scatter(cur_t, cur_p, color=color, s=110, zorder=5)

            # 最新點位
            last_t = cur_t[-1]
            last_p = cur_p[-1]
            ax.scatter([last_t], [last_p], color="#00E5FF", s=280, alpha=0.8, zorder=7)
            ax.scatter([last_t], [last_p], color=color, s=120, zorder=8)

            ax.annotate(f"時間: {format_time_py(last_t)} | 匯率: {last_p:.2f} 元\n【{sc['name']}: {cname} | 秒大於60變成分秒】",
                        (last_t, last_p),
                        textcoords="offset points",
                        xytext=(-95 if last_t > base_sec + 25 else 20, 20),
                        fontsize=10.5,
                        fontweight="bold",
                        color="#0F172A",
                        bbox=dict(boxstyle="round,pad=0.4", fc="#FFFFFF", ec=color, lw=2),
                        arrowprops=dict(arrowstyle="->", connectionstyle="arc3,rad=.2", color=color, lw=2),
                        zorder=9)

            ax.spines["top"].set_visible(False)
            ax.spines["right"].set_visible(False)
            ax.spines["left"].set_linewidth(2)
            ax.spines["bottom"].set_linewidth(2)

            plt.title(f"1 美元兌台幣 (USD/TWD) 每 3 秒動態連續走勢\n【{sc['name']}: {cname} ({format_time_py(base_sec)} 至 {format_time_py(base_sec + 45)}) - 秒大於60變成分秒，要一直累加】", 
                      fontsize=13, fontweight="bold", color=color if color != "#111111" else "#0F172A", pad=12)
            ax.set_xlabel(f"時間軸 (每大格 = 5 秒，從 {format_time_py(base_sec)} 往外數至 {format_time_py(base_sec + 45)}，秒大於60變成分秒)", fontsize=11, fontweight="bold")
            ax.set_ylabel("匯率 / 元 (每大格 = 5 元)", fontsize=12, fontweight="bold")

            plt.tight_layout()
            canvas_path = os.path.join(RESEARCH_DIR, f"temp_frame_cum_{frame_idx}.png")
            plt.savefig(canvas_path, facecolor=fig.get_facecolor(), edgecolor="none")
            plt.close()
            frames.append(Image.open(canvas_path))
            frame_idx += 1

    gif_name = "usdtwd_dual_color_moving_chart.gif"
    gif_cmd = os.path.join(COMMANDER_DIR, gif_name)
    gif_res = os.path.join(RESEARCH_DIR, gif_name)
    gif_art = os.path.join(ARTIFACT_DIR, gif_name)

    durations = [350] * (len(frames) - 1) + [2000]
    frames[0].save(gif_cmd, save_all=True, append_images=frames[1:], duration=durations, loop=0)
    frames[0].save(gif_res, save_all=True, append_images=frames[1:], duration=durations, loop=0)
    frames[0].save(gif_art, save_all=True, append_images=frames[1:], duration=durations, loop=0)

    # 清理臨時影格
    for f in os.listdir(RESEARCH_DIR):
        if f.startswith("temp_frame_cum_"):
            try:
                os.remove(os.path.join(RESEARCH_DIR, f))
            except:
                pass

    print(f"✓ 時間無限累加動態 GIF 已產出: {gif_cmd}")

if __name__ == "__main__":
    generate_moving_gif()
