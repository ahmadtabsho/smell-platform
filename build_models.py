"""
Build and train machine learning models on smell dataset.
Trains multiple algorithms and saves them to the 'models' folder.
"""

import os
import pickle
import pandas as pd
import numpy as np
from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.svm import SVC
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import KNeighborsClassifier
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score

# Create models directory if it doesn't exist
MODELS_DIR = Path('models')
MODELS_DIR.mkdir(exist_ok=True)


def load_data():
    """Load data from pickle files in smell_data folder."""
    print("Loading data from smell_data folder...")
    
    # Load measurements (features)
    measurements_path = Path('smell_data') / 'measurements.pkl'
    with open(measurements_path, 'rb') as f:
        measurements = pickle.load(f)
    
    print(f"Measurements loaded: {measurements_path}")
    print(f"Total measurements: {len(measurements)}")
    
    # Extract features and labels from Measurement objects
    X_list = []
    y_list = []
    
    for measurement in measurements:
        # Skip if label is None
        if measurement.label is None:
            continue
            
        # Combine channels, temperature, and humidity as features
        features = np.concatenate([
            measurement.channels,  # 64 channels
            [measurement.temperature, measurement.humidity]  # 2 additional features
        ])
        X_list.append(features)
        y_list.append(measurement.label)
    
    X = np.array(X_list)
    y = np.array(y_list)
    
    print(f"Dataset shape after filtering: {X.shape}")
    print(f"Number of samples with labels: {len(y)}")
    print(f"Number of classes: {len(np.unique(y))}")
    print(f"Classes: {sorted(np.unique(y))}")
    
    # Generate feature column names based on measurements shape
    n_features = X.shape[1]
    feature_cols = [f'feature_{i}' for i in range(n_features)]
    
    return X, y, feature_cols


def preprocess_data(X, y):
    """Split and scale the data."""
    print("\nSplitting data into train/test sets (80/20)...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    print(f"Training set size: {X_train.shape[0]}")
    print(f"Test set size: {X_test.shape[0]}")
    
    # Scale features
    print("Scaling features...")
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # Encode labels
    print("Encoding labels...")
    label_encoder = LabelEncoder()
    y_train_encoded = label_encoder.fit_transform(y_train)
    y_test_encoded = label_encoder.transform(y_test)
    
    return X_train_scaled, X_test_scaled, y_train_encoded, y_test_encoded, scaler, label_encoder


def train_models(X_train, X_test, y_train, y_test):
    """Train multiple ML models."""
    
    models = {
        'random_forest': RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1),
        'gradient_boosting': GradientBoostingClassifier(n_estimators=100, random_state=42),
        'svm': SVC(kernel='rbf', probability=True, random_state=42),
        'logistic_regression': LogisticRegression(max_iter=1000, random_state=42, n_jobs=-1),
        'knn': KNeighborsClassifier(n_neighbors=5, n_jobs=-1),
    }
    
    results = {}
    
    for model_name, model in models.items():
        print(f"\n{'='*60}")
        print(f"Training {model_name.upper()}...")
        print(f"{'='*60}")
        
        # Train
        model.fit(X_train, y_train)
        
        # Predict
        y_pred_train = model.predict(X_train)
        y_pred_test = model.predict(X_test)
        
        # Evaluate
        train_acc = accuracy_score(y_train, y_pred_train)
        test_acc = accuracy_score(y_test, y_pred_test)
        
        print(f"Training Accuracy: {train_acc:.4f}")
        print(f"Test Accuracy: {test_acc:.4f}")
        
        print(f"\nClassification Report (Test Set):")
        print(classification_report(y_test, y_pred_test))
        
        results[model_name] = {
            'model': model,
            'train_accuracy': train_acc,
            'test_accuracy': test_acc,
        }
        
        # Save model
        model_path = MODELS_DIR / f'{model_name}.pkl'
        with open(model_path, 'wb') as f:
            pickle.dump(model, f)
        print(f"Model saved to {model_path}")
    
    return results


def save_preprocessing_artifacts(scaler, label_encoder):
    """Save scaler and label encoder for later use."""
    scaler_path = MODELS_DIR / 'scaler.pkl'
    with open(scaler_path, 'wb') as f:
        pickle.dump(scaler, f)
    print(f"Scaler saved to {scaler_path}")
    
    encoder_path = MODELS_DIR / 'label_encoder.pkl'
    with open(encoder_path, 'wb') as f:
        pickle.dump(label_encoder, f)
    print(f"Label encoder saved to {encoder_path}")


def print_summary(results):
    """Print training summary."""
    print(f"\n{'='*60}")
    print("TRAINING SUMMARY")
    print(f"{'='*60}")
    
    summary_data = []
    for model_name, metrics in results.items():
        summary_data.append({
            'Model': model_name,
            'Train Accuracy': f"{metrics['train_accuracy']:.4f}",
            'Test Accuracy': f"{metrics['test_accuracy']:.4f}",
        })
    
    summary_df = pd.DataFrame(summary_data)
    print(summary_df.to_string(index=False))
    print(f"{'='*60}\n")


if __name__ == '__main__':
    print("Smell Platform - Model Training Pipeline")
    print("=" * 60)
    
    # Load data
    X, y, feature_cols = load_data()
    
    # Preprocess
    X_train, X_test, y_train, y_test, scaler, label_encoder = preprocess_data(X, y)
    
    # Train models
    results = train_models(X_train, X_test, y_train, y_test)
    
    # Save preprocessing artifacts
    save_preprocessing_artifacts(scaler, label_encoder)
    
    # Print summary
    print_summary(results)
    
    print("\n✓ All models trained and saved successfully!")
    print(f"✓ Models saved in: {MODELS_DIR}/")
