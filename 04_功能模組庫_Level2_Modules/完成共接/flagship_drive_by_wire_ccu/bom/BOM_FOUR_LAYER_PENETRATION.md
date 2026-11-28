# SBW-CCU 四層穿透式工業製造 BOM 表 (Four-Layer Industrial BOM)
## 模組番號：PG-FLAGSHIP-CCU-01 | 車規級線控底盤控制器 (10,000 套量產基準)

### 成本結構總覽 (Cost Breakdown Structure)
- **Layer 1: 電子電氣 BOM (Electronics & PCB)**：$138.50 USD (57.1%)
- **Layer 2: 機械五金結構 BOM (Mechanical & Enclosure)**：$42.80 USD (17.6%)
- **Layer 3: 導熱熱流與絕緣 BOM (Thermal & Insulation)**：$16.20 USD (6.7%)
- **Layer 4: 工裝加工、組裝與包裝 BOM (Labor, SMT, Tooling & Box)**：$45.00 USD (18.6%)
- **總單位製造成本 (Unit COGS)**：**$242.50 USD**
- **市場競品均價 (Competitor Price)**：$580.00 ~ $720.00 USD
- **預估毛利率 (Gross Margin)**：**58.2% ~ 66.3%**

---

### Layer 1: 電子電氣元器件清單 (PCBA Electronics BOM)
| 料號 (MPN) | 製造商 | 描述與規格 | 封裝 | 單機用量 (Qty) | 單價 (USD) | 小計 (USD) | 認證等級 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **SAK-TC397XP-256F300S** | Infineon | 32-bit TriCore ASIL-D MCU 300MHz 16MB Flash | BGA-292 | 1 | $42.00 | $42.00 | AEC-Q100 Grade 1 |
| **S32G274AAR0** (備選) | NXP | 車規高算力通訊閘道處理器 Quad A53 + 3x M7 | FCBGA-525 | 1 (備選) | - | - | AEC-Q100 Grade 2 |
| **NTBG020N120SC1** | onsemi | EliteSiC MOSFET 1200V 20mΩ 103A 6-Phase Bridge | TO-247-4L | 6 | $6.50 | $39.00 | AEC-Q101 |
| **TCAN1044VDRQ1** | TI | Dual High-Speed CAN-FD Transceiver 5Mbps | SOIC-8 | 2 | $0.85 | $1.70 | AEC-Q100 Grade 1 |
| **TLF35584QVVS1** | Infineon | Automotive System Supply PMIC with Watchdog | VQFN-48 | 1 | $5.80 | $5.80 | ISO 26262 ASIL-D |
| **AD2S1210BSTZ** | ADI | 10-to-16 Bit Variable Resolution Resolver-to-Digital Converter | LQFP-48 | 1 | $9.20 | $9.20 | AEC-Q100 |
| **BCAP0350** | Maxwell | 2.7V 350F 超電容（壓降瞬態箝位組） | Radial | 4 | $4.20 | $16.80 | 車規抗振認證 |
| **6-Layer TG180 PCB** | FastPrint | 6層沉金阻抗控制車規板 (2oz Copper, 1.6mm) | 160x120mm | 1 | $14.00 | $14.00 | IPC-6012 Class 3 |
| **Passive Array** | TDK/Murata | AEC-Q200 0603/0805 車規電阻電容磁珠全套 | SMD | 1式 | $10.00 | $10.00 | AEC-Q200 |

---

### Layer 2: 機械五金結構清單 (Mechanical BOM)
| 料號 | 規格/工藝 | 材質與表面處理 | 單機用量 | 單價 (USD) | 小計 (USD) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **SBW-HOUSING-01** | 鋁合金高壓壓鑄散熱底座 (Die-Casting) | ADC12, 本色陽極氧化 | 1 | $24.00 | $24.00 |
| **SBW-COVER-01** | 上蓋沖壓成型件 (Sheet Metal Stamping) | AL5052-H32, 黑色粉體烤漆 | 1 | $8.50 | $8.50 |
| **AMPSEAL-23P** | TE Connectivity 23-Pin 車規防水線束接插件 | PBT GF30, IP67/IP69K | 1 | $7.80 | $7.80 |
| **SEAL-GASKET-01** | 全周防水導電橡膠密封圈 (EMI Gasket) | 矽膠 + 鎳碳導電粉 | 1 | $2.50 | $2.50 |

---

### Layer 3: 導熱熱流與絕緣清單 (Thermal & Insulation BOM)
| 料號 | 規格與性能 | 尺寸/工藝 | 單機用量 | 單價 (USD) | 小計 (USD) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **TIM-PAD-35** | 導熱矽膠絕緣墊 (Thermal Pad 3.5 W/mK) | 40x25x1.0mm (MOSFET 專用) | 6 | $0.80 | $4.80 |
| **TIM-GEL-50** | 點膠導熱結構膠 (Dispensing Gel 5.0 W/mK) | 20ml (MCU 與電感散熱) | 1 | $6.40 | $6.40 |
| **EMI-SHIELD-01** | 鐵氧體抗干擾屏蔽罩 (Shielding Can) | 洋白銅 (Nickel Silver) | 2 | $2.50 | $5.00 |

---

### Layer 4: 加工、組裝與工裝認證 BOM (Tooling, Assembly & Testing BOM)
| 項目名稱 | 內容與設備投入 | 單位分攤 (10k 量產) | 小計 (USD) |
| :--- | :--- | :--- | :--- |
| **SMT 貼片加工與 AOI/X-Ray 檢查** | 雙面 SMT, 氮氣回流焊, 100% 3D AOI & X-Ray BGA 檢測 | $18.00 / PCS | $18.00 |
| **三防膠塗敷 (Conformal Coating)** | 聚氨酯車規三防膠自動選擇性噴塗 | $4.50 / PCS | $4.50 |
| **氣密防水測試 (Air Leak Testing)** | 負壓氣密檢漏儀 (IP67 等級) | $3.50 / PCS | $3.50 |
| **EOL 綜合電氣與 HIL 自動化校準** | 模擬負載轉矩測試, 諧波陷波校準, PUF 金鑰寫入 | $11.00 / PCS | $11.00 |
| **防靜電泡棉與吸塑周轉盒** | ESD 屏蔽袋 + 客製抗震泡棉 + 瓦楞外箱 | $8.00 / PCS | $8.00 |
