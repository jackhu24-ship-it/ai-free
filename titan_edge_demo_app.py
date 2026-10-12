import streamlit as st
import json
from server import TitanEdgeMCPServer

st.set_page_config(page_title="Titan Edge MCP - 安全驗證台", layout="wide")
st.title("🛡️ Titan Edge MCP Server 實用性驗證台")
st.caption("PHANTOM GRID 邊緣節點防偽與完整性校驗展示")

server = TitanEdgeMCPServer()
col1, col2 = st.columns(2)

with col1:
    st.subheader("📡 邊緣設備遙測數據 (Edge Node)")
    speed = st.slider("車速 (km/h)", 0, 150, 72)
    battery_temp = st.slider("電池溫度 (°C)", 20.0, 80.0, 34.2)
    can_bus_id = st.text_input("CAN Bus 仲裁 ID", "0x18F00400")
    telemetry = {"speed_kmh": speed, "battery_temp": battery_temp, "can_bus_id": can_bus_id}
    st.json(telemetry)

with col2:
    st.subheader("🔒 Titan Edge 安全封包與服務端驗證")
    packet = server.mcp_tool_secure_edge_packet(telemetry)
    tab1, tab2 = st.tabs(["✅ 正常安全傳輸", "🚨 模擬駭客中間人竄改"])
    
    with tab1:
        st.write("封包已透過 HMAC-SHA3-256 簽署與綁定：")
        st.code(json.dumps(packet, indent=2), language="json")
        if st.button("發送至接收端驗證", key="btn_normal"):
            result = server.mcp_tool_verify_and_receive(packet)
            st.success(f"{result['message']} — Node: {result['node_id']}")
            st.json(result.get("received_payload"))
            
    with tab2:
        st.write("模擬攻擊者竄改遙測數據（例如將車速竄改為 999）：")
        tampered = json.loads(json.dumps(packet))
        tampered["payload"]["speed_kmh"] = 999.0
        st.code(json.dumps(tampered, indent=2), language="json")
        if st.button("發送遭竄改封包", key="btn_tamper"):
            result = server.mcp_tool_verify_and_receive(tampered)
            st.error(f"{result['message']}")
            st.warning("防禦機制生效：檢驗出 MAC 不相符，已拒絕接收！")