from __future__ import annotations

from pathlib import Path

import joblib
import pandas as pd
from imblearn.over_sampling import SMOTE
from imblearn.pipeline import Pipeline
from sklearn.base import clone
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier

ROOT = Path(__file__).resolve().parent
DATASET_PATH = ROOT / "DataSet1.xlsx"
RESULTS_PATH = ROOT / "resultados_metricas.md"
MODEL_PATH = ROOT / "models" / "diabetes_model.joblib"

NUMERIC = ["edad", "imc", "glucosa_mg_dl", "presion_sistolica", "colesterol_mg_dl", "horas_sueno"]
BINARY: list[str] = []
CATEGORICAL = ["nivel_actividad", "antecedentes_familiares", "fumador"]
FEATURES = NUMERIC + BINARY + CATEGORICAL
TARGET = "riesgo_diabetes"


def build_preprocessor() -> ColumnTransformer:
    numeric_pipeline = Pipeline(steps=[
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
    ])
    categorical_pipeline = Pipeline(steps=[
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("onehot", OneHotEncoder(handle_unknown="ignore")),
    ])
    return ColumnTransformer(transformers=[
        ("numeric", numeric_pipeline, NUMERIC),
        ("binary", "passthrough", BINARY),
        ("categorical", categorical_pipeline, CATEGORICAL),
    ])


MODELS = {
    "Regresión Logística": LogisticRegression(max_iter=1000, random_state=42),
    "Random Forest": RandomForestClassifier(
        n_estimators=300, min_samples_leaf=3, random_state=42, n_jobs=-1
    ),
    "SVM": SVC(probability=True, random_state=42),
    "KNN": KNeighborsClassifier(n_neighbors=5),
    "Árbol de decisión": DecisionTreeClassifier(max_depth=6, random_state=42),
}
TREATMENTS = ("Ninguno", "SMOTE")


def main() -> None:
    df = pd.read_excel(DATASET_PATH)
    required_columns = FEATURES + [TARGET]
    missing_columns = sorted(set(required_columns) - set(df.columns))
    if missing_columns:
        raise ValueError(f"Faltan columnas requeridas en {DATASET_PATH.name}: {missing_columns}")
    if df[TARGET].isna().any() or not set(df[TARGET].unique()).issubset({0, 1}):
        raise ValueError(f"{TARGET} debe contener únicamente valores 0 y 1, sin datos faltantes.")

    X, y = df[FEATURES], df[TARGET]
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, stratify=y, random_state=42
    )

    evaluated: list[dict] = []
    candidates: list[tuple[tuple[float, float, float], dict, Pipeline]] = []
    for model_name, classifier in MODELS.items():
        for treatment in TREATMENTS:
            sampler = SMOTE(random_state=42) if treatment == "SMOTE" else "passthrough"
            pipeline = Pipeline(steps=[
                ("preprocess", build_preprocessor()),
                ("sampler", sampler),
                ("model", clone(classifier)),
            ])
            pipeline.fit(X_train, y_train)

            predictions = pipeline.predict(X_test)
            probabilities = pipeline.predict_proba(X_test)[:, 1]
            matrix = confusion_matrix(y_test, predictions, labels=[0, 1])
            metrics = {
                "model": model_name,
                "treatment": treatment,
                "accuracy": float(accuracy_score(y_test, predictions)),
                "precision": float(precision_score(y_test, predictions, zero_division=0)),
                "recall": float(recall_score(y_test, predictions, zero_division=0)),
                "f1": float(f1_score(y_test, predictions, zero_division=0)),
                "roc_auc": float(roc_auc_score(y_test, probabilities)),
                "pr_auc": float(average_precision_score(y_test, probabilities)),
                "confusion_matrix": matrix.tolist(),
            }
            evaluated.append(metrics)
            ranking = (metrics["recall"], metrics["pr_auc"], metrics["f1"])
            candidates.append((ranking, metrics, pipeline))

    _, best_metrics, best_pipeline = max(candidates, key=lambda candidate: candidate[0])
    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(best_pipeline, MODEL_PATH)

    headers = [
        "Modelo", "Tratamiento", "Accuracy", "Precision", "Recall", "F1-Score", "ROC-AUC", "PR-AUC"
    ]
    lines = [
        "# Resultados de evaluación",
        "",
        f"División estratificada: 80% entrenamiento ({len(X_train)} filas) y "
        f"20% prueba ({len(X_test)} filas), `random_state=42`.",
        "",
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(["---"] * len(headers)) + " |",
    ]
    for item in evaluated:
        lines.append(
            f"| {item['model']} | {item['treatment']} | {item['accuracy']:.4f} | "
            f"{item['precision']:.4f} | {item['recall']:.4f} | {item['f1']:.4f} | "
            f"{item['roc_auc']:.4f} | {item['pr_auc']:.4f} |"
        )

    lines.extend(["", "## Matrices de confusión", "", "Filas: clase real (0, 1); columnas: predicción (0, 1).", ""])
    for item in evaluated:
        matrix = item["confusion_matrix"]
        lines.extend([
            f"### {item['model']} — {item['treatment']}",
            "",
            "| Real \\ Predicción | 0 | 1 |",
            "| --- | ---: | ---: |",
            f"| 0 | {matrix[0][0]} | {matrix[0][1]} |",
            f"| 1 | {matrix[1][0]} | {matrix[1][1]} |",
            "",
        ])
    lines.extend([
        "## Modelo seleccionado",
        "",
        f"**{best_metrics['model']} — {best_metrics['treatment']}**. "
        "Selección priorizando Recall, seguido de PR-AUC y F1-Score.",
        f"El pipeline completo se guardó en `{MODEL_PATH.relative_to(ROOT).as_posix()}`.",
        "",
    ])
    report = "\n".join(lines)
    RESULTS_PATH.write_text(report, encoding="utf-8")
    print(report)
    print(f"\nModelo guardado en: {MODEL_PATH}")
    print(f"Resultados guardados en: {RESULTS_PATH}")


if __name__ == "__main__":
    main()
