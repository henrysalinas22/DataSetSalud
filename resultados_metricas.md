# Resultados de evaluación

División estratificada: 80% entrenamiento (8000 filas) y 20% prueba (2000 filas), `random_state=42`.

| Modelo | Tratamiento | Accuracy | Precision | Recall | F1-Score | ROC-AUC | PR-AUC |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Regresión Logística | Ninguno | 0.8880 | 0.5556 | 0.1515 | 0.2381 | 0.8391 | 0.4106 |
| Regresión Logística | SMOTE | 0.7435 | 0.2824 | 0.7922 | 0.4164 | 0.8363 | 0.3950 |
| Random Forest | Ninguno | 0.8885 | 0.6111 | 0.0952 | 0.1648 | 0.8268 | 0.3646 |
| Random Forest | SMOTE | 0.8175 | 0.3273 | 0.5498 | 0.4103 | 0.8160 | 0.3294 |
| SVM | Ninguno | 0.8875 | 0.8750 | 0.0303 | 0.0586 | 0.6936 | 0.3207 |
| SVM | SMOTE | 0.7330 | 0.2673 | 0.7532 | 0.3946 | 0.8033 | 0.3057 |
| KNN | Ninguno | 0.8715 | 0.3556 | 0.1385 | 0.1994 | 0.7256 | 0.2361 |
| KNN | SMOTE | 0.7380 | 0.2370 | 0.5714 | 0.3350 | 0.7266 | 0.2215 |
| Árbol de decisión | Ninguno | 0.8750 | 0.2979 | 0.0606 | 0.1007 | 0.7807 | 0.3034 |
| Árbol de decisión | SMOTE | 0.7040 | 0.2440 | 0.7446 | 0.3675 | 0.7803 | 0.2929 |

## Matrices de confusión

Filas: clase real (0, 1); columnas: predicción (0, 1).

### Regresión Logística — Ninguno

| Real \ Predicción | 0 | 1 |
| --- | ---: | ---: |
| 0 | 1741 | 28 |
| 1 | 196 | 35 |

### Regresión Logística — SMOTE

| Real \ Predicción | 0 | 1 |
| --- | ---: | ---: |
| 0 | 1304 | 465 |
| 1 | 48 | 183 |

### Random Forest — Ninguno

| Real \ Predicción | 0 | 1 |
| --- | ---: | ---: |
| 0 | 1755 | 14 |
| 1 | 209 | 22 |

### Random Forest — SMOTE

| Real \ Predicción | 0 | 1 |
| --- | ---: | ---: |
| 0 | 1508 | 261 |
| 1 | 104 | 127 |

### SVM — Ninguno

| Real \ Predicción | 0 | 1 |
| --- | ---: | ---: |
| 0 | 1768 | 1 |
| 1 | 224 | 7 |

### SVM — SMOTE

| Real \ Predicción | 0 | 1 |
| --- | ---: | ---: |
| 0 | 1292 | 477 |
| 1 | 57 | 174 |

### KNN — Ninguno

| Real \ Predicción | 0 | 1 |
| --- | ---: | ---: |
| 0 | 1711 | 58 |
| 1 | 199 | 32 |

### KNN — SMOTE

| Real \ Predicción | 0 | 1 |
| --- | ---: | ---: |
| 0 | 1344 | 425 |
| 1 | 99 | 132 |

### Árbol de decisión — Ninguno

| Real \ Predicción | 0 | 1 |
| --- | ---: | ---: |
| 0 | 1736 | 33 |
| 1 | 217 | 14 |

### Árbol de decisión — SMOTE

| Real \ Predicción | 0 | 1 |
| --- | ---: | ---: |
| 0 | 1236 | 533 |
| 1 | 59 | 172 |

## Modelo seleccionado

**Regresión Logística — SMOTE**. Selección priorizando Recall, seguido de PR-AUC y F1-Score.
El pipeline completo se guardó en `models/diabetes_model.joblib`.
