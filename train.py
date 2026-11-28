from __future__ import annotations

import json
from pathlib import Path

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier

# 1. Lectura del dataset
df = pd.read_excel("DataSet1.xlsx")

# 2. Definición de columnas
NUMERIC = ["edad", "imc", "glucosa_mg_dl", "presion_sistolica", "colesterol_mg_dl", "horas_sueno"]
BINARY = []
CATEGORICAL = ["nivel_actividad", "antecedentes_familiares", "fumador"]

FEATURES = NUMERIC + BINARY + CATEGORICAL
TARGET = "riesgo_diabetes"


def build_preprocessor() -> ColumnTransformer:
    numeric_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
    ])
    categorical_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("onehot", OneHotEncoder(handle_unknown="ignore")),
    ])
    return ColumnTransformer([
        ("numeric", numeric_pipeline, NUMERIC),
        ("binary", "passthrough", BINARY),
        ("categorical", categorical_pipeline, CATEGORICAL),
    ])


# 3. Diccionario con los 5 modelos a evaluar
models = {
    "KNN": KNeighborsClassifier(n_neighbors=5),
    "Logistic_Regression": LogisticRegression(max_iter=1000, class_weight="balanced", random_state=42),
    "Decision_Tree": DecisionTreeClassifier(max_depth=6, class_weight="balanced", random_state=42),
    "Random_Forest": RandomForestClassifier(
        n_estimators=300, min_samples_leaf=3, class_weight="balanced", random_state=42, n_jobs=-1
    ),
    "SVM": SVC(probability=True, class_weight="balanced", random_state=42),
}

# 4. Separación de datos
X, y = df[FEATURES], df[TARGET]
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.20, stratify=y, random_state=42
)

# 5. Entrenamiento y evaluación de todos los modelos
results = {}
best_model_name = None
best_pipeline = None
best_score = -1.0

for name, clf in models.items():
    pipeline = Pipeline([
        ("preprocess", build_preprocessor()),
        ("model", clf),
    ])
    pipeline.fit(X_train, y_train)
    
    pred = pipeline.predict(X_test)
    prob = pipeline.predict_proba(X_test)[:, 1]
    
    metrics = {
        "accuracy": round(float(accuracy_score(y_test, pred)), 4),
        "precision": round(float(precision_score(y_test, pred, zero_division=0)), 4),
        "recall": round(float(recall_score(y_test, pred, zero_division=0)), 4),
        "f1": round(float(f1_score(y_test, pred, zero_division=0)), 4),
        "roc_auc": round(float(roc_auc_score(y_test, prob)), 4),
    }
    results[name] = metrics
    
    # Seleccionar el mejor modelo basado en F1-Score (ideal para riesgo médico)
    if metrics["f1"] > best_score:
        best_score = metrics["f1"]
        best_model_name = name
        best_pipeline = pipeline

# 6. Guardar la comparativa y únicamente el mejor modelo
summary = {
    "best_model": best_model_name,
    "train_rows": int(len(X_train)),
    "test_rows": int(len(X_test)),
    "comparison": results,
}

model_path = "models/best_model.joblib"
metrics_path = "reports/metrics_comparison.json"

Path(model_path).parent.mkdir(parents=True, exist_ok=True)
Path(metrics_path).parent.mkdir(parents=True, exist_ok=True)

joblib.dump(best_pipeline, model_path)
Path(metrics_path).write_text(json.dumps(summary, indent=2), encoding="utf-8")

print(json.dumps(summary, indent=2))