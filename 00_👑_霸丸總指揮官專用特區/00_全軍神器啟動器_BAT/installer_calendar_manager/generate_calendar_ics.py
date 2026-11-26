# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Personal Calendar (.ICS) Generator
Generates Google Calendar / Outlook / Apple Calendar recurring events:
1. Every month on the 15th: Mid-Month Installer Scan (月中一鍵安裝資料掃描)
2. Every month on the last day: Month-End Installer Freeze & Audit (月底一鍵安裝封頂結算)
"""
import uuid
import datetime
from pathlib import Path

OUT_DIR = Path(r"G:\我的雲端硬碟\260803_opencode\00_👑_霸丸總指揮官專用特區\01_專用工具bat\installer_calendar_manager")
ICS_PATH = OUT_DIR / "PHANTOM_INSTALLER_MAINTENANCE_CALENDAR.ics"

def generate_ics():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    dt_now = datetime.datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")

    ics_content = f"""BEGIN:VCALENDAR
VERSION:2.0
PRODID:-//PHANToM GRID//Jack Hu Personal Maintenance Schedule//TW
CALSCALE:GREGORIAN
METHOD:PUBLISH
X-WR-CALNAME:PHANToM GRID 一鍵安裝與環境維護行事曆
X-WR-TIMEZONE:Asia/Taipei

BEGIN:VEVENT
UID:{uuid.uuid4()}
DTSTAMP:{dt_now}
DTSTART;TZID=Asia/Taipei:20261115T093000
DTEND;TZID=Asia/Taipei:20261115T100000
RRULE:FREQ=MONTHLY;BYMONTHDAY=15
SUMMARY:【PHANToM GRID】月中一鍵安裝資料更新例行掃描 (Update Scan)
DESCRIPTION:自動巡檢 G:\\我的雲端硬碟\\260803_opencode\\安裝資料\\ 與母庫各 Agents、技能庫是否有新版本資料，確保月中環境版本同步。
LOCATION:PHANToM GRID Command Post
STATUS:CONFIRMED
BEGIN:VALARM
TRIGGER:-PT15M
ACTION:DISPLAY
DESCRIPTION:提醒：執行月中一鍵安裝更新掃描
END:VALARM
END:VEVENT

BEGIN:VEVENT
UID:{uuid.uuid4()}
DTSTAMP:{dt_now}
DTSTART;TZID=Asia/Taipei:20261130T170000
DTEND;TZID=Asia/Taipei:20261130T173000
RRULE:FREQ=MONTHLY;BYMONTHDAY=-1
SUMMARY:【PHANToM GRID】月底一鍵安裝封頂與版本結算巡檢 (Month-End Freeze)
DESCRIPTION:執行月底全軍套件庫存盤查、版本歸檔備份、並確認一鍵安裝.bat 與母庫真身 100% 凍結。
LOCATION:PHANToM GRID Command Post
STATUS:CONFIRMED
BEGIN:VALARM
TRIGGER:-PT30M
ACTION:DISPLAY
DESCRIPTION:提醒：執行月底一鍵安裝封頂結算巡檢
END:VALARM
END:VEVENT

END:VCALENDAR
"""
    ICS_PATH.write_text(ics_content.strip() + "\n", encoding="utf-8")
    print(f"[SUCCESS] Calendar file generated: {ICS_PATH.name}")

if __name__ == "__main__":
    generate_ics()
