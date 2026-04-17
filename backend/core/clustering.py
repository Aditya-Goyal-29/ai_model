import pandas as pd
from sklearn.cluster import KMeans
import pickle
import os

MODEL_PATH="models/clustering_model.pkl"

def cluster():
    try:
        df=pd.read_csv("data/attendance.csv",
                       names=["name","time","hour","day"])
    except:
        return pd.DataFrame()

    if df.empty:
        return df

    summary=df.groupby("name").size().reset_index(name="count")

    model=KMeans(n_clusters=3,n_init=10)
    summary["group"]=model.fit_predict(summary[["count"]])

    with open(MODEL_PATH,"wb") as f:
        pickle.dump(model,f)

    return summary