#!/usr/bin/env python3
"""
Smart Sensor Monitor with Visualization and Change Detection
- Detects actual smell changes in predictions
- Real-time console visualization with graphs
- Telegram notifications on smell changes
- Confidence tracking
"""

import argparse
import csv
import pickle
import time
from datetime import datetime
from pathlib import Path
from collections import deque
import requests
import numpy as np
from sklearn.preprocessing import StandardScaler, LabelEncoder


class TelegramNotifier:
    """Send notifications via Telegram Bot API"""
    
    def __init__(self, bot_token, chat_id):
        self.bot_token = bot_token
        self.chat_id = chat_id
        self.api_url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    
    def send_notification(self, message):
        """Send notification message"""
        try:
            payload = {
                'chat_id': self.chat_id,
                'text': message,
                'parse_mode': 'HTML'
            }
            response = requests.post(self.api_url, json=payload, timeout=5)
            if response.status_code == 200:
                print(f"  ✓ Telegram notification sent")
                return True
            else:
                print(f"  ✗ Failed to send: {response.status_code}")
                return False
        except Exception as e:
            print(f"  ✗ Error sending notification: {e}")
            return False


class SensorDataStream:
    """Stream CSV data simulating real-time sensor input"""
    
    def __init__(self, csv_file, delay=1.0, max_samples=None):
        self.csv_file = csv_file
        self.delay = delay
        self.max_samples = max_samples
        self.data = []
        self.labels = []
        self._load_csv()
    
    def _load_csv(self):
        """Load CSV data"""
        with open(self.csv_file, 'r') as f:
            reader = csv.DictReader(f)
            for i, row in enumerate(reader):
                if self.max_samples and i >= self.max_samples:
                    break
                
                # Extract label and features
                label = row.get('label', 'unknown')
                features = [float(row.get(f'channel_{j}', 0)) for j in range(64)]
                features.append(float(row.get('temperature', 0)))
                features.append(float(row.get('humidity', 0)))
                
                self.data.append(np.array(features))
                self.labels.append(label)
        
        print(f"✓ Loaded {len(self.data)} samples from {self.csv_file}")
    
    def stream(self):
        """Yield samples one by one with delay"""
        for i, (features, label) in enumerate(zip(self.data, self.labels)):
            yield i, features, label
            time.sleep(self.delay)


class EnsemblePredictor:
    """Make predictions using ensemble of 5 models"""
    
    def __init__(self, models_dir='models'):
        self.models_dir = Path(models_dir)
        self.models = {}
        self.scaler = None
        self.encoder = None
        self._load_models()
    
    def _load_models(self):
        """Load all trained models"""
        model_files = {
            'random_forest': 'random_forest.pkl',
            'gradient_boosting': 'gradient_boosting.pkl',
            'knn': 'knn.pkl',
            'logistic_regression': 'logistic_regression.pkl',
            'svm': 'svm.pkl'
        }
        
        for name, filename in model_files.items():
            path = self.models_dir / filename
            if path.exists():
                with open(path, 'rb') as f:
                    self.models[name] = pickle.load(f)
                print(f"  ✓ Loaded {name}")
        
        # Load scaler
        scaler_path = self.models_dir / 'scaler.pkl'
        if scaler_path.exists():
            with open(scaler_path, 'rb') as f:
                self.scaler = pickle.load(f)
        
        # Load encoder
        encoder_path = self.models_dir / 'label_encoder.pkl'
        if encoder_path.exists():
            with open(encoder_path, 'rb') as f:
                self.encoder = pickle.load(f)
    
    def predict(self, features):
        """Make ensemble prediction"""
        # Scale features
        features_scaled = self.scaler.transform([features])[0]
        
        # Get predictions from each model
        votes = {}
        confidences = {}
        individual_preds = {}
        
        for model_name, model in self.models.items():
            pred_idx = model.predict([features_scaled])[0]
            pred_label = self.encoder.inverse_transform([pred_idx])[0]
            
            # Get confidence
            if hasattr(model, 'predict_proba'):
                proba = model.predict_proba([features_scaled])[0]
                confidence = float(np.max(proba))
            else:
                confidence = 1.0
            
            individual_preds[model_name] = pred_label
            votes[pred_label] = votes.get(pred_label, 0) + 1
            if pred_label not in confidences:
                confidences[pred_label] = []
            confidences[pred_label].append(confidence)
        
        # Get ensemble result
        best_label = max(votes, key=votes.get)
        num_votes = votes[best_label]
        avg_confidence = np.mean(confidences[best_label])
        
        return {
            'label': best_label,
            'confidence': avg_confidence,
            'votes': num_votes,
            'total_models': len(self.models),
            'individual': individual_preds
        }


class ConsoleVisualizer:
    """Show real-time metrics in console"""
    
    def __init__(self, history_size=20):
        self.history = deque(maxlen=history_size)
        self.confidences = deque(maxlen=history_size)
        self.smell_changes = []
    
    def add_sample(self, pred, true_label):
        """Add sample to history"""
        self.history.append((pred, true_label))
        self.confidences.append(pred['confidence'])
    
    def add_change(self, from_smell, to_smell, confidence, sample_id):
        """Record a smell change"""
        self.smell_changes.append({
            'from': from_smell,
            'to': to_smell,
            'conf': confidence,
            'id': sample_id
        })
    
    def print_metrics(self, total_samples):
        """Print current metrics"""
        if not self.history:
            return
        
        # Calculate metrics
        correct = sum(1 for pred, true in self.history if pred['label'] == true)
        total = len(self.history)
        accuracy = (correct / total * 100) if total > 0 else 0
        avg_confidence = np.mean(list(self.confidences)) if self.confidences else 0
        
        # Print metrics
        print("\n" + "="*90)
        print(f"METRICS | Processed: {total_samples} | Accuracy (last {total}): {accuracy:.1f}% | "
              f"Avg Conf: {avg_confidence:.1f}% | Changes Detected: {len(self.smell_changes)}")
        print("="*90)
        
        # Show recent changes
        if self.smell_changes:
            print("\nRecent Smell Changes:")
            for change in self.smell_changes[-5:]:
                print(f"  #{change['id']:4d}: {change['from']:18s} → {change['to']:18s} (Conf: {change['conf']*100:5.1f}%)")


class SensorMonitorWorkflow:
    """Orchestrate real-time monitoring"""
    
    def __init__(self, csv_file, bot_token=None, chat_id=None, delay=0.5, 
                 confidence_threshold=0.6, max_samples=None, no_notify=False):
        self.csv_file = csv_file
        self.delay = delay
        self.confidence_threshold = confidence_threshold
        self.no_notify = no_notify
        
        # Initialize components
        print("\nInitializing components...")
        self.stream = SensorDataStream(csv_file, delay, max_samples)
        print("Loading ML models...")
        self.predictor = EnsemblePredictor()
        self.notifier = None
        if bot_token and chat_id and not no_notify:
            self.notifier = TelegramNotifier(bot_token, chat_id)
        
        self.visualizer = ConsoleVisualizer()
        self.last_prediction = None
        self.last_timestamp = None
    
    def run(self):
        """Run monitoring"""
        print("\n" + "="*90)
        print("SMELL PLATFORM - REAL-TIME MONITORING WITH CHANGE DETECTION")
        print("="*90)
        print(f"CSV File: {self.csv_file}")
        print(f"Sample Delay: {self.delay}s")
        print(f"Confidence Threshold: {self.confidence_threshold*100:.0f}%")
        print(f"Notifications: {'DISABLED' if self.no_notify else 'ENABLED'}")
        print(f"\nProcessing samples...")
        print("="*90)
        
        sample_count = 0
        changes_detected = 0
        
        try:
            for sample_id, features, true_label in self.stream.stream():
                sample_count += 1
                timestamp = datetime.now().strftime("%H:%M:%S")
                
                # Make prediction
                prediction = self.predictor.predict(features)
                pred_label = prediction['label']
                confidence_pct = prediction['confidence'] * 100
                votes = prediction['votes']
                total_models = prediction['total_models']
                
                # Determine status
                correct = "✓" if pred_label == true_label else "✗"
                
                # Check confidence threshold
                meets_threshold = confidence_pct >= self.confidence_threshold * 100
                status = "✓" if meets_threshold else "⚠"
                
                # Print sample info
                print(f"[{timestamp}] #{sample_id:4d} | True: {true_label:18s} | "
                      f"Pred: {pred_label:18s} | Conf: {confidence_pct:5.1f}% | "
                      f"({votes}/{total_models}) {status} {correct}")
                
                # Check for smell change (only count if confident)
                if self.last_prediction and meets_threshold:
                    if self.last_prediction != pred_label:
                        changes_detected += 1
                        self.visualizer.add_change(self.last_prediction, pred_label, 
                                                   prediction['confidence'], sample_id)
                        
                        # Print alert
                        print(f"\n🔔 SMELL CHANGE DETECTED!")
                        print(f"   Previous: {self.last_prediction}")
                        print(f"   New: {pred_label}")
                        print(f"   Confidence: {confidence_pct:.1f}%\n")
                        
                        # Send Telegram notification
                        if self.notifier:
                            message = (
                                f"🔔 <b>Smell Change Detected!</b>\n\n"
                                f"<b>Previous:</b> {self.last_prediction}\n"
                                f"<b>New:</b> {pred_label}\n"
                                f"<b>Confidence:</b> {confidence_pct:.1f}%\n"
                                f"<b>Models Agree:</b> {votes}/{total_models}\n\n"
                                f"<b>Timestamp:</b> {timestamp}"
                            )
                            self.notifier.send_notification(message)
                
                # Add to visualizer
                self.visualizer.add_sample(prediction, true_label)
                
                # Update tracking
                if meets_threshold:
                    self.last_prediction = pred_label
                    self.last_timestamp = timestamp
                
                # Print metrics every 50 samples
                if sample_count % 50 == 0:
                    self.visualizer.print_metrics(sample_count)
        
        except KeyboardInterrupt:
            print("\n\n✓ Monitoring stopped by user")
        except Exception as e:
            print(f"\n✗ Error: {e}")
            import traceback
            traceback.print_exc()
        finally:
            # Final summary
            print("\n" + "="*90)
            print(f"SUMMARY")
            print("="*90)
            print(f"Total Samples Processed: {sample_count}")
            print(f"Smell Changes Detected: {changes_detected}")
            
            if self.visualizer.history:
                correct = sum(1 for pred, true in self.visualizer.history if pred['label'] == true)
                total = len(self.visualizer.history)
                accuracy = (correct / total * 100) if total > 0 else 0
                avg_confidence = np.mean(list(self.visualizer.confidences))
                
                print(f"Final Accuracy: {accuracy:.1f}%")
                print(f"Average Confidence: {avg_confidence:.1f}%")
            
            print("="*90 + "\n")


def main():
    parser = argparse.ArgumentParser(description='Smell Platform - Real-time Monitoring')
    parser.add_argument('--csv', default='test_data_ordered.csv', help='CSV file with sensor data')
    parser.add_argument('--bot-token', help='Telegram bot token')
    parser.add_argument('--chat-id', help='Telegram chat ID')
    parser.add_argument('--delay', type=float, default=0.5, help='Delay between samples (seconds)')
    parser.add_argument('--confidence', type=float, default=0.6, help='Confidence threshold (0-1)')
    parser.add_argument('--max-samples', type=int, help='Max samples to process')
    parser.add_argument('--no-notify', action='store_true', help='Disable Telegram notifications')
    
    args = parser.parse_args()
    
    workflow = SensorMonitorWorkflow(
        csv_file=args.csv,
        bot_token=args.bot_token,
        chat_id=args.chat_id,
        delay=args.delay,
        confidence_threshold=args.confidence,
        max_samples=args.max_samples,
        no_notify=args.no_notify
    )
    
    workflow.run()


if __name__ == '__main__':
    main()
