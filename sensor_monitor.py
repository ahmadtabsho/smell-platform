"""
Real-time Sensor Monitoring Workflow
Reads sensor data from CSV (simulating real-time stream) and sends Telegram notifications
when the predicted smell class changes.
"""

import pickle
import pandas as pd
import numpy as np
from pathlib import Path
from collections import Counter
import time
import requests
from datetime import datetime
from typing import Optional, Dict, Tuple


class TelegramNotifier:
    """Handle Telegram notifications."""
    
    def __init__(self, bot_token: str, chat_id: str):
        """
        Initialize Telegram notifier.
        
        Args:
            bot_token: Telegram bot token
            chat_id: Telegram chat ID to send messages to
        """
        self.bot_token = bot_token
        self.chat_id = chat_id
        self.api_url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    
    def send_message(self, message: str) -> bool:
        """
        Send a message via Telegram.
        
        Args:
            message: Message to send
            
        Returns:
            True if successful, False otherwise
        """
        try:
            payload = {
                'chat_id': self.chat_id,
                'text': message,
                'parse_mode': 'HTML'
            }
            response = requests.post(self.api_url, json=payload, timeout=10)
            return response.status_code == 200
        except Exception as e:
            print(f"✗ Failed to send Telegram message: {str(e)}")
            return False
    
    def send_smell_change_notification(self, old_smell: str, new_smell: str, confidence: float, timestamp: str):
        """Send a notification when smell changes."""
        message = f"""
🔔 <b>Smell Change Detected!</b>

<b>Previous:</b> {old_smell}
<b>New:</b> {new_smell}
<b>Confidence:</b> {confidence:.1%}

<b>Timestamp:</b> {timestamp}
        """.strip()
        
        success = self.send_message(message)
        if success:
            print(f"✓ Telegram notification sent: {old_smell} → {new_smell}")
        return success


class SensorDataStream:
    """Simulates reading sensor data from CSV as a data stream."""
    
    def __init__(self, csv_file: str, delay_seconds: float = 1.0):
        """
        Initialize sensor data stream.
        
        Args:
            csv_file: Path to CSV file with sensor data
            delay_seconds: Delay between readings (simulates sensor sampling rate)
        """
        self.csv_file = csv_file
        self.delay_seconds = delay_seconds
        self.df = None
        self.current_index = 0
    
    def load_data(self):
        """Load CSV data."""
        print(f"Loading sensor data from {self.csv_file}...")
        self.df = pd.read_csv(self.csv_file)
        print(f"Loaded {len(self.df)} sensor records")
        return len(self.df) > 0
    
    def get_next_sample(self) -> Optional[Tuple[int, np.ndarray, str]]:
        """
        Get the next sample from the data stream.
        
        Returns:
            Tuple of (index, features, true_label) or None if stream exhausted
        """
        if self.df is None or self.current_index >= len(self.df):
            return None
        
        row = self.df.iloc[self.current_index]
        
        # Extract true label
        true_label = row['label']
        
        # Extract features (all columns except 'label')
        feature_cols = [col for col in self.df.columns if col.startswith('channel_') or col in ['temperature', 'humidity']]
        features = row[feature_cols].values.astype(float)
        
        index = self.current_index
        self.current_index += 1
        
        # Simulate sensor delay
        time.sleep(self.delay_seconds)
        
        return index, features, true_label


class EnsemblePredictor:
    """Ensemble predictor for real-time inference."""
    
    def __init__(self, models_dir: str = 'models'):
        """Initialize predictor by loading models."""
        self.models_dir = Path(models_dir)
        self.models = {}
        self.scaler = None
        self.label_encoder = None
        self._load_models()
    
    def _load_models(self):
        """Load all trained models."""
        print("Loading trained models...")
        
        model_files = [
            'random_forest.pkl',
            'gradient_boosting.pkl',
            'svm.pkl',
            'logistic_regression.pkl',
            'knn.pkl',
        ]
        
        for model_file in model_files:
            model_path = self.models_dir / model_file
            if model_path.exists():
                with open(model_path, 'rb') as f:
                    self.models[model_file.replace('.pkl', '')] = pickle.load(f)
        
        # Load scaler
        scaler_path = self.models_dir / 'scaler.pkl'
        with open(scaler_path, 'rb') as f:
            self.scaler = pickle.load(f)
        
        # Load label encoder
        encoder_path = self.models_dir / 'label_encoder.pkl'
        with open(encoder_path, 'rb') as f:
            self.label_encoder = pickle.load(f)
        
        print(f"✓ Loaded {len(self.models)} models")
    
    def predict(self, features: np.ndarray) -> Dict:
        """
        Make ensemble prediction on a single sample.
        
        Args:
            features: Feature vector
            
        Returns:
            Dictionary with prediction results
        """
        # Preprocess
        features_scaled = self.scaler.transform([features])
        
        # Get predictions from all models
        predictions = {}
        for model_name, model in self.models.items():
            pred_encoded = model.predict(features_scaled)[0]
            pred_label = self.label_encoder.inverse_transform([pred_encoded])[0]
            predictions[model_name] = pred_label
        
        # Ensemble voting
        pred_values = [p for p in predictions.values()]
        ensemble_pred = Counter(pred_values).most_common(1)[0][0]
        votes_for_ensemble = sum(1 for p in pred_values if p == ensemble_pred)
        ensemble_confidence = votes_for_ensemble / len(predictions)
        
        return {
            'prediction': ensemble_pred,
            'confidence': ensemble_confidence,
            'individual_predictions': predictions,
            'model_count': len(self.models),
        }


class SensorMonitorWorkflow:
    """Main workflow for monitoring sensor data and sending notifications."""
    
    def __init__(self, csv_file: str, bot_token: Optional[str] = None, chat_id: Optional[str] = None, 
                 delay_seconds: float = 1.0, confidence_threshold: float = 0.6):
        """
        Initialize the monitoring workflow.
        
        Args:
            csv_file: Path to CSV with sensor data
            bot_token: Telegram bot token
            chat_id: Telegram chat ID
            delay_seconds: Delay between readings
            confidence_threshold: Minimum confidence for prediction to be accepted
        """
        self.data_stream = SensorDataStream(csv_file, delay_seconds)
        self.predictor = EnsemblePredictor()
        self.notifier = TelegramNotifier(bot_token, chat_id) if bot_token and chat_id else None
        self.confidence_threshold = confidence_threshold
        
        self.last_prediction = None
        self.last_confidence = 0
        self.sample_count = 0
        self.change_count = 0
        self.start_time = None
    
    def run(self, max_samples: Optional[int] = None, verbose: bool = True):
        """
        Run the monitoring workflow.
        
        Args:
            max_samples: Maximum number of samples to process (None = all)
            verbose: Print detailed output
        """
        print("\n" + "="*80)
        print("SENSOR MONITORING WORKFLOW - Starting")
        print("="*80 + "\n")
        
        if not self.data_stream.load_data():
            print("✗ Failed to load sensor data")
            return
        
        self.start_time = datetime.now()
        
        if self.notifier:
            print(f"✓ Telegram notifications: ENABLED")
        else:
            print(f"⚠ Telegram notifications: DISABLED (no credentials provided)")
        
        print(f"Confidence threshold: {self.confidence_threshold:.0%}")
        print(f"Processing delay: {self.data_stream.delay_seconds}s between samples\n")
        
        print("="*80)
        print("LIVE PREDICTIONS")
        print("="*80 + "\n")
        
        try:
            while True:
                sample = self.data_stream.get_next_sample()
                if sample is None:
                    break
                
                if max_samples and self.sample_count >= max_samples:
                    break
                
                index, features, true_label = sample
                self.sample_count += 1
                
                # Make prediction
                result = self.predictor.predict(features)
                prediction = result['prediction']
                confidence = result['confidence']
                
                # Check if prediction meets confidence threshold
                confident = confidence >= self.confidence_threshold
                
                # Format output
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                status = "✓" if confident else "⚠"
                confidence_pct = f"{confidence:.0%}"
                votes = f"{int(confidence * result['model_count'])}/{result['model_count']}"
                
                print(f"[{timestamp}] Sample #{index:4d} | True: {true_label:20s} | "
                      f"Pred: {prediction:20s} | Conf: {confidence_pct:5s} ({votes:5s}) | {status}")
                
                # Check for change in prediction
                if self.last_prediction is not None and self.last_prediction != prediction:
                    if confident:  # Only notify if confident
                        self.change_count += 1
                        print()
                        print("🔔 " + "="*76)
                        print(f"SMELL CHANGE DETECTED: {self.last_prediction} → {prediction}")
                        print(f"Confidence: {confidence:.1%} ({int(confidence * result['model_count'])}/{result['model_count']} models agree)")
                        print(f"Timestamp: {timestamp}")
                        print("="*76 + "\n")
                        
                        # Send Telegram notification
                        if self.notifier:
                            self.notifier.send_smell_change_notification(
                                self.last_prediction, prediction, confidence, timestamp
                            )
                
                # Update tracking
                if confident:
                    self.last_prediction = prediction
                    self.last_confidence = confidence
        
        except KeyboardInterrupt:
            print("\n\n✓ Workflow stopped by user")
        
        self.print_summary()
    
    def print_summary(self):
        """Print workflow summary."""
        elapsed = datetime.now() - self.start_time
        
        print("\n" + "="*80)
        print("WORKFLOW SUMMARY")
        print("="*80 + "\n")
        
        print(f"Total samples processed: {self.sample_count}")
        print(f"Total smell changes detected: {self.change_count}")
        if self.sample_count > 0:
            print(f"Change rate: {self.change_count / self.sample_count * 100:.1f}%")
        print(f"Processing time: {elapsed}")
        if self.sample_count > 0:
            print(f"Average time per sample: {elapsed.total_seconds() / self.sample_count:.2f}s")
        
        print(f"\nFinal prediction: {self.last_prediction or 'None'}")
        print(f"Final confidence: {self.last_confidence:.1%}")
        
        if self.notifier:
            print(f"Notifications sent: {self.change_count}")
        
        print("\n" + "="*80 + "\n")


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Real-time Sensor Monitoring with Telegram Notifications')
    parser.add_argument('--csv', type=str, default='test_data.csv', help='Path to CSV file with sensor data')
    parser.add_argument('--bot-token', type=str, help='Telegram bot token')
    parser.add_argument('--chat-id', type=str, help='Telegram chat ID')
    parser.add_argument('--delay', type=float, default=1.0, help='Delay between samples in seconds (default: 1.0)')
    parser.add_argument('--confidence', type=float, default=0.6, help='Minimum confidence threshold (default: 0.6)')
    parser.add_argument('--max-samples', type=int, help='Maximum number of samples to process')
    parser.add_argument('--no-notify', action='store_true', help='Disable Telegram notifications')
    
    args = parser.parse_args()
    
    # Initialize workflow
    workflow = SensorMonitorWorkflow(
        csv_file=args.csv,
        bot_token=None if args.no_notify else args.bot_token,
        chat_id=args.chat_id,
        delay_seconds=args.delay,
        confidence_threshold=args.confidence
    )
    
    # Run workflow
    workflow.run(max_samples=args.max_samples)


if __name__ == '__main__':
    main()
