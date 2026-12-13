"""
Prediction script - Load trained models and make predictions with ensemble.
Reads records from smell_data/measurements.pkl and provides individual model outputs
plus an ensemble (stacked) result.
"""

import os
import pickle
import numpy as np
import pandas as pd
from pathlib import Path
from collections import Counter


class EnsemblePredictor:
    """Ensemble predictor that combines multiple trained models."""
    
    def __init__(self, models_dir='models', smell_data_dir='smell_data'):
        """Initialize the ensemble predictor by loading all models and preprocessing artifacts."""
        self.models_dir = Path(models_dir)
        self.smell_data_dir = Path(smell_data_dir)
        self.models = {}
        self.scaler = None
        self.label_encoder = None
        self.feature_cols = None
        
        # Load all models and preprocessing artifacts
        self._load_models()
        self._load_preprocessing_artifacts()
        self._load_measurements()
    
    def _load_models(self):
        """Load all trained models from the models directory."""
        print("Loading trained models...")
        model_files = sorted(self.models_dir.glob('*.pkl'))
        
        for model_file in model_files:
            name = model_file.stem
            
            # Skip preprocessing artifacts, only load model files
            if name in ['scaler', 'label_encoder']:
                continue
            
            with open(model_file, 'rb') as f:
                self.models[name] = pickle.load(f)
            print(f"  ✓ Loaded {name}")
        
        if not self.models:
            raise ValueError("No trained models found in 'models' directory. Train models first using build_models.py")
        
        print(f"\nLoaded {len(self.models)} models: {list(self.models.keys())}\n")
    
    def _load_preprocessing_artifacts(self):
        """Load scaler and label encoder."""
        print("Loading preprocessing artifacts...")
        
        scaler_path = self.models_dir / 'scaler.pkl'
        if scaler_path.exists():
            with open(scaler_path, 'rb') as f:
                self.scaler = pickle.load(f)
            print(f"  ✓ Loaded scaler")
        
        encoder_path = self.models_dir / 'label_encoder.pkl'
        if encoder_path.exists():
            with open(encoder_path, 'rb') as f:
                self.label_encoder = pickle.load(f)
            print(f"  ✓ Loaded label encoder\n")
    
    def _load_measurements(self):
        """Load measurements from smell_data folder."""
        print("Loading measurements from smell_data folder...")
        
        measurements_path = self.smell_data_dir / 'measurements.pkl'
        with open(measurements_path, 'rb') as f:
            self.measurements = pickle.load(f)
        
        print(f"  ✓ Loaded measurements shape: {self.measurements.shape}\n")
    
    def preprocess_features(self, X):
        """Preprocess features using the saved scaler."""
        if self.scaler is not None:
            return self.scaler.transform(X)
        return X
    
    def predict_single_sample(self, sample, sample_idx=0):
        """Make predictions for a single sample using all models and ensemble."""
        
        # Ensure sample is 2D
        if len(sample.shape) == 1:
            sample = sample.reshape(1, -1)
        
        # Preprocess
        sample_scaled = self.preprocess_features(sample)
        
        # Get predictions from all models
        predictions = {}
        probabilities = {}
        
        for model_name, model in self.models.items():
            pred = model.predict(sample_scaled)[0]
            
            # Store as class name if label encoder exists, otherwise as numerical
            if self.label_encoder is not None:
                pred_label = self.label_encoder.inverse_transform([pred])[0]
            else:
                pred_label = pred
            
            predictions[model_name] = pred_label
            
            # Get probability if available
            if hasattr(model, 'predict_proba'):
                proba = model.predict_proba(sample_scaled)[0]
                probabilities[model_name] = proba
            else:
                probabilities[model_name] = None
        
        # Ensemble prediction (majority voting)
        pred_values = [p for p in predictions.values()]
        ensemble_pred = Counter(pred_values).most_common(1)[0][0]
        
        # Calculate confidence (proportion of models voting for ensemble prediction)
        votes_for_ensemble = sum(1 for p in pred_values if p == ensemble_pred)
        ensemble_confidence = votes_for_ensemble / len(predictions)
        
        return {
            'sample_idx': sample_idx,
            'individual_predictions': predictions,
            'ensemble_prediction': ensemble_pred,
            'ensemble_confidence': ensemble_confidence,
            'probabilities': probabilities,
        }
    
    def predict_batch(self, X=None, num_samples=None):
        """
        Make predictions for multiple samples.
        
        Args:
            X: Feature matrix (if None, uses loaded measurements)
            num_samples: Number of samples to predict (if None, predicts all)
        """
        if X is None:
            X = self.measurements
        
        if num_samples is not None:
            X = X[:num_samples]
        
        results = []
        for idx in range(len(X)):
            result = self.predict_single_sample(X[idx:idx+1], sample_idx=idx)
            results.append(result)
        
        return results
    
    def format_results(self, results):
        """Format prediction results as a pandas DataFrame."""
        
        # Create a list to store formatted results
        formatted_data = []
        
        for result in results:
            row = {
                'Sample Index': result['sample_idx'],
                'Ensemble Prediction': result['ensemble_prediction'],
                'Ensemble Confidence': f"{result['ensemble_confidence']:.2%}",
            }
            
            # Add individual model predictions
            for model_name, pred in result['individual_predictions'].items():
                row[f'{model_name}_prediction'] = pred
            
            formatted_data.append(row)
        
        return pd.DataFrame(formatted_data)
    
    def print_detailed_results(self, results, num_samples=None):
        """Print detailed prediction results with probabilities."""
        
        if num_samples is not None:
            results = results[:num_samples]
        
        print("\n" + "="*80)
        print("PREDICTION RESULTS")
        print("="*80 + "\n")
        
        for result in results:
            print(f"Sample #{result['sample_idx']}")
            print("-" * 80)
            
            # Individual predictions
            print("Individual Model Predictions:")
            for model_name, pred in result['individual_predictions'].items():
                prob_str = ""
                if result['probabilities'][model_name] is not None:
                    prob_str = f" (confidence: {max(result['probabilities'][model_name]):.2%})"
                print(f"  • {model_name:25s}: {pred}{prob_str}")
            
            # Ensemble prediction
            print(f"\nEnsemble Prediction (Majority Vote):")
            print(f"  • Prediction: {result['ensemble_prediction']}")
            print(f"  • Confidence: {result['ensemble_confidence']:.2%} ({int(result['ensemble_confidence'] * len(self.models))}/{len(self.models)} models)")
            
            print()


def load_models_and_artifacts():
    """Load all trained models and preprocessing artifacts."""
    print("Loading models and preprocessing artifacts...")
    
    models_dir = Path('models')
    models = {}
    model_files = [
        'random_forest.pkl',
        'gradient_boosting.pkl',
        'svm.pkl',
        'logistic_regression.pkl',
        'knn.pkl',
    ]
    
    for model_file in model_files:
        model_path = models_dir / model_file
        if model_path.exists():
            with open(model_path, 'rb') as f:
                model_name = model_file.replace('.pkl', '')
                models[model_name] = pickle.load(f)
            print(f"  ✓ Loaded {model_name}")
        else:
            print(f"  ✗ {model_file} not found")
    
    # Load scaler
    scaler_path = models_dir / 'scaler.pkl'
    with open(scaler_path, 'rb') as f:
        scaler = pickle.load(f)
    print(f"  ✓ Loaded scaler")
    
    # Load label encoder
    encoder_path = models_dir / 'label_encoder.pkl'
    with open(encoder_path, 'rb') as f:
        label_encoder = pickle.load(f)
    print(f"  ✓ Loaded label encoder")
    
    return models, scaler, label_encoder
def load_test_data(num_samples=10, csv_file=None):
    """
    Load test data from CSV or pickle format.
    
    Args:
        num_samples: Number of samples to load
        csv_file: Path to CSV file (if None, loads from smell_data/measurements.pkl)
    """
    if csv_file and Path(csv_file).exists():
        print(f"Loading test data from CSV: {csv_file}")
        df = pd.read_csv(csv_file)
        
        # Extract features (all columns except 'label')
        feature_cols = [col for col in df.columns if col.startswith('channel_') or col in ['temperature', 'humidity']]
        X_test = df[feature_cols].values
        labels = df['label'].values if 'label' in df.columns else None
        
        print(f"Loaded {X_test.shape[0]} samples from CSV with shape {X_test.shape}")
        
        # Limit to num_samples
        X_test = X_test[:num_samples]
        if labels is not None:
            labels = labels[:num_samples]
        
        return X_test, labels
    else:
        # Load from pickle
        print(f"Loading measurements from smell_data folder...")
        
        measurements_path = Path('smell_data') / 'measurements.pkl'
        with open(measurements_path, 'rb') as f:
            measurements = pickle.load(f)
        
        # Extract features from Measurement objects
        X_list = []
        labels_list = []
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
            labels_list.append(measurement.label)
        
        X_test = np.array(X_list)
        labels = np.array(labels_list)
        
        # Limit to num_samples
        X_test = X_test[:num_samples]
        labels = labels[:num_samples]
        
        print(f"Loaded {X_test.shape[0]} samples with shape {X_test.shape}")
        
        return X_test, labels


def make_predictions(models, scaler, label_encoder, X_test, true_labels=None):
    """Make predictions using all models and ensemble."""
    print(f"\n{'='*80}")
    print("PREDICTIONS")
    print(f"{'='*80}\n")
    
    results = []
    
    for idx, sample in enumerate(X_test, 1):
        true_label = true_labels[idx-1] if true_labels is not None else None
        label_str = f" (True: {true_label})" if true_label else ""
        
        print(f"Sample #{idx}{label_str}")
        print("-" * 80)
        
        # Scale the sample
        sample_scaled = scaler.transform([sample])
        
        # Get predictions from each model
        model_predictions = {}
        confidences = {}
        
        for model_name, model in models.items():
            # Get prediction
            pred_encoded = model.predict(sample_scaled)[0]
            pred_label = label_encoder.inverse_transform([pred_encoded])[0]
            model_predictions[model_name] = pred_label
            
            # Get confidence (probability if available)
            if hasattr(model, 'predict_proba'):
                proba = model.predict_proba(sample_scaled)[0]
                confidence = np.max(proba)
            else:
                confidence = None
            
            confidences[model_name] = confidence
            
            # Print individual model result
            conf_str = f" (confidence: {confidence:.4f})" if confidence else ""
            print(f"  {model_name:20s}: {pred_label:15s}{conf_str}")
        
        # Ensemble voting (majority vote)
        votes = Counter(model_predictions.values())
        ensemble_pred = votes.most_common(1)[0][0]
        ensemble_confidence = votes.most_common(1)[0][1] / len(models)
        
        print()
        print(f"  ENSEMBLE RESULT (Majority Vote):")
        print(f"    Prediction: {ensemble_pred}")
        print(f"    Confidence: {ensemble_confidence:.4f} ({votes.most_common(1)[0][1]}/{len(models)} models agree)")
        
        # Check if correct
        match = None
        if true_label:
            match = ensemble_pred == true_label
            match_str = "✓ YES" if match else "✗ NO"
            print(f"    Correct: {match_str}")
        
        print()
        
        result = {
            'Sample': idx,
            'Ensemble Prediction': ensemble_pred,
            'Ensemble Confidence': ensemble_confidence,
            **{f'{name}_pred': model_predictions[name] for name in models.keys()},
            **{f'{name}_conf': confidences.get(name, None) for name in models.keys()},
        }
        
        if true_label:
            result['True Label'] = true_label
            result['Match'] = match
        
        results.append(result)
    
    return results


def print_results_summary(results):
    """Print summary of prediction results."""
    print(f"\n{'='*80}")
    print("SUMMARY")
    print(f"{'='*80}\n")
    
    # Check if we have true labels
    has_labels = 'True Label' in results[0] if results else False
    
    if has_labels:
        # Calculate accuracy
        matches = sum(1 for r in results if r.get('Match', False))
        total = len(results)
        accuracy = matches / total if total > 0 else 0
        
        print(f"Ensemble Accuracy: {accuracy:.4f} ({matches}/{total} correct)\n")
    
    # Detailed results table
    print(f"{'='*80}")
    print("DETAILED RESULTS")
    print(f"{'='*80}\n")
    
    if has_labels:
        results_df = pd.DataFrame([{
            'Sample': r['Sample'],
            'True Label': r['True Label'],
            'Ensemble Prediction': r['Ensemble Prediction'],
            'Confidence': f"{r['Ensemble Confidence']:.4f}",
            'Correct': '✓' if r['Match'] else '✗',
        } for r in results])
    else:
        results_df = pd.DataFrame([{
            'Sample': r['Sample'],
            'Ensemble Prediction': r['Ensemble Prediction'],
            'Confidence': f"{r['Ensemble Confidence']:.4f}",
        } for r in results])
    
    print(results_df.to_string(index=False))
    print()


def predict_from_records(models, scaler, label_encoder, records_list):
    """
    Predict on custom records (numpy arrays or lists).
    
    Args:
        models: Dictionary of trained models
        scaler: StandardScaler instance
        label_encoder: LabelEncoder instance
        records_list: List of feature arrays to predict on
    
    Returns:
        List of predictions with confidence scores
    """
    results = []
    
    for idx, record in enumerate(records_list, 1):
        # Convert to numpy array if needed
        record = np.array(record).reshape(1, -1)
        
        # Scale
        record_scaled = scaler.transform(record)
        
        # Get predictions
        model_predictions = {}
        for model_name, model in models.items():
            pred_encoded = model.predict(record_scaled)[0]
            pred_label = label_encoder.inverse_transform([pred_encoded])[0]
            model_predictions[model_name] = pred_label
        
        # Ensemble vote
        votes = Counter(model_predictions.values())
        ensemble_pred = votes.most_common(1)[0][0]
        ensemble_confidence = votes.most_common(1)[0][1] / len(models)
        
        results.append({
            'prediction': ensemble_pred,
            'confidence': ensemble_confidence,
            'model_predictions': model_predictions,
            'votes': dict(votes),
        })
    
    return results


if __name__ == '__main__':
    import sys
    import argparse
    
    parser = argparse.ArgumentParser(description='Smell Platform - Prediction Pipeline')
    parser.add_argument('--csv', type=str, help='Path to CSV file with test data')
    parser.add_argument('--num-samples', type=int, default=10, help='Number of samples to predict (default: 10)')
    args = parser.parse_args()
    
    print("="*80)
    print("Smell Platform - Prediction Pipeline")
    print("="*80)
    
    try:
        # Load models
        models, scaler, label_encoder = load_models_and_artifacts()
        
        if not models:
            print("\n✗ No models found! Please run build_models.py first.")
            exit(1)
        
        # Load test data
        if args.csv:
            X_test, true_labels = load_test_data(num_samples=args.num_samples, csv_file=args.csv)
        else:
            X_test, true_labels = load_test_data(num_samples=args.num_samples)
        
        # Make predictions
        results = make_predictions(models, scaler, label_encoder, X_test, true_labels=true_labels)
        
        # Print summary
        print_results_summary(results)
        
        # Save results to CSV
        results_df = pd.DataFrame(results)
        output_path = 'predictions.csv'
        results_df.to_csv(output_path, index=False)
        print(f"✓ Results saved to {output_path}")
        
        print("\n✓ Predictions completed successfully!")
        
    except Exception as e:
        print(f"\n✗ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        print("\nMake sure you have:")
        print("  1. Trained models using build_models.py")
        print("  2. Models saved in 'models/' directory")
        print("  3. smell_data/measurements.pkl file OR test_data.csv")
        exit(1)
