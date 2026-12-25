# HandRef 3D 手部與服裝參考（`handref-3d`）

專為繪畫創作打造的 3D 手部姿勢與服裝褶皺參考外掛，基於開源專案 [HandRef](https://handref.top/) 深度整合至 MisaRin2 原生 3D 視埠。您可以在作畫過程中隨時擺出手勢、觀察布料在關節與姿態下的自然垂墜，並透過即時懸浮參考小窗或一鍵透明底烘焙輔助起稿與上色。

![HandRef 3D 手部模型與手勢控制](media/hand.png)

## 核心功能

- **手部 3 種體型風格與 16 套手勢預設**：支援單手或雙手同時擺放，提供 **寫實（Realistic）**、**球關節人偶（BJD）** 與 **分面體塊（Planar）** 三種風格，內建放鬆、張開、握拳、指點、剪刀手、OK、按讚、握杯、握筆等 16 套常用手勢預設，並支援關節細調、骨感（Boniness）與多角度機位快捷切換。
- **照片／剪貼簿一鍵識手**：支援從本機照片或剪貼簿截圖辨識手部姿態並自動擬合至 3D 手部模型。
  - 首次使用時可在工作台內**一鍵線上高速下載**開源 MediaPipe `hand_landmarker.task`（Apache-2.0）至本機快取目錄；本外掛封裝本身不內建模型權重以保持體積精簡與授權純淨。
  - 若您在個人非商用情境下需要更強的姿態先驗與手指遮擋排序，亦可手動將 `posePrior.json`、`orderModel.json` 放入宿主指定的外置模型目錄中自動載入。
- **上下裝 6 款服裝布料模擬**：
  - **上裝 3 款**：襯衫（可調男女版型、鬆緊合身度、長／短袖及從領口到下擺逐顆解扣）、繫帶大衣、羽絨服；支援站立、插腰、托舉、伸手、抬臂、扭身等多種上身姿態。
  - **下裝 3 款**：百褶裙（可調裙長、硬挺度、褶皺銳利度）、長裙、長褲；搭配站立、側坐、併膝坐、蹲姿、W 坐、正座等下身姿態，並支援風力大小與風向即時調節及滑鼠直接拖曳拉扯布料。
- **多著色模式與一鍵烘焙**：支援 **體積明暗（Shaded）**、**二分影調（Two-tone）** 與 **線稿（Line art）** 三種檢視模式，可調節光源方向並將目前畫面以**透明背景**一鍵烘焙插入畫布新圖層或匯出為 PNG。
- **即時懸浮參考小窗**：除完整工作台外，還可在畫布上方直接開啟輕量的「手部參考懸浮小窗」或「服裝參考懸浮小窗」，邊畫邊 360° 旋轉觀察、快速切換著色模式、重設視角或一鍵烘焙至畫布。

## 服裝布料模擬效果

![上裝襯衫布料模擬：版型、袖長與逐顆解扣](media/shirt.png)

![下裝百褶裙模擬：裙長、布料硬挺度與風場控制](media/pleated-skirt.png)

## 使用方式

1. 安裝並啟用外掛後，在頂部選單列 **參考 → HandRef 3D 參考** 中選擇：
   - **開啟 3D 手部與服裝工作台**：進入完整 3D 工作台，切換手部／上裝／下裝、擺姿勢、照片識手、調節布料風場並烘焙到畫布。
   - **手部參考懸浮小窗**：在畫布上方開啟即時互動的 3D 手部懸浮卡片。
   - **服裝參考懸浮小窗**：在畫布上方開啟即時互動的 3D 服裝懸浮卡片。
2. 在懸浮小窗或工作台中調整好角度與著色模式後，點擊 **烘焙到畫布** 即可建立透明底參考圖層。

## 開源授權與致謝

- **HandRef 原作**：Copyright © 2026 moayuisuda（[handref.top](https://handref.top/)），原始程式碼採用 **Apache License 2.0** 授權。
- **手部基礎網格（`assets/hand-right.glb`）**：來自 [WebXR Input Profiles](https://github.com/immersive-web/webxr-input-profiles)（Copyright © 2019 Amazon，**MIT** 授權），左手於執行期鏡像產生。
- **下身基礎網格與碰撞資料（`assets/legs.glb`、`assets/legs.json`）**：基於 [MakeHuman](https://github.com/makehumancommunity/makehuman) 社群資產建置（**CC0 1.0** 公眾領域）。
- **下身動作姿態參考**：部分坐姿與跪姿參考了 [CMU Motion Capture Database](https://mocap.cs.cmu.edu/)（*The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217.*）。
- 詳細授權條款與第三方聲明請參閱外掛封裝內的 `LICENSE` 與 `NOTICE` 檔案。
