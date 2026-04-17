import pandas as pd
from sklearn.ensemble import IsolationForest
import pickle
import os

MODEL_PATH="models/anomaly_model.pkl"

def train_model(df):
    model=IsolationForest(contamination=0.1)
    model.fit(df[["hour","day"]])

    with open(MODEL_PATH,"wb") as f:
        pickle.dump(model,f)

    return model

def load_model():
    if os.path.exists(MODEL_PATH):
        with open(MODEL_PATH,"rb") as f:
            return pickle.load(f)
    return None

def detect():
    try:
        df=pd.read_csv("data/attendance.csv",
                       names=["name","time","hour","day"])
    except:
        return pd.DataFrame()

    if df.empty:
        return df

    model=load_model()
    if model is None:
        model=train_model(df)

    df["anomaly"]=model.predict(df[["hour","day"]])

    return df[df["anomaly"]==-1]