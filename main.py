import joblib
import pandas as pd
import numpy as np
from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session

# ==========================================
# 1. 資料庫設定 (SQLite 排行榜)
# ==========================================
SQLALCHEMY_DATABASE_URL = "sqlite:///./taipei_rent.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class PlayerScore(Base):
    __tablename__ = "leaderboard"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    character = Column(String)
    score = Column(Integer, index=True)
    is_vip = Column(Boolean, default=False) 

Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ==========================================
# 2. 啟動唯一的 FastAPI 應用程式與 CORS
# ==========================================
app = FastAPI(title="Taipei Rent Lab 全端系統 API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["*"],  
    allow_headers=["*"],  
)

# ==========================================
# 3. 載入機器學習模型 (雙引擎智慧切換)
# ==========================================
try:
    # 【本機端】優先嘗試載入 148MB 的精準大模型
    model = joblib.load('rent_rf_model.pkl')
    model_columns = joblib.load('model_columns.pkl')
    print("✅ [本機端] 148MB 隨機森林大模型載入成功！")
except Exception:
    try:
        # 【雲端端】如果找不到大模型，就載入我們剛蒸餾出來的 <50KB 輕量版模型
        model = joblib.load('rent_lite_model.pkl')
        model_columns = joblib.load('model_columns.pkl')
        print("✅ [雲端端] 輕量版備用模型 rent_lite_model 載入成功！")
    except Exception as e:
        print(f"⚠️ 所有模型皆載入失敗: {e}")
        model = None

# ==========================================
# 4. Pydantic 接收格式定義 (前端傳來的資料長相)
# ==========================================
class ScoreCreate(BaseModel):
    name: str
    character: str
    score: int

class RentInput(BaseModel):
    area_ping: float      
    age_years: float      
    floor: float          
    district: str         

# ==========================================
# 5. API 端點 (Endpoints) 整合
# ==========================================

# 測試用端點
@app.get("/")
def read_root():
    return {"message": "歡迎來到 Taipei Rent Lab！伺服器與資料庫運作正常。"}


# --- [模組 A] 生存遊戲排行榜 API ---

@app.post("/submit_score")
def submit_score(data: ScoreCreate, db: Session = Depends(get_db)):
    vip_status = data.score >= 10000 
    
    new_score = PlayerScore(
        name=data.name, 
        character=data.character, 
        score=data.score, 
        is_vip=vip_status
    )
    db.add(new_score)
    db.commit()
    
    return {"message": "分數已成功記錄！", "is_vip": vip_status}

@app.get("/leaderboard")
def get_leaderboard(db: Session = Depends(get_db)):
    scores = db.query(PlayerScore).order_by(PlayerScore.score.desc()).limit(5).all()
    return scores


# --- [模組 B] 房租預測引擎 API ---

@app.post("/predict")
def predict_rent(data: RentInput):
    if model is None:
        return {"error": "伺服器未成功載入 .pkl 模型檔案"}

    # 將使用者的輸入轉換為 Dictionary
    input_dict = {
        '建物面積_坪': data.area_ping,
        '屋齡_年': data.age_years,
        '所在樓層': data.floor
    }
    
    # 處理行政區的 One-Hot Encoding
    target_district_col = f'行政區_{data.district}'
    final_input = {col: 0 for col in model_columns}
    
    # 填入使用者輸入的數值
    final_input['建物面積_坪'] = input_dict['建物面積_坪']
    final_input['屋齡_年'] = input_dict['屋齡_年']
    final_input['所在樓層'] = input_dict['所在樓層']
    
    if target_district_col in final_input:
        final_input[target_district_col] = 1
        
    input_df = pd.DataFrame([final_input])[model_columns]
    predicted_rent = model.predict(input_df)[0]
    unit_price = predicted_rent / data.area_ping
    
    return {
        "預測總租金": int(predicted_rent),
        "預測單坪租金": int(unit_price)
    }