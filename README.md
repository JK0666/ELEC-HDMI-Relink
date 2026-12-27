# ELEC HDMI Relink

**v1.0.2 Beta · Intel LibreELEC**

檢查 Intel LibreELEC 在 HDMI 重新握手後持續黑屏的問題。播放期間會略過切換。

[介紹 · Overview](https://jk0666.github.io/repository.jk0666/ELEC-HDMI-Relink.html) · [插件庫 · Add-ons](https://jk0666.github.io/repository.jk0666/)

## 下載 · Download

**[ELEC HDMI Relink ↓](https://github.com/JK0666/ELEC-HDMI-Relink/releases/download/v1.0.2/service.elec.hdmirelink-1.0.2-Intel-LE.zip)** · [版本說明 · Release notes](https://github.com/JK0666/ELEC-HDMI-Relink/releases/tag/v1.0.2)

**公開測試版** · NUC11 Hades 僅通過只讀檢查，實際黑屏恢復仍待驗證。  
**Beta** · Only read-only checks have passed on NUC11 Hades. Recovery remains unverified.

## 使用指南 · Setup

<details open>
<summary><strong>繁體中文</strong></summary>

插件在待機喚醒、重新連接螢幕和退出播放後檢查輸出，並監察持續的 DRM 顯示錯誤。即使檢測通過，亦無法確認電視或投影機有否顯示畫面。

### 安裝及檢查


1. 從 [GitHub Releases](https://github.com/JK0666/ELEC-HDMI-Relink/releases/tag/v1.0.2) 下載 `service.elec.hdmirelink-1.0.2-Intel-LE.zip`。請選用此附件，GitHub 自動產生的 Source code ZIP 無法直接安裝。
2. 在 Kodi 選擇「附加元件 → 從 ZIP 檔案安裝」，選取下載的插件。已有插件版可使用同一 ID 更新。若偵測到舊版 NUC11 睡眠腳本，插件會停止切換，避免重複觸發。
3. 停止播放，執行「ELEC HDMI Relink → 兼容性檢查」。此選項只讀取狀態。自動恢復預設開啟，可在設定中關閉。
4. 如需手動重新握手，請先確認主機處於閒置狀態。切換時畫面會短暫變黑。

### 適用條件

- LibreELEC、Intel 顯示卡、單一已連接 HDMI 螢幕。按接口能力檢查，不限制 CPU 型號。
- Kodi 使用 DESKTOP，桌面為 3840×2160 或 1920×1080、60 Hz，並提供同解像度的 24 Hz 模式。
- 需要可讀取的 DRM 狀態、EDID、相容的核心 HDMI 模式紀錄、本機 Kodi JSON-RPC、Python 3、journalctl 和 kodi-send。
- 1080p、多個不同編號的 Intel 接口僅通過模擬測試。多螢幕、其他顯示卡或無法確認兼容性時不執行切換。

### 恢復方式

持續異常時，插件嘗試切換至同解像度的 24 Hz，再返回原有桌面，核對模式紀錄和輸出狀態。預設等候 6 秒，冷卻 90 秒。重試預設關閉，可選最多重試一次。診斷日誌可在 Kodi 日誌中搜尋 `ELEC-Relink`。

</details>

<details>
<summary><strong>简体中文</strong></summary>

唤醒、重新连接屏幕或退出播放后，插件会检查 HDMI 输出并监测持续的 DRM 错误。播放中跳过切换。NUC11 Hades 仅通过只读检查，实际黑屏恢复仍待验证。软件无法确定电视或投影机是否显示画面。

1. 下载上方插件附件。GitHub 自动生成的源码包不能直接安装。在 Kodi 选择「从 ZIP 文件安装」，已有版本可用相同 ID 更新。
2. 停止播放后执行「兼容性检查」，此操作只读取状态。自动恢复默认开启，可在设置中关闭。检测到旧版 NUC11 睡眠脚本时会停止切换。
3. 仅在主机空闲时手动重新握手，切换期间会短暂黑屏。

### 适用条件

- LibreELEC、Intel 显卡、单个已连接的 HDMI 显示器。按接口能力判断，不限制 CPU 型号。
- Kodi 使用 DESKTOP，桌面为 3840×2160 或 1920×1080、60 Hz，并支持相同分辨率的 24 Hz 模式。
- 需可读取 DRM 状态、EDID、兼容的内核 HDMI 模式日志，以及本机 Kodi JSON-RPC、Python 3、journalctl 和 kodi-send。
- 1080p 和不同编号的 Intel 接口仅经过模拟测试。多屏、其他显卡或无法确认兼容性时不会切换。

### 恢复方式

持续异常时尝试切换到相同分辨率的 24 Hz 再返回桌面，核对模式日志及输出。默认等待 6 秒，冷却 90 秒。默认不重试，最多可选重试一次。在 Kodi 日志中搜索 `ELEC-Relink`。

</details>

<details>
<summary><strong>English</strong></summary>

The add-on checks HDMI output after resume, display reconnection and playback exit. It watches for persistent DRM errors and skips switching during playback. Software cannot verify the actual picture on your TV or projector.

1. Download the release asset above. GitHub’s automatic source archives cannot be installed directly. Choose **Install from zip file** in Kodi. Existing installations can update under the same ID.
2. Stop playback and run the read-only compatibility check. Automatic recovery is on by default and can be disabled in settings. The legacy NUC11 sleep script blocks switching to avoid duplicate triggers.
3. Only run a manual handshake while idle. Expect a brief black screen.

### Requirements

- LibreELEC, Intel graphics and a single connected HDMI display. The check uses connector capabilities, without restricting CPU models.
- Kodi DESKTOP at 3840×2160 or 1920×1080, 60 Hz, with 24 Hz available at the same resolution.
- Readable DRM state and EDID, compatible kernel HDMI mode logs, local Kodi JSON-RPC, Python 3, journalctl and kodi-send.
- Only simulations cover 1080p and alternative Intel connector numbers. Multiple displays, other GPUs or uncertain compatibility prevent switching.

### Recovery

For persistent errors, the add-on tries 24 Hz at the same resolution, restores the desktop and checks mode logs and output. The default delay is 6 seconds with a 90-second cooldown. One optional retry is available, disabled by default. Search the Kodi log for `ELEC-Relink`.

</details>

<details>
<summary><strong>安裝包校驗 · SHA-256</strong></summary>

```
e8d64f15e55b50d67b4ad85d387e62ca71750ec85e3978d25e4f4cd1d348e5d7
```

</details>

---

[返回插件庫 · All add-ons](https://jk0666.github.io/repository.jk0666/) · [專案首頁 · Profile](https://jk0666.github.io/repository.jk0666/Profile.html)

Maintained by **JK0666**
