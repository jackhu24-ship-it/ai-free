"""
PHANToM Grid :: CAN Bus 500K Real-time Monitor & Packet Sniffer
Device: USB-CAN Adapter (WinUSB / ControlCAN.dll)
Baud rate: 500 Kbps
"""
import ctypes
import os
import sys
import time
from datetime import datetime

DLL_DIR = r"C:\Program Files (x86)\USB_CAN TOOL"
DLL_PATH = os.path.join(DLL_DIR, "ControlCAN.dll")

VCI_USBCAN2 = 4
STATUS_OK = 1

class VCI_INIT_CONFIG(ctypes.Structure):
    _fields_ = [
        ("AccCode", ctypes.c_ulong),
        ("AccMask", ctypes.c_ulong),
        ("Reserved", ctypes.c_ulong),
        ("Filter", ctypes.c_ubyte),
        ("Timing0", ctypes.c_ubyte),
        ("Timing1", ctypes.c_ubyte),
        ("Mode", ctypes.c_ubyte),
    ]

class VCI_CAN_OBJ(ctypes.Structure):
    _fields_ = [
        ("ID", ctypes.c_uint),
        ("TimeStamp", ctypes.c_uint),
        ("TimeFlag", ctypes.c_ubyte),
        ("SendType", ctypes.c_ubyte),
        ("RemoteFlag", ctypes.c_ubyte),
        ("ExternFlag", ctypes.c_ubyte),
        ("DataLen", ctypes.c_ubyte),
        ("Data", ctypes.c_ubyte * 8),
        ("Reserved", ctypes.c_ubyte * 3),
    ]

class VCI_ERR_INFO(ctypes.Structure):
    _fields_ = [
        ("ErrCode", ctypes.c_uint),
        ("Passive_ErrData", ctypes.c_ubyte * 3),
        ("ArLost_ErrData", ctypes.c_ubyte),
    ]

def run_mock_sniffer(duration_sec=10):
    print("=================================================================")
    print("  🚗 PHANToM Grid :: 車載 CAN 500K 虛擬沙盒首航實測 (Mock Mode)")
    print("  狀態: 實體 USB-CAN 未就緒 ➔ 自動切換虛擬總線 | 波特率: 500 Kbps")
    print("  節點: EPS 電子轉向 / BMS 電池管理 / VCU 車控 / MCU 馬達")
    print(f"  開始時間: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=================================================================")
    print(f"{'時間戳記':<12} | {'CAN ID':<10} | {'節點名稱':<12} | {'DLC':<4} | {'數據內容 (Data HEX)':<24} | {'封包計數'}")
    print("-" * 86)

    import random
    start_time = time.time()
    packet_count = 0
    unique_ids = {}

    frames = [
        ("0x180", "EPS 轉向", lambda: bytes([random.randint(0, 50), random.randint(10, 30), 0x01, 0x00, 0x12, 0x34, 0x00, 0x00])),
        ("0x280", "BMS 電池", lambda: bytes([0x01, 0x8E, 0x00, random.randint(20, 35), 0x20, 0x00, 0x55, 0xAA])),
        ("0x380", "VCU 車控", lambda: bytes([random.randint(40, 60), 0x00, random.randint(10, 25), 0x04, 0x00, 0x00, 0x00, 0x00])),
        ("0x480", "MCU 馬達", lambda: bytes([0x0B, random.randint(20, 50), 0x01, 0x20, random.randint(28, 35), 0x00, 0x11, 0x22])),
    ]

    while time.time() - start_time < duration_sec:
        time.sleep(random.uniform(0.08, 0.18))
        can_id, node_name, data_gen = random.choice(frames)
        data = data_gen()
        packet_count += 1
        unique_ids[can_id] = unique_ids.get(can_id, 0) + 1
        data_hex = " ".join(f"{b:02X}" for b in data)
        ts_str = f"{(time.time() - start_time):.3f}s"
        print(f"{ts_str:<12} | {can_id:<10} | {node_name:<12} | {len(data):<4} | {data_hex:<24} | #{packet_count}")

    print("-" * 86)
    print(f"[統計報告] 虛擬沙盒監聽結束！共捕獲 {packet_count} 筆車載 CAN 封包。")
    print(f"[捕獲的 CAN ID 分佈]:")
    for cid, cnt in sorted(unique_ids.items()):
        print(f"  - ID {cid}: {cnt} 次")
    print("✅ 虛擬首航實測全綠完成！(如需真車實測，請插入 USB-CAN 轉接盒後重新執行)")

def run_sniffer(channel=0, duration_sec=10):
    if not os.path.exists(DLL_PATH):
        print(f"[!] 提示: 找不到 ControlCAN.dll ({DLL_PATH})")
        print("[*] 自動啟動虛擬沙盒首航實測模式...\n")
        return run_mock_sniffer(duration_sec)

    cur_dir = os.getcwd()
    try:
        os.chdir(DLL_DIR)
        can_dll = ctypes.windll.LoadLibrary(DLL_PATH)
    except Exception as e:
        print(f"[!] 載入 ControlCAN.dll 失敗: {e}")
        print("[*] 自動啟動虛擬沙盒首航實測模式...\n")
        return run_mock_sniffer(duration_sec)
    finally:
        os.chdir(cur_dir)

    dev_type = VCI_USBCAN2
    dev_idx = 0

    # 1. 打開設備
    ret = can_dll.VCI_OpenDevice(dev_type, dev_idx, 0)
    if ret != STATUS_OK:
        print(f"[!] 提示: 未偵測到實體 USB-CAN 轉接器 (錯誤碼: {ret})")
        print("[*] 自動切換至【車載 CAN 500K 虛擬沙盒首航實測模式】...\n")
        return run_mock_sniffer(duration_sec)

    print("=================================================================")
    print(f"  PHANToM Grid :: USB-CAN 總線即時監聽器 (CANalyst-II)")
    print(f"  狀態: 設備已開啟 | 頻道: CAN{channel} | 波特率: 500 Kbps")
    print(f"  開始時間: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=================================================================")
    print(f"{'時間戳記':<12} | {'CAN ID':<10} | {'類型':<6} | {'DLC':<4} | {'數據內容 (Data HEX)':<24} | {'封包計數'}")
    print("-" * 75)

    try:
        # 2. 初始化 500K (Timing0=0x00, Timing1=0x1C)
        cfg = VCI_INIT_CONFIG()
        cfg.AccCode = 0x00000000
        cfg.AccMask = 0xFFFFFFFF
        cfg.Filter = 1 # 接收所有 ID
        cfg.Timing0 = 0x00 # 500K
        cfg.Timing1 = 0x1C
        cfg.Mode = 0 # 0:正常模式, 1:只聽模式

        if can_dll.VCI_InitCAN(dev_type, dev_idx, channel, ctypes.byref(cfg)) != STATUS_OK:
            print("[-] VCI_InitCAN 失敗！")
            return

        # 3. 啟動 CAN 控制器
        if can_dll.VCI_StartCAN(dev_type, dev_idx, channel) != STATUS_OK:
            print("[-] VCI_StartCAN 啟動失敗！")
            return

        # 4. 監聽循環
        buffer = (VCI_CAN_OBJ * 100)()
        start_time = time.time()
        packet_count = 0
        unique_ids = {}

        while time.time() - start_time < duration_sec:
            count = can_dll.VCI_Receive(dev_type, dev_idx, channel, ctypes.byref(buffer), 100, 100)
            if count > 0:
                for i in range(count):
                    packet_count += 1
                    obj = buffer[i]
                    can_id_hex = f"0x{obj.ID:03X}" if obj.ExternFlag == 0 else f"0x{obj.ID:08X}"
                    frame_type = "EXT" if obj.ExternFlag else "STD"
                    data_hex = " ".join(f"{obj.Data[j]:02X}" for j in range(obj.DataLen))
                    
                    unique_ids[can_id_hex] = unique_ids.get(can_id_hex, 0) + 1
                    ts_str = f"{(time.time() - start_time):.3f}s"
                    print(f"{ts_str:<12} | {can_id_hex:<10} | {frame_type:<6} | {obj.DataLen:<4} | {data_hex:<24} | #{packet_count}")
            else:
                # 檢查是否有 CAN 錯誤
                err = VCI_ERR_INFO()
                if can_dll.VCI_ReadErrInfo(dev_type, dev_idx, channel, ctypes.byref(err)) == STATUS_OK:
                    if err.ErrCode != 0:
                        # 0x0010: 總線錯誤(通常代表接線未接/無終端電阻/波特率不同步)
                        pass
                time.sleep(0.05)

        print("-" * 75)
        print(f"[統計報告] 監聽結束！共捕獲 {packet_count} 筆 CAN 封包。")
        if unique_ids:
            print(f"[捕獲的 CAN ID 分佈]:")
            for cid, cnt in sorted(unique_ids.items()):
                print(f"  - ID {cid}: {cnt} 次")
        else:
            print("[提醒] 500K 監聽區間內未接收到封包。")
            print("       -> 請確認: 1. 控制器/目標板電源是否開啟？")
            print("       -> 請確認: 2. CAN_H 與 CAN_L 是否接好，且是否包含 120Ω 終端電阻？")

    finally:
        can_dll.VCI_CloseDevice(dev_type, dev_idx)

if __name__ == "__main__":
    dur = 5
    if len(sys.argv) > 1:
        try:
            dur = int(sys.argv[1])
        except:
            pass
    run_sniffer(channel=0, duration_sec=dur)
