"""
====================================================================
👑 4 Core 旗艦級硬體配置、實驗板作動與 CAN/DXF 交付中心
====================================================================
"""

import io
import time
from datetime import datetime
from pathlib import Path
import json
import re
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import plotly.io as pio
from plotly.subplots import make_subplots
import streamlit as st

st.set_page_config(page_title="4 Core Hardware & Signal Master", layout="wide")

# ====================================================================
# 🛠️ 預設參數區
# ====================================================================
DEFAULT_FREQ = 1.0
DEFAULT_AMPLITUDE = 4.0
DEFAULT_OFFSET = 2.5
DEFAULT_KD = 0.05
DEFAULT_KI = 0.10
DEFAULT_LPF_ALPHA = 0.85
DEFAULT_LEAKY_FACTOR = 0.995
DEFAULT_UNIT_VIN = 'V'
DEFAULT_UNIT_DIFF = 'V/s'
DEFAULT_UNIT_INT = 'V·s'
DEFAULT_MCU_BRAND = 'Microchip'
DEFAULT_MCU_MODEL = 'PIC16F18855'
DEFAULT_POR_VOLTAGE = 2.7
DEFAULT_POR_DELAY_MS = 64
DEFAULT_CAN_BAUD = '500 kbps'
DEFAULT_CAN_ID_HEX = '0x18F'
DEFAULT_SYS_CLOCK_SRC = 'Internal (HFINTOSC)'
DEFAULT_SYS_CLOCK_FREQ_MHZ = 32
DEFAULT_PIN_ADC_IN = 'RA0'
DEFAULT_PIN_DAC_OUT = 'RA2'
DEFAULT_PIN_LED_RUN = 'RB0'
DEFAULT_PIN_CAN_TX = 'RB2'
DEFAULT_PIN_CAN_RX = 'RB3'

MCU_DATABASE = {
    "Microchip": ["PIC16F18855", "PIC18F45K22", "dsPIC33CK256MP508", "SAM D21"],
    "STMicroelectronics": ["STM32F103C8T6 (BluePill)", "STM32F401RE", "STM32G474RE", "STM32H743ZI"],
    "Texas Instruments": ["MSP430G2553", "TM4C123G", "C2000 TMS320F280049C"],
    "NXP": ["LPC1768", "S32K144", "i.MX RT1060"],
    "Espressif": ["ESP32-S3", "ESP32-C3"]
}

if "history_records" not in st.session_state:
    st.session_state.history_records = []

# --------------------------------------------------------------------
# 輔助函式
# --------------------------------------------------------------------
def pony_safety_check(pins: dict, clock_mhz: int, can_baud_str: str) -> tuple[bool, list]:
    warnings = []
    is_safe = True
    pin_usage = {}
    for role, pin in pins.items():
        clean_pin = pin.strip().upper()
        if clean_pin in pin_usage:
            is_safe = False
            warnings.append(f"❌ 嚴重衝突：【{role}】與【{pin_usage[clean_pin]}】同時使用了腳位 `{clean_pin}`！")
        else:
            pin_usage[clean_pin] = role
    baud_map = {"125 kbps": 0.125, "250 kbps": 0.25, "500 kbps": 0.5, "1 Mbps": 1.0}
    if clock_mhz < (baud_map.get(can_baud_str, 0.5) * 8):
        warnings.append(f"⚠️ 警告：主時脈 ({clock_mhz} MHz) 偏低，處理 {can_baud_str} CAN 鮑率可能存在採樣時序抖動風險。")
    return is_safe, warnings

def generate_can_dbc_text(can_id_hex: str) -> str:
    can_id_dec = int(can_id_hex, 16) if can_id_hex.startswith("0x") else int(can_id_hex)
    return f"""VERSION ""
NS_ :
BS_:
BU_: MCU_NODE TEST_BENCH

BO_ {can_id_dec} ANALOG_CALCULUS_FRAME: 8 MCU_NODE
 SG_ Vin_ADC : 0|16@1+ (0.001,0) [0|5] "V" TEST_BENCH
 SG_ Diff_Output : 16|16@1- (0.001,0) [-32.768|32.767] "V/s" TEST_BENCH
 SG_ Int_Output : 32|16@1- (0.001,0) [-32.768|32.767] "V.s" TEST_BENCH
 SG_ System_Status : 48|8@1+ (1,0) [0|255] "" TEST_BENCH
 SG_ Rolling_Counter : 56|8@1+ (1,0) [0|15] "" TEST_BENCH

CM_ BO_ {can_id_dec} "0V~5V Analog Signal Calculus Broadcast Frame (Agent 4 Core)";
"""

# --------------------------------------------------------------------
# 1. 頂部標題與即時時鐘
# --------------------------------------------------------------------
now_dt = datetime.now()
current_date_str = now_dt.strftime("%Y-%m-%d")
current_time_str = now_dt.strftime("%H:%M:%S")

top_c1, top_c2 = st.columns([3, 1])
with top_c1:
    st.title("👁️ 類比微積分示波器與實驗板作動中心")
with top_c2:
    st.markdown(
        f"""