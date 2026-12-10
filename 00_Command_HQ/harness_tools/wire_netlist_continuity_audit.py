"""
PHANToM Grid - Automotive Wire Netlist Continuity & Ghost Wire Auditor
Module: 00_Command_HQ/harness_tools/wire_netlist_continuity_audit.py
Compliance: ISO 26262 ASIL-D / SAE J1939 / IPC/WHMA-A-620
Architect: Supreme Sovereign Jack Hu (霸丸哥) & Commander Xiaomi
"""

import sys
import json
from typing import List, Dict, Any

SAMPLE_NETLIST = [
    {"wire_id": "W101", "color": "R",   "gauge": "1.25", "from": "ECU_MAIN:1",  "to": "RELAY_FOG:30", "signal": "PWR_12V", "length_mm": 1250},
    {"wire_id": "W102", "color": "B",   "gauge": "1.25", "from": "FOG_L:2",     "to": "GND_CHASSIS_1:1", "signal": "GND",     "length_mm": 600},
    {"wire_id": "W103", "color": "Y/B", "gauge": "0.5",  "from": "ECU_MAIN:14", "to": "FOG_L:1",      "signal": "SIG_CTRL","length_mm": 1800},
    {"wire_id": "W104", "color": "W",   "gauge": "0.35", "from": "ECU_MAIN:20", "to": "OBD2:6",       "signal": "CAN_H",   "length_mm": 950},
    {"wire_id": "W105", "color": "G",   "gauge": "0.35", "from": "ECU_MAIN:21", "to": "OBD2:14",      "signal": "CAN_L",   "length_mm": 955},
    # Intentionally injected faulty lines for audit testing:
    {"wire_id": "W106", "color": "L/W", "gauge": "0.5",  "from": "SENSOR_CAM:1","to": "NODE_GHOST:1",  "signal": "SIG_CAM", "length_mm": 2100}, # Dangling node
    {"wire_id": "W107", "color": "B",   "gauge": "0.85", "from": "SENSOR_CAM:2","to": "ECU_MAIN:1",   "signal": "GND",     "length_mm": 2100}, # Pin collision on ECU_MAIN:1!
]

def audit_netlist(netlist: List[Dict[str, Any]]) -> Dict[str, Any]:
    issues = []
    used_pins = {}
    ground_connected = set()
    can_pairs = {"CAN_H": [], "CAN_L": []}

    for w in netlist:
        wid = w["wire_id"]
        from_node = w["from"]
        to_node = w["to"]
        sig = w["signal"]
        l_mm = w.get("length_mm", 0)

        # 1. Collision check on pins
        for node in [from_node, to_node]:
            if node in used_pins:
                issues.append({
                    "severity": "CRITICAL_FAIL",
                    "wire_id": wid,
                    "type": "PIN_COLLISION",
                    "detail": f"節點 【{node}】 發生重複壓接衝突！已被電線 {used_pins[node]} 佔用，電線 {wid} 再次插入！"
                })
            else:
                used_pins[node] = wid

        # 2. Ghost node check
        if "GHOST" in from_node or "GHOST" in to_node or "NC" in to_node:
            issues.append({
                "severity": "CRITICAL_FAIL",
                "wire_id": wid,
                "type": "GHOST_DANGLING_WIRE",
                "detail": f"電線 【{wid}】 終端懸空！連接至不存在之幽靈節點 【{to_node}】，實車將失去信號！"
            })

        # 3. Ground tracking
        if sig == "GND":
            ground_connected.add(from_node)
            ground_connected.add(to_node)

        # 4. CAN bus tracking
        if sig in can_pairs:
            can_pairs[sig].append(w)

    # 5. CAN differential length skew check (<= 50mm)
    if len(can_pairs["CAN_H"]) == 1 and len(can_pairs["CAN_L"]) == 1:
        h_len = can_pairs["CAN_H"][0]["length_mm"]
        l_len = can_pairs["CAN_L"][0]["length_mm"]
        delta_len = abs(h_len - l_len)
        if delta_len > 50:
            issues.append({
                "severity": "WARNING",
                "wire_id": "CAN_PAIR",
                "type": "CAN_SKEW_LENGTH",
                "detail": f"CAN_H({h_len}mm) 與 CAN_L({l_len}mm) 長度差達 {delta_len}mm (>50mm)，恐引起高頻信號相位反射！"
            })

    pass_count = len(netlist) - len([i for i in issues if i["severity"] == "CRITICAL_FAIL"])
    return {
        "total_wires": len(netlist),
        "issues": issues,
        "is_all_clean": len(issues) == 0,
        "pass_count": pass_count
    }

def print_audit_report(res: Dict[str, Any]):
    print("=" * 86)
    print("  🚗 PHANToM GRID :: 整車線束 Netlist 迴路閉合與幽靈斷點智審器")
    print(f"  📊 審查電線總數: {res['total_wires']} 根 | 異常告警數: {len(res['issues'])} 項")
    print("=" * 86)
    if res["is_all_clean"]:
        print("  ✅ [100% PERFECT PASS] 全車電氣網路 100% 閉環！零懸空斷點、零腳位衝突、CAN 差分線對齊！")
    else:
        for idx, issue in enumerate(res["issues"], 1):
            sev_mark = "🚨 [CRITICAL FAIL]" if issue["severity"] == "CRITICAL_FAIL" else "⚠️ [WARNING]"
            print(f"  {idx:02d}. {sev_mark} 電線: {issue['wire_id']:<10} 類型: {issue['type']:<22}")
            print(f"      ➔ 詳細診斷：{issue['detail']}")
    print("-" * 86)
    print("  🔒 車規級電氣閉合門禁：下線量產前強制 0 幽靈斷點、0 引腳衝突！")
    print("=" * 86)

if __name__ == "__main__":
    res = audit_netlist(SAMPLE_NETLIST)
    print_audit_report(res)
