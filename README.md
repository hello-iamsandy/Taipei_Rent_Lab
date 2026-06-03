# 🏙️ Taipei Rent Lab | 台北租屋分析與生存系統

> 一個結合 **「AI 機器學習預測」、「GIS 空間資訊視覺化」與「2D 像素生存遊戲」** 的全端互動式數據看板。透過實價登錄數據，揭開台北市租屋市場的真實面貌。

🌍 **Live Demo:** [點擊這裡前往遊玩 (GitHub Pages)](https://hello-iamsandy.github.io/Taipei_Rent_Lab/)

*(註：初次載入預測與排行榜功能時，免費雲端伺服器約需 30 秒喚醒，請耐心稍候)*

---

##  專案說明 (Project Description)

台北居大不易，租屋市場常因資訊不透明導致租客處於弱勢。本專案 **Taipei Rent Lab** 旨在將冰冷的「實價登錄數據」轉化為易於理解、甚至具備娛樂性的互動體驗。

專案包含四大核心模組：

1. **AI 房租預測系統**：輸入坪數、樓層、屋齡與行政區，即時運算合理租金。
2. **單價排行榜**：利用資料視覺化，直觀呈現台北市 12 行政區的租金落差。
3. **空間熱區地圖**：串接開源 GeoJSON 邊界資料，動態渲染租金地勢分佈。
4. **台北生存模擬器 (8-bit Game)**：玩家帶著有限的初始資金挑戰在台北市存活 30 天，並結算繳交房租。結合物理引擎與後端資料庫，設有全球即時排行榜。

---

##  資料說明 (Data Description)

* **租金訓練數據**：
  * **來源**：內政部不動產交易實價登錄資料。
  * **特徵 **：包含 `建物面積_坪`、`屋齡_年`、`所在樓層` 及 `行政區 (One-Hot Encoding)`。
  * **目標 **：月租金總額。


* **地理資訊圖資 (GIS Data)**：
  * **來源**：g0v 台灣開源社群 GeoJSON (`twTown2010.geo.json`)。
  * **應用**：繪製台北市 12 行政區多邊形邊界 (Polygons)，並計算熱區漸層。



---

##  技術說明 (Technical Description)

### Frontend (前端介面與互動)

* **Vanilla HTML/CSS/JS**：不依賴大型框架，純手刻高質感深色主題 與滑動浮現動畫。
* **Chart.js**：渲染具備互動 Tooltip 的數據長條圖。
* **Leaflet.js**：構建 GIS 互動地圖，採用 CartoDB Dark Matter 專業底圖。
* **HTML5 Canvas 遊戲引擎**：自製 2D 物理跳躍引擎與碰撞偵測，結合AI繪製的像素美術素材。

### Backend (後端 API 與資料庫)

* **Python FastAPI**：提供高效能的 RESTful API 服務，處理前端非同步 (`fetch`) 請求。
* **SQLAlchemy & SQLite**：建建關聯式資料庫，儲存並實作「全球 24 小時排行榜」及 VIP 判定邏輯。

### Machine Learning (機器學習模型)

* **核心模型**：`scikit-learn` 隨機森林迴歸模型 (Random Forest Regressor)。
* **架構亮點 - 知識蒸餾 (Knowledge Distillation)**：為解決雲端免費伺服器記憶體不足 (OOM) 且原模型達 148MB 無法上傳的問題，額外訓練了一顆 **<50KB 的輕量版 Ridge 迴歸模型** 去學習大模型的預測分佈，達成雲端「優雅降級 (Graceful Degradation)」的完美備案。

---

##  專案結構 (Project Structure)

```text
Taipei_Rent_Lab/
│
├── Frontend (前端相關)
│   ├── index.html               # 前端主程式（UI、地圖、圖表、遊戲引擎）
│   ├── bg.png                   # 遊戲素材：街道場景背景圖
│   └── char1.png ~ char6.png    # 遊戲素材：玩家角色像素圖
│
├── Backend & Database (後端與資料庫)
│   ├── main.py                  # FastAPI 伺服器、路由與資料庫邏輯
│   └── taipei_rent.db           # SQLite 本地資料庫 (記錄玩家分數)
│
├── Machine Learning (機器學習)
│   ├── rent_rf_model.pkl        # [Local] 原版 148MB 隨機森林模型 (Git Ignore)
│   ├── rent_lite_model.pkl      # [Cloud] 知識蒸餾後 50KB 的輕量備用模型
│   └── model_columns.pkl        # 模型訓練特徵欄位對應表
│
└── Configuration (部署設定)
    └── requirements.txt         # 雲端伺服器 Python 套件依賴清單

```

---

##  亮點工程技術 (Engineering Highlights)

1. **雙引擎智慧切換**：後端載入模型時使用 `try...except` 機制，若偵測在雲端環境，自動切換至輕量版備用模型，兼顧預測精準度與伺服器效能。
2. **多重 CDN 圖資備援**：解決開源圖資伺服器不穩定或被 CORS 阻擋的問題。前端設定了 3 條 GeoJSON 備用網址 (jsDelivr -> GitHub Raw)，若全數失效，系統會觸發終極備案，動態計算行政區經緯度並改繪製「漸層圓點標記 (CircleMarkers)」，確保系統 100% 可用性。

---

##  本地運行教學 (Local Setup)

1. 複製此專案到本地：

```bash
git clone https://github.com/hello-iamsandy/Taipei_Rent_Lab.git

cd Taipei_Rent_Lab

```

2. 安裝後端所需套件：

```bash
pip install -r requirements.txt

```

3. 啟動 FastAPI 後端伺服器：

```bash
uvicorn main:app --reload

```

*(伺服器將運行於 `http://127.0.0.1:8000`)*

4. 開啟前端網頁：
直接在瀏覽器中雙擊開啟 `index.html` 即可開始體驗！
