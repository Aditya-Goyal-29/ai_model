import pandas as pd
from sklearn.linear_model import LinearRegression

def predict():
    try:
        df=pd.read_csv("data/attendance.csv",
                       names=["name","time","hour","day"])
    except:
        return None

    if df.empty:
        return None

    df["idx"]=range(len(df))

    X=df[["idx"]]
    y=df["hour"]

    model=LinearRegression()
    model.fit(X,y)

    return model.predict([[len(df)+5]])[0]