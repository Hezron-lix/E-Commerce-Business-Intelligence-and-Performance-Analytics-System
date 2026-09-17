import os
import pytest
import pandas as pd
import json

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUTS_DIR = os.path.join(ROOT_DIR, "outputs")
PREDICTIONS_CSV = os.path.join(OUTPUTS_DIR, "ml_churn_predictions.csv")
IMPORTANCE_JSON = os.path.join(OUTPUTS_DIR, "ml_feature_importance.json")

def test_ml_outputs_exist():
    assert os.path.exists(PREDICTIONS_CSV), "Predictions CSV not found."
    assert os.path.exists(IMPORTANCE_JSON), "Importance JSON not found."

def test_ml_predictions_valid():
    df = pd.read_csv(PREDICTIONS_CSV)
    assert not df.empty, "Predictions CSV is empty."
    assert 'Churn_Prediction' in df.columns, "Missing Churn_Prediction column."
    assert 'Churn_Probability' in df.columns, "Missing Churn_Probability column."
    assert 'Churn_Risk' in df.columns, "Missing Churn_Risk column."
    
def test_ml_metrics_valid():
    with open(IMPORTANCE_JSON, 'r') as f:
        metrics = json.load(f)
    
    assert 'roc_auc' in metrics, "ROC-AUC not found in metrics."
    assert 'accuracy' in metrics, "Accuracy not found in metrics."
    assert metrics['roc_auc'] > 0.5, "Model performs worse than random guessing."
    assert 'feature_coefficients' in metrics, "Feature coefficients missing."
