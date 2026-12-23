<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/header-night.png">
  <img src="assets/header-day.png" width="100%" alt="俯瞰一片方塊世界的海岸，海面上立著用方塊蓋成的巨大字樣 PZW152，後方是草原、湖泊和雪山。">
</picture>

<sub>這片海岸不是畫的，是 [MINERUST](https://github.com/PZW152/MINERUST) 用「PZW152」當種子生成的世界，位置在 X −900、Z 800 附近。海上的字是後來加的。</sub>

我沒有程式設計背景。這裡的程式由 AI 協作寫成，我負責決定要做什麼、實際拿來用、挑毛病。我把這種做法叫**許願編程**。

AI 說做好了不算數。所以下面每個專案都寫清楚兩件事：怎麼驗證的，還有做不到什麼。

## [Lodestar 北辰](https://github.com/PZW152/Lodestar)

讓 Minecraft 26.4 跑得更快、遊戲規則不變的 Fabric 模組。

| 同一台電腦上量測 | 原版 | 裝了 Lodestar |
|---|---|---|
| 從啟動遊戲到進入世界 | 26–30 秒 | **12–14 秒** |
| 伺服器每刻耗時 | 11.6 毫秒 | **7.8 毫秒** |
| 自動存檔造成的停頓 | 356–740 毫秒 | **40–55 毫秒** |

**怎麼驗證：** 驗證模式會把改寫過的演算法和原版逐次比對，最近一次全部一致。<br>
**做不到：** 一般畫面的 FPS 和原版差不多，這方面 Sodium 更快。兩個可以一起裝。

[下載 Lodestar](https://github.com/PZW152/Lodestar/releases/latest)

## [窗口隐身](https://github.com/PZW152/window-hider)

直播、錄影或分享螢幕時，讓你選的視窗只有自己看得到。觀眾看到的是它後面的畫面，不是一塊黑色。

<a href="https://github.com/PZW152/window-hider"><img src="assets/window-hider.png" width="100%" alt="窗口隐身的介面。左邊列出觀眾看得到的程式，右邊列出只有你看得到的程式。"></a>

**怎麼驗證：** 用真實視窗和實際截圖測試核心功能。<br>
**做不到：** OBS 的「遊戲擷取」會繞過保護，請改用「顯示器擷取」。手機翻拍也擋不住。

[下載窗口隐身](https://github.com/PZW152/window-hider/releases/latest)，Windows 用，單一檔案，不用安裝。

## [MINERUST](https://github.com/PZW152/MINERUST)

用純 Rust 和 Vulkan 重寫的 Minecraft 1.7.10，目標是行為和原版完全一樣。

<a href="https://github.com/PZW152/MINERUST"><img src="assets/minerust.jpg" width="100%" alt="MINERUST 的實際遊戲畫面：山坡、樹林和遠處的平原。"></a>

**怎麼驗證：** 執行原版程式，逐位元組比對。8 個種子、每個 1,000 個區塊，地形全部一致。<br>
**做不到：** 還不能多人連線，也沒有現成的下載檔。要自己編譯，並準備自己的 `1.7.10.jar`。

[看還差哪些](https://github.com/PZW152/MINERUST/blob/HEAD/docs/PARITY_TODO.md)

## 也幫別人的專案修過

[obs-bilibili-stream](https://github.com/Zarosmm/obs-bilibili-stream) 是在 OBS 裡開播 Bilibili 的外掛，我有三個修改被合併：

- [網路請求不再卡住 OBS 介面](https://github.com/Zarosmm/obs-bilibili-stream/pull/43)
- [直播分區編號改用不會出錯中斷的解析方式](https://github.com/Zarosmm/obs-bilibili-stream/pull/42)
- [開播失敗時不再跳出空白提示框](https://github.com/Zarosmm/obs-bilibili-stream/pull/39)

---

遇到問題，或有想許的願，到對應的專案開 Issue 就好。
