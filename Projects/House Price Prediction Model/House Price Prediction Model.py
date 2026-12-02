import sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
import joblib

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

CSV_PATH = sys.argv[1] if len(sys.argv) > 1 else "Housing.csv"

# 1. LOAD + INSPECT

df = pd.read_csv(r"C:\NAVJOT\PYCHARM\PYTHON\Data Science\Projects\House Price Prediction Model\Housing.csv")
print("Shape:", df.shape)
print(df.head())
print("\nInfo:"); df.info()
print("\nMissing values:\n", df.isnull().sum())
print("\nDuplicates:", df.duplicated().sum())

# 2. DATA CLEANING

df = df.drop_duplicates().copy()

# Fill missing values (numeric -> median, categorical -> mode)
for col in df.columns:
    if df[col].isnull().any():
        if df[col].dtype == "object":
            df[col] = df[col].fillna(df[col].mode()[0])
        else:
            df[col] = df[col].fillna(df[col].median())

# Outlier removal on price & area using the IQR rule
def remove_outliers_iqr(data, col):
    q1, q3 = data[col].quantile([0.25, 0.75])
    iqr = q3 - q1
    return data[(data[col] >= q1 - 1.5 * iqr) & (data[col] <= q3 + 1.5 * iqr)]

before = len(df)
for col in ["price", "area"]:
    df = remove_outliers_iqr(df, col)
print(f"\nOutlier removal: {before} -> {len(df)} rows")


# 3. EXPLORATORY DATA ANALYSIS (visualizations)

sns.set_theme(style="whitegrid")

fig, ax = plt.subplots(1, 2, figsize=(12, 4))
sns.histplot(df["price"], kde=True, ax=ax[0]); ax[0].set_title("Price distribution")
sns.scatterplot(x="area", y="price", data=df, ax=ax[1]); ax[1].set_title("Area vs Price")
plt.tight_layout(); plt.savefig("plot1_price_area.png", dpi=120); plt.close()

# 4. PREPROCESSING / FEATURE ENGINEERING

binary_cols = ["mainroad", "guestroom", "basement",
               "hotwaterheating", "airconditioning", "prefarea"]
for col in binary_cols:
    df[col] = df[col].str.strip().str.lower().map({"yes": 1, "no": 0})

# One-hot encode furnishingstatus (drop_first avoids the dummy-variable trap)
df = pd.get_dummies(df, columns=["furnishingstatus"], drop_first=True, dtype=int)

# Feature engineering: total rooms-type feature
df["total_rooms"] = df["bedrooms"] + df["bathrooms"]

plt.figure(figsize=(11, 8))
sns.heatmap(df.corr(), annot=True, fmt=".2f", cmap="coolwarm", annot_kws={"size": 7})
plt.title("Correlation heatmap")
plt.tight_layout(); plt.savefig("plot2_correlation.png", dpi=120); plt.close()

# 5. TRAIN / TEST SPLIT  +  SCALING
X = df.drop("price", axis=1)
y = df["price"]
feature_names = list(X.columns)

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42)

# Fit scaler on TRAIN only (avoids data leakage), then transform both
scaler = StandardScaler()
X_train_s = scaler.fit_transform(X_train)
X_test_s = scaler.transform(X_test)

# 6. TRAIN LINEAR REGRESSION
model = LinearRegression()
model.fit(X_train_s, y_train)

# 7. EVALUATE
y_pred = model.predict(X_test_s)
mae = mean_absolute_error(y_test, y_pred)
rmse = np.sqrt(mean_squared_error(y_test, y_pred))
r2 = r2_score(y_test, y_pred)
print("\n===== TEST RESULTS =====")
print(f"MAE  : {mae:,.0f}")
print(f"RMSE : {rmse:,.0f}")
print(f"R2   : {r2:.3f}")
print(f"Train R2: {model.score(X_train_s, y_train):.3f}")

# 8. RESULT VISUALIZATIONS
fig, ax = plt.subplots(1, 2, figsize=(12, 5))
ax[0].scatter(y_test, y_pred, alpha=0.7)
lims = [min(y_test.min(), y_pred.min()), max(y_test.max(), y_pred.max())]
ax[0].plot(lims, lims, "r--"); ax[0].set_xlabel("Actual"); ax[0].set_ylabel("Predicted")
ax[0].set_title("Actual vs Predicted")
residuals = y_test - y_pred
sns.histplot(residuals, kde=True, ax=ax[1]); ax[1].set_title("Residuals distribution")
plt.tight_layout(); plt.savefig("plot3_actual_vs_pred.png", dpi=120); plt.close()

coef = pd.Series(model.coef_, index=feature_names).sort_values()
plt.figure(figsize=(8, 6))
coef.plot(kind="barh"); plt.title("Feature importance (standardized coefficients)")
plt.tight_layout(); plt.savefig("plot4_coefficients.png", dpi=120); plt.close()
print("\nStandardized coefficients:\n", coef.sort_values(ascending=False))

# # 9. SAVE MODEL (used later by the web app)
# joblib.dump({"model": model, "scaler": scaler, "features": feature_names},
#             "house_model.joblib")
# print("\nSaved house_model.joblib and 4 plots.")