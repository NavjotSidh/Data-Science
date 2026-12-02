import sys
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, precision_score, recall_score,
                             f1_score, confusion_matrix)

CSV_PATH = sys.argv[1] if len(sys.argv) > 1 else "dataset.csv"

# 1. LOAD
df = pd.read_csv(CSV_PATH)
df.columns = df.columns.str.strip()          # remove stray spaces/tabs in names
print("Shape:", df.shape)
print(df["Target"].value_counts())

# 2. CLEAN MISSING DATA
print("\nMissing values:", df.isnull().sum().sum())
df = df.drop_duplicates()
for col in df.columns:
    if df[col].isnull().any():
        if df[col].dtype == "object":
            df[col] = df[col].fillna(df[col].mode()[0])   # text -> most common
        else:
            df[col] = df[col].fillna(df[col].median())    # numbers -> median

# 3. EDA (plots)
sns.countplot(x="Target", data=df)
plt.title("Student outcomes"); plt.savefig("plot1_target.png"); plt.close()

# 4. ENCODING
# Target: Dropout = 1, everyone else = 0  (binary problem)
df["Target"] = (df["Target"] == "Dropout").astype(int)
# Code-numbers like Course / Marital status are categories, not quantities
cat_cols = [c for c in ["Marital status", "Course"] if c in df.columns]
df = pd.get_dummies(df, columns=cat_cols, drop_first=True, dtype=int)

sns.heatmap(df.corr()[["Target"]].sort_values("Target").tail(11).head(10),
            annot=True, cmap="coolwarm")
plt.title("Top features linked to dropout")
plt.tight_layout(); plt.savefig("plot2_correlation.png"); plt.close()

# 5. SPLIT + SCALE
X = df.drop("Target", axis=1)
y = df["Target"]
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y)
scaler = StandardScaler()
X_train = scaler.fit_transform(X_train)      # learn from train only
X_test = scaler.transform(X_test)

# 6. TRAIN LOGISTIC REGRESSION
model = LogisticRegression(max_iter=1000)
model.fit(X_train, y_train)

# 7. EVALUATE
pred = model.predict(X_test)
print("\n===== TEST RESULTS =====")
print(f"Accuracy : {accuracy_score(y_test, pred):.3f}")
print(f"Precision: {precision_score(y_test, pred):.3f}")
print(f"Recall   : {recall_score(y_test, pred):.3f}")
print(f"F1-score : {f1_score(y_test, pred):.3f}")

cm = confusion_matrix(y_test, pred)
sns.heatmap(cm, annot=True, fmt="d", cmap="Blues",
            xticklabels=["Stay", "Dropout"], yticklabels=["Stay", "Dropout"])
plt.xlabel("Predicted"); plt.ylabel("Actual"); plt.title("Confusion matrix")
plt.savefig("plot3_confusion.png"); plt.close()