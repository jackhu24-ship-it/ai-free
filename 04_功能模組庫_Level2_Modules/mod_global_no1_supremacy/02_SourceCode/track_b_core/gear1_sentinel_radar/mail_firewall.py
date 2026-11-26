"""裝備一：通訊防火牆。純本地判斷，不連網、不寄信。"""
import re

NO_REPLY_LOCALS = {"no-reply", "noreply", "do-not-reply", "donotreply",
                   "mailer-daemon", "notifications", "no_reply"}
_ADDR = re.compile(r"^[^@\s<>]+@[^@\s<>]+\.[^@\s<>]+$")

OFFICIAL_CHANNELS = {
    "devpost.com": "在 Devpost 專案頁的留言串回覆，或賽事頁 Contact Hackathon Manager；客服 support@devpost.com",
    "lablab.ai": "登入 lablab.ai 檢查報名狀態，或到官方 Discord 的 help 頻道詢問",
}


def normalize(address: str) -> str:
    a = address.strip()
    m = re.search(r"<([^<>]+)>", a)
    return (m.group(1) if m else a).strip().lower()


def check_recipient(address: str) -> dict:
    """回傳 {blocked, address, reason, advice}。非法地址視為 blocked。"""
    a = normalize(address)
    if not _ADDR.match(a):
        return {"blocked": True, "address": a, "reason": "invalid_address", "advice": "地址格式不正確"}
    local, domain = a.split("@", 1)
    if local in NO_REPLY_LOCALS:
        advice = next((v for k, v in OFFICIAL_CHANNELS.items() if domain.endswith(k)),
                      "此為系統發信地址，請改用官方網頁後台或客服管道")
        return {"blocked": True, "address": a, "reason": "no_reply", "advice": advice}
    return {"blocked": False, "address": a, "reason": "ok", "advice": ""}
