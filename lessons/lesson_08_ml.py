import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

df = pd.read_csv("data/sales_clean.csv", parse_dates=["date"])

# --- Part A: predict order revenue ---
X = pd.get_dummies(df[["product", "branch", "quantity", "discount_pct"]], drop_first=True)
y = df["revenue"]
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

for name, model in [("Linear Regression", LinearRegression()),
                    ("Random Forest", RandomForestRegressor(n_estimators=200, random_state=42))]:
    model.fit(X_train, y_train)
    pred = model.predict(X_test)
    print(f"{name}: MAE={mean_absolute_error(y_test, pred):,.0f} | R2={r2_score(y_test, pred):.3f}")

imp = pd.Series(model.feature_importances_, index=X.columns).nlargest(5)
print("\nTop drivers of revenue:\n", imp.round(3))

# --- Part B: customer segmentation (RFM + KMeans) ---
snapshot = df["date"].max() + pd.Timedelta(days=1)
rfm = df.groupby("customer_id").agg(
    recency=("date", lambda s: (snapshot - s.max()).days),
    frequency=("order_id", "count"),
    monetary=("revenue", "sum"))

scaled = StandardScaler().fit_transform(rfm)
rfm["cluster"] = KMeans(n_clusters=3, n_init=10, random_state=42).fit_predict(scaled)
print("\nCustomer clusters:\n", rfm.groupby("cluster").agg(
    customers=("monetary", "count"), recency=("recency", "mean"),
    frequency=("frequency", "mean"), monetary=("monetary", "mean")).round(0))

rfm.to_csv("outputs/customer_clusters.csv")
