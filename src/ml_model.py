import os
import json
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import roc_auc_score, accuracy_score
from datetime import datetime

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUTS_DIR = os.path.join(ROOT_DIR, "outputs")
RFM_CSV = os.path.join(OUTPUTS_DIR, "analytics_output_rfm.csv")
PREDICTIONS_CSV = os.path.join(OUTPUTS_DIR, "ml_churn_predictions.csv")
IMPORTANCE_JSON = os.path.join(OUTPUTS_DIR, "ml_feature_importance.json")

def _log(msg: str) -> None:
    print(f"[{datetime.now().strftime('%H:%M:%S')}] {msg}")

def run_ml():
    _log("=" * 60)
    _log("LAYER 2.5: Lightweight ML (Churn Prediction) -- Starting")
    _log("=" * 60)

    if not os.path.exists(RFM_CSV):
        _log(f"[ERROR] RFM data not found at {RFM_CSV}. Run analytics first.")
        return

    # 1. Load Data
    df = pd.read_csv(RFM_CSV)
    
    # Check if necessary columns exist
    features = ['recency_days', 'frequency', 'monetary']
    if not all(col in df.columns for col in features) or 'segment' not in df.columns:
        _log(f"[ERROR] Missing required columns in RFM data. Found: {df.columns.tolist()}")
        return
        
    _log(f"Loaded {len(df)} customer records for ML processing.")

    # 2. Prepare Features and Target
    # Target: 1 if 'Lost' or 'At-Risk', 0 otherwise
    df['Churn_Risk'] = df['segment'].apply(lambda x: 1 if x in ['Lost', 'At-Risk'] else 0)
    
    X = df[features]
    y = df['Churn_Risk']
    
    _log(f"Class distribution: {y.value_counts().to_dict()}")

    # 3. Train-Test Split (80/20)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    
    # 4. Train Model
    _log("Training Logistic Regression model...")
    model = LogisticRegression(random_state=42, max_iter=1000)
    model.fit(X_train, y_train)
    
    # 5. Evaluate Model
    y_pred = model.predict(X_test)
    y_prob = model.predict_proba(X_test)[:, 1]
    
    auc = roc_auc_score(y_test, y_prob)
    acc = accuracy_score(y_test, y_pred)
    
    _log(f"Model Evaluation -> ROC-AUC: {auc:.4f} | Accuracy: {acc:.4f}")
    
    # 6. Feature Importance (Coefficients)
    coefs = model.coef_[0]
    feature_importance = {features[i]: float(coefs[i]) for i in range(len(features))}
    
    # 7. Generate Full Predictions
    df['Churn_Probability'] = model.predict_proba(X)[:, 1]
    df['Churn_Prediction'] = model.predict(X)
    
    # 8. Export Results
    os.makedirs(OUTPUTS_DIR, exist_ok=True)
    
    # Save predictions
    out_df = df[['customer_unique_id'] + features + ['segment', 'Churn_Risk', 'Churn_Probability', 'Churn_Prediction']]
    out_df.to_csv(PREDICTIONS_CSV, index=False)
    _log(f"Predictions exported to {PREDICTIONS_CSV}")
    
    # Save feature importance and metrics
    metrics = {
        "roc_auc": float(auc),
        "accuracy": float(acc),
        "feature_coefficients": feature_importance,
        "generated_at": datetime.now().isoformat()
    }
    with open(IMPORTANCE_JSON, "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2)
    _log(f"Metrics exported to {IMPORTANCE_JSON}")
    
    _log("=" * 60)
    _log("Lightweight ML Complete")
    _log("=" * 60)
    
    return metrics

if __name__ == "__main__":
    run_ml()
