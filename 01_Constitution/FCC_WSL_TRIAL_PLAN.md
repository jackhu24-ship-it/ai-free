# FCC 完全隔離試裝施工許可單（Ubuntu WSL2 專用使用者，待監工核准執行項）

- 狀態：規劃完成，未執行任何安裝動作。統帥裁示：FCC 完全隔離；升級動作需統帥＋小米雙重同意；其餘依小米規劃。
- 釘版證據：release v6.19.72（2026-12-07）；Windows 腳本與 main 版 SHA-256 完全相同（1A3163…0850B7）；Linux 腳本 SHA-256 F3591CDD…AF46（1998 行）；pyproject 要求 Python ==3.14.10、uv >=0.13.7。

## 隔離載具：Ubuntu (WSL2) 專用使用者 fcc-lab

- distro 內目前僅 root 使用者，家目錄有 QNX 工作殘留（ple_work、qnx*），禁止往 root 環境安裝。
- 新增 Linux 使用者 `fcc-lab`，主目錄完全乾淨；試裝全程以該使用者執行，root 與 QNX 資料不觸碰。
- 試裝工作階段採用 Linux-only PATH 並先驗證 `command -v opencode` 與 `claude` 皆為空（已實測預設環境即如此，Windows 的 .exe 不會被 Linux 指令搜尋命中）。
- Guest 內看不到 /mnt/g（G 槽未掛載）；/mnt/c 僅作為腳本傳入的單向橋樑（讀取已審查腳本檔），工作目錄是 `/home/fcc-lab/maker-ws`，不往主機寫入。

## 釘版 patched 腳本協議（執行的是哪份程式）

- 使用本機已審查的 v6.19.72 Linux 腳本副本，在沙盒產出 patched 版：預設僅 `install_claude=1`，其餘 agent（Codex、Pi、OpenCode、Cline、Hermes、DSH、Grok、Muse、Aider、Antigravity）全為 0，並關閉 npm 觸發的 Cline 自動選入；RTK/Headroom 與 Voice 不啟用。
- 以腳本自身 handoff 機制執行（環境變數 FCC_INSTALL_VERSION 與 _FCC_INSTALLER_RELEASE 同時設 v6.19.72），跳過自我分派的遠端重抓，實際執行碼＝patched 本機檔；patch 差異與最終雜湊於執行前再次呈報備查。
- 非互動模式_defaults 陷阱已由 patch 中和：未 patch 的原版在非互動下會預設裝全部 agent，不得直接執行原版。

## 待監工核准的安裝項目（皆在隔離格內的全新安裝，非升級既有元件）

| 項目 | 內容 | 觸碰範圍 |
| :--- | :--- | :--- |
| U-INSTALL-1 | uv 全新安裝於 fcc-lab（官方安裝腳本下載至暫存檔後執行） | 僅 /home/fcc-lab/.local；Windows uv 0.12.5 與 root uv 0.13.13 不動 |
| U-INSTALL-2 | Claude Code CLI 全新安裝於 fcc-lab（Anthropic 官方 Linux 安裝腳本） | 僅 fcc-lab 家目錄；不登入訂閱 |
| U-INSTALL-3 | Ollama Linux 二進位（tarball 解壓至 fcc-lab 本地目錄，手動 serve）；於 guest 內 pull qwen2.5-coder:7b（4.7GB 第二份副本）並建 32K 衍生標籤 | 僅 guest 內；主機 Ollama 與模型庫不動 |
| U-INSTALL-4 | FCC 本體：uv tool install free-claude-code==6.19.72（uv 下載 CPython 3.14.10 與 PyPI 套件至 fcc-lab uv 環境） | 僅 fcc-lab uv 工具區 |

## 明確不執行清單

- Windows 端任何升級（uv 0.12.5、OpenCode 1.19.4 升 v2 一律禁止，雙重同意未給）
- Antigravity CLI、Cline、Codex、Pi、Hermes、DSH、Grok、Muse、Aider 的安裝
- RTK、Headroom、VoiceLocal
- 雲端金鑰輸入（第一階段純本機 Ollama 單後端，Opus 檔位暫與 Sonnet 同走本機）
- Telegram/Discord 遠端觸發、桌面捷徑以外的常駐設定
- 往 G 槽母庫或 Windows 使用者設定寫入任何試裝檔案

## 啟動與驗收（安裝後）

1. Guest 內啟動 fcc-server（僅 guest loopback 8082），以 Admin 管理介面設定本機 Ollama 後端：MODEL_SONNET 指向 ollama/fcc-coder-32k，MODEL 與 MODEL_OPUS 同指本機（第一階段不接雲端）。
2. 於 dummy maker-ws 以 fcc-claude 非互動模式下達小任務（建檔並寫入指定內容），在 guest 內以檔案存在與內容比對檢查；同時以 ollama ps 確認 CONTEXT 32768。
3. 全部證據（log、檔案內容、時間）帶回主機沙盒判讀；正式測試權仍屬雙平台，FCC 內試跑不構成裁決。
4. 試畢停用 fcc-server 與 guest Ollama；保留 fcc-lab 格供複驗，刪除與否由監工決定。

## 已知未決點（試裝時驗證，不預設成功）

- fcc-claude 啟動器是否會要求 Claude 登入（FCC 路由下預期由代理接管，待實測）。
- Admin 介面在 guest 內的可達性（主機瀏覽器經 WSL localhost 轉發時，loopback 檢查可能不通過；屆時僅在 guest 內以 API 設定）。
- 7B 於 guest 內 CPU 推論速度（與主機直跑同級 CPU，預估寫碼任務以十餘秒至分鐘計）。

## 施工進度（2026-12-11，總工程師回填）

- 已完成：fcc-lab 使用者建立；patched 釘版腳本（SHA-256 3F1054…4544D）傳入 guest 並核對一致；DryRun 驗證僅 Claude Code 一項；正式安裝成功——Claude Code 2.1.345、FCC 6.19.72、uv 0.13.14（僅 fcc-lab 內），16 個 fcc 指令就位。
- 進行中：guest 內 Ollama tarball（.tar.zst，v0.40.21）已下載完成並核對官方 digest（cd138f…064d7b，大小 1678084821 一致），以 Python 3.14 內建 compression.zstd 解包至使用者本地目錄（未安裝 apt zstd）；serve 已啟動並跨工作階段存活（0.40.21，僅 guest loopback）。Guest 記憶體上限實測僅約 7.6GiB（WSL 預設約主機一半），7B@32K 載入為待驗證風險。guest 內 pull 7B 超過 900 秒轉背景執行中；若最終失敗，備案為將主機已核准下載的同模型 blobs＋manifest 複製入格（免重下載、不動主機庫）。
- 主機端基線未變：Windows uv 0.12.5、OpenCode 1.19.4、Claude 指令不存在（試後將複驗）。
- 甲案（監工核准）：主機 qwen2.5:3b 五個 blob 已複製入格並逐檔 SHA-256 核對通過（manifest＋config＋4 layers），guest 衍生標籤 fcc-fast-32k 已建立（num_ctx 32768）；FCC server 已以該模型為全部檔位後端重啟（reasoning off、HTTP 逾時 600/300），dummy 任務結果：工具迴路通（檔案真寫出、FCC log 多次 200），首試內容錯誤（抄入行號，exit 0 假通過被檢查方抓到），經一次檢查方回饋修正迭代後產出精確通過（OK32K、spec 雜湊不變）。證據保留於 guest evidence 目錄，guest 服務已停。雲端擴充：監工親自在 NVIDIA 建立帳號並產出 API 金鑰，經主機暫存檔套用至 FCC（apply 成功、provider test ok:true），Sonnet/Opus 檔位 dummy 任務首試精確通過（OK32K、spec 雜湊不變、本機模型未載入）；主機暫存金鑰檔已刪除，guest 服務已停。
