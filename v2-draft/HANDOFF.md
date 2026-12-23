# 主頁第二版草稿（未完成，只是備份）

線上主頁用的是 main 分支，不受這個資料夾影響。這裡的東西不要合併進 main。

概念：整頁的圖都取自同一個世界。種子「PZW152」（數值 -1918877727），地形由 MINERUST 產生，用 Blender 算圖，配色自訂，沒有用遊戲材質。只有六座字母島是後來加的，圖說要寫明這兩點。

| 圖 | 進度 | 預覽 |
|---|---|---|
| 頭圖：六座字母島，淺色主題白天、深色主題夜晚 | 白天構圖和配色定案，只算過草稿。夜晚只有舊版面的草稿 | hero-day、hero-night-old、letters-closeup |
| Lodestar：兩張俯視地圖同時載入 | 底圖算過一次，動畫還沒做 | map-north-up |
| 窗口隐身：同一個畫面從中間切開 | 底圖視角定案，聊天視窗版面（ui/split.html）寫了但還沒看過效果 | split-background |
| MINERUST：把地底洞穴灌成銅像 | 地點、角度、材質定案，只算過草稿 | cave-cast |
| 新 README | 還沒寫 | |

## 重建資料

1. MINERUST 簽出 `a7a851b394bfc50f0e6b3c2199fbbce3f6779254`，套用 `minerust-dump.patch`（只加了匯出地形的指令），用 release 編譯。Linux 需要 libasound2-dev。
2. 匯出地形到 `vol/`（參數依序是種子、起點區塊 X Z、寬、高）：
   - `--dump-volume -1918877727 239 -188 36 22 vol/s10.bin`
   - `--dump-volume -1918877727 236 -202 54 46 vol/big.bin`
   - `--dump-volume -1918877727 222 -207 69 69 vol/disc.bin`
3. Python 3.13，套件見 requirements.txt。腳本都在這個資料夾裡執行，輸出路徑用絕對路徑。

## 定案的參數

- 頭圖場景：`mk.py s10 OUT/s10.npz 40 536 44 327 0 150 ox=62 oz=177 r=9.2 capx=64 gap=21.5 clear=3.9 pw=1.3`
- 頭圖白天：`r3d.py '{"npz":"s10.npz","out":"OUT/a.exr","exr":1,"pct":100,"spp":64,"dist":1000,"fill":0.7,"sun_el":32,"sun_az":300}'`，調色 `{"ev":0.35,"sat":1.0}`
- 頭圖夜晚：草稿用 `"mode":"night","seaglow":0.004`。打算用 light groups 分出每個字母的燈，用 pyoidn 各自降噪再疊加，做成逐字亮燈、只播一次的動畫。
- 俯視地圖：`disc.py` 後用 `{"npz":"disc.npz","exr":1,"w":1104,"h":1104,"pct":100,"spp":40,"pitch":90,"ortho":1104,"dist":900,"sun_el":36,"sun_az":315,"bump":0.15,"gloss":0.35}`，結果要轉 180 度才是北方朝上。
  - disc.py 裡的字母位置還是舊的，要改成和頭圖一樣再重算。
  - 深海有破洞（只匯出到 y=30），合成時補上深海色。
- 窗口隐身底圖：`{"npz":"disc.npz","exr":1,"w":1760,"h":940,"cam":[566,520,77],"at":[352,408,85],"lens":31,"haze":1200,"haze0":150,"sun_az":165,"sun_el":32,"cut":[60,760,100,700],"clouds":1,"cloud_seed":11,"cloud_cov":0.28}`，調色 `{"ev":0.3,"sat":1.0,"bg":"sky0.56"}`。白字標籤放下方水面上，右上的雲太白。
- 洞穴銅像：`cast.py OUT/k1.npz 4304 -2928 74`，再用 `{"npz":"k1.npz","exr":1,"w":1760,"h":1200,"dist":520,"lens":90,"pitch":14,"yaw":-35,"tz":40,"lava":3.2,"fill":0.8,"castmat":"metal"}`，調色 `{"ev":0.35}`

## 還要做

1. 算出頭圖日夜、窗口隐身底圖、洞穴銅像日夜的完整尺寸，存成透明背景 WebP。
2. Lodestar 動畫：視距 32 的 3,725 個區塊是 max(0,|x|-2)² + max(0,|z|-2)² < 32²。Lodestar 5.5 秒載完；原版 11 秒時 3,296 個，停在那裡。中間按等速、由近到遠畫，圖說要註明。數字出自 Lodestar 的 README，不是重新量的。
3. 聊天視窗只留三句：「你不是在直播嗎」「他們看得到這個？」「看不到，只有我們看得到」，最後一句被切線切掉一半。字型是 @fontsource/chocolate-classical-sans 5.3.2（OFL），路徑寫在 ui/split.html。
4. 改寫 README，保留「怎麼驗證」和「做不到」，MINERUST 要附真實遊戲截圖的連結。
5. 檢查深淺色、手機寬度、減少動態效果的設定，再開 PR。
