import struct
from pathlib import Path

p = Path(r"../target/release/phantom_core.dll").resolve()
print(f"解析 DLL 檔案: {p}\n")

with open(p, "rb") as f:
    data = f.read()

# 解析 PE 檔案導出表 (無需安裝任何第三方套件)
try:
    e_lfanew = struct.unpack_from("<I", data, 0x3C)[0]
    optional_header_offset = e_lfanew + 24
    magic = struct.unpack_from("<H", data, optional_header_offset)[0]
    export_table_rva_offset = optional_header_offset + (112 if magic == 0x20B else 96)
    export_rva, export_size = struct.unpack_from("<II", data, export_table_rva_offset)

    # 尋找包含 Export Directory 的 Section
    num_sections = struct.unpack_from("<H", data, e_lfanew + 6)[0]
    opt_header_size = struct.unpack_from("<H", data, e_lfanew + 20)[0]
    section_offset = optional_header_offset + opt_header_size

    def rva_to_offset(rva):
        for i in range(num_sections):
            sec = section_offset + i * 40
            v_size, v_addr, r_size, r_offset = struct.unpack_from("<IIII", data, sec + 8)
            if v_addr <= rva < v_addr + max(v_size, r_size):
                return rva - v_addr + r_offset
        return None

    exp_offset = rva_to_offset(export_rva)
    num_names = struct.unpack_from("<I", data, exp_offset + 24)[0]
    names_rva = struct.unpack_from("<I", data, exp_offset + 32)[0]
    names_offset = rva_to_offset(names_rva)

    print("=== [DLL 內部所有真實導出的 C 函數清單] ===")
    exported_functions = []
    for i in range(num_names):
        name_rva = struct.unpack_from("<I", data, names_offset + i * 4)[0]
        str_offset = rva_to_offset(name_rva)
        null_idx = data.find(b"\x00", str_offset)
        func_name = data[str_offset:null_idx].decode("ascii", errors="ignore")
        exported_functions.append(func_name)
        print(f"  ⚡ {func_name}")

    if not exported_functions:
        print("  (未發現任何導出函數，可能是 staticlib 或編譯未加上 #[no_mangle])")

except Exception as e:
    print(f"PE 解析過程出現問題: {e}")