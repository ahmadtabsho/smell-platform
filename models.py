# smell_platform/models.py

from typing import Dict, Any, Tuple, List
import numpy as np
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, classification_report
from sklearn.neighbors import KNeighborsClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.linear_model import LogisticRegression
from sklearn.neural_network import MLPClassifier
import joblib
import os


MODEL_ZOO = {
    "knn": KNeighborsClassifier,
    "random_forest": RandomForestClassifier,
    "svm": SVC,
    "lda": LinearDiscriminantAnalysis,
    "logreg": LogisticRegression,
    "mlp": MLPClassifier,
}


DEFAULT_PARAM_GRID = {
    "knn": {
        "clf__n_neighbors": [3, 5, 7],
        "clf__weights": ["uniform", "distance"],
    },
    "random_forest": {
        "clf__n_estimators": [50, 100],
        "clf__max_depth": [None, 10, 20],
    },
    "svm": {
        "clf__C": [0.1, 1, 10],
        "clf__kernel": ["rbf", "linear"],
        "clf__probability": [True],
    },
    "lda": {},  # Çok parametre yok, default çalışır
    "logreg": {
        "clf__C": [0.1, 1, 10],
        "clf__max_iter": [500],
    },
    "mlp": {
        "clf__hidden_layer_sizes": [(64,), (64, 32)],
        "clf__max_iter": [300],
    },
}


def build_pipeline(model_key: str):
    assert model_key in MODEL_ZOO, f"Unknown model: {model_key}"
    clf_cls = MODEL_ZOO[model_key]

    # LDA scale edilmese de olur, diğerleri için iyi:
    steps = [
        ("scaler", StandardScaler()),
        ("clf", clf_cls())
    ]
    return Pipeline(steps)


def train_model(
    X: np.ndarray,
    y: np.ndarray,
    model_key: str,
    param_grid: Dict[str, List[Any]] = None,
    test_size: float = 0.2,
    random_state: int = 42,
) -> Tuple[Pipeline, Dict[str, Any]]:
    """
    Basit bir GridSearchCV ile modeli eğitir.
    """
    pipeline = build_pipeline(model_key)
    if param_grid is None:
        param_grid = DEFAULT_PARAM_GRID.get(model_key, {})

    if param_grid:
        gs = GridSearchCV(pipeline, param_grid, cv=3, n_jobs=-1)
        gs.fit(X, y)
        best_model = gs.best_estimator_
        best_params = gs.best_params_
    else:
        pipeline.fit(X, y)
        best_model = pipeline
        best_params = {}

    # Basit bir hold-out değerlendirme
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=random_state, stratify=y
    )
    best_model.fit(X_train, y_train)
    y_pred = best_model.predict(X_test)
    acc = accuracy_score(y_test, y_pred)
    report = classification_report(y_test, y_pred, output_dict=True)

    info = {
        "accuracy": acc,
        "report": report,
        "best_params": best_params,
        "model_key": model_key,
    }
    return best_model, info


def save_model(model: Pipeline, path: str):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    joblib.dump(model, path)


def load_model(path: str) -> Pipeline:
    return joblib.load(path)
