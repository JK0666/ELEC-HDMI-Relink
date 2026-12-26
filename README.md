# ELEC HDMI Relink

改善 Intel 顯示的 LibreELEC 在 HDMI 重新握手後持續黑屏的問題。插件會在待機喚醒、螢幕重新連接和退出播放後檢查輸出，並監察持續的 DRM 顯示錯誤。播放中會跳過切換，毋須重啟 Kodi 或主機。

**1.0.2 為公開測試版。** NUC11 Hades 已通過只讀接口檢查，未實測黑屏恢復。其他機型請自行執行兼容性檢查。即使檢測通過，軟件亦無法確認電視或投影機是否實際顯示畫面。

## 安裝及檢查

1. 從 [GitHub Releases](https://github.com/JK0666/ELEC-HDMI-Relink/releases/tag/v1.0.2) 下載 `service.elec.hdmirelink-1.0.2-Intel-LE.zip`。請選用此附件，GitHub 自動產生的 Source code ZIP 無法直接安裝。
2. 在 Kodi 選擇「附加元件 → 從 ZIP 檔案安裝」，選取下載的插件。已有插件版可使用同一 ID 更新。若偵測到舊版 NUC11 睡眠腳本，插件會停止切換，避免重複觸發。
3. 停止播放，執行「ELEC HDMI Relink → 兼容性檢查」。此選項只讀取狀態。自動恢復預設開啟，可在設定中關閉。
4. 如需手動重新握手，請先確認主機處於閒置狀態。切換時畫面會短暫變黑。

## 適用條件

- LibreELEC、Intel 顯示卡、單一已連接 HDMI 螢幕。按接口能力檢查，不限制 CPU 型號。
- Kodi 使用 DESKTOP，桌面為 3840×2160 或 1920×1080、60 Hz，並提供同解像度的 24 Hz 模式。
- 需要可讀取的 DRM 狀態、EDID、相容的核心 HDMI 模式紀錄、本機 Kodi JSON-RPC、Python 3、journalctl 和 kodi-send。
- 1080p、多個不同編號的 Intel 接口僅通過模擬測試。多螢幕、其他顯示卡或無法確認兼容性時不執行切換。

## 恢復方式

持續異常時，插件嘗試切換至同解像度的 24 Hz，再返回原有桌面，核對模式紀錄和輸出狀態。預設等候 6 秒，冷卻 90 秒。重試預設關閉，可選最多重試一次。診斷日誌可在 Kodi 日誌中搜尋 `ELEC-Relink`。

[1.0.2 安裝包](https://github.com/JK0666/ELEC-HDMI-Relink/releases/download/v1.0.2/service.elec.hdmirelink-1.0.2-Intel-LE.zip) SHA-256

```
e8d64f15e55b50d67b4ad85d387e62ca71750ec85e3978d25e4f4cd1d348e5d7
```
