# 圖五：邁向全球第一甘特圖

> 原始向量圖：[mmd/spec_05_gantt_roadmap.mmd](mmd/spec_05_gantt_roadmap.mmd)（單一真理源，修改請先改 .mmd）

```mermaid
gantt
    title PHANToM Grid 邁向全球第一作戰總行程
    dateFormat  YYYY-MM-DD
    axisFormat  %m/%d

    section 戰役一 外事防禦與自學暖身
    專案立項與四圖一表落盤        :done, p0, 2026-10-21, 2026-10-23
    通訊防火牆與防呆裝甲          :active, p1, 2026-10-23, 2026-10-27
    Room 1~5 自學模組自測         :p2, 2026-10-24, 2026-11-02
    Vultr 環境與沙盒預備          :p3, 2026-10-28, 2026-11-02

    section 戰役二 Vultr Agent Rush
    開賽總裝                      :crit, v1, 2026-11-03, 2026-11-06
    10 大抽屜與沙盒壓測           :crit, v2, 2026-11-06, 2026-11-08
    官方交件                      :v3, 2026-11-08, 2026-11-09

    section 戰役三 具身物理與世界模型
    ROS2 / Isaac Sim 橋接         :ph1, 2026-11-10, 2026-11-25
    JEPA 潛在預測可視化           :ph2, 2026-11-18, 2026-12-05

    section 戰役四 形式化證明與封王
    Lean 4 / Z3 形式化門禁        :f1, 2026-12-06, 2026-12-20
    Kiroween 收官與 2027 白皮書   :f2, 2026-12-21, 2026-12-31
    2027 旗艦發布                 :f3, 2027-01-01, 2027-01-15
```n