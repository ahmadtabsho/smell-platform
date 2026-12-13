#!/usr/bin/env python3
"""
Enhanced Sensor Monitor with Real-time Visualization
- Real-time smell prediction monitoring
- Live matplotlib charts
- Telegram notifications on smell changes
- Confidence tracking and visualization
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
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from matplotlib.gridspec import GridSpec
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
                print(f"✓ Telegram notification sent")
                return True
            else:
                print(f"✗ Failed to send: {response.status_code}")
                return False
        except Exception as e:
            print(f"✗ Error sending notification: {e}")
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
        
        for model_name, model in self.models.items():
            pred_idx = model.predict([features_scaled])[0]
            pred_label = self.encoder.inverse_transform([pred_idx])[0]
            
            # Get confidence
            if hasattr(model, 'predict_proba'):
                proba = model.predict_proba([features_scaled])[0]
                confidence = float(np.max(proba))
            else:
                confidence = 1.0
            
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
            'total_models': len(self.models)
        }


class VisualizationManager:
    """Manage real-time visualization"""
    
    def __init__(self, max_history=100):
        self.max_history = max_history
        
        # Data storage
        self.timestamps = deque(maxlen=max_history)
        self.predictions = deque(maxlen=max_history)
        self.confidences = deque(maxlen=max_history)
        self.true_labels = deque(maxlen=max_history)
        self.smell_changes = []
        
        # Setup figure with subplots
        self.fig = plt.figure(figsize=(16, 10))
        self.fig.suptitle('Smell Platform - Real-time Monitoring', fontsize=16, fontweight='bold')
        gs = GridSpec(3, 2, figure=self.fig, hspace=0.35, wspace=0.3)
        
        # Subplots
        self.ax_conf = self.fig.add_subplot(gs[0, 0])      # Confidence over time
        self.ax_pred = self.fig.add_subplot(gs[0, 1])      # Current prediction
        self.ax_changes = self.fig.add_subplot(gs[1, :])   # Smell changes timeline
        self.ax_dist = self.fig.add_subplot(gs[2, 0])      # Confidence distribution
        self.ax_acc = self.fig.add_subplot(gs[2, 1])       # Accuracy
        
        # Set up axes
        self._setup_axes()
    
    def _setup_axes(self):
        """Configure axes"""
        self.ax_conf.set_title('Confidence Score Over Time', fontweight='bold')
        self.ax_conf.set_ylabel('Confidence (%)')
        self.ax_conf.set_ylim([0, 100])
        self.ax_conf.grid(True, alpha=0.3)
        
        self.ax_pred.set_title('Current Prediction', fontweight='bold')
        self.ax_pred.axis('off')
        
        self.ax_changes.set_title('Smell Changes Detected', fontweight='bold')
        self.ax_changes.set_ylabel('Smell Class')
        self.ax_changes.grid(True, alpha=0.3, axis='x')
        
        self.ax_dist.set_title('Confidence Distribution', fontweight='bold')
        self.ax_dist.set_xlabel('Confidence (%)')
        self.ax_dist.set_ylabel('Frequency')
        
        self.ax_acc.set_title('Accuracy Metrics', fontweight='bold')
        self.ax_acc.axis('off')
    
    def update(self, sample_id, prediction, true_label, timestamp):
        """Update visualization with new data"""
        self.timestamps.append(sample_id)
        self.predictions.append(prediction['label'])
        self.confidences.append(prediction['confidence'] * 100)
        self.true_labels.append(true_label)
        
        # Check for smell change
        if len(self.predictions) > 1 and self.predictions[-2] != self.predictions[-1]:
            self.smell_changes.append({
                'sample': sample_id,
                'from': self.predictions[-2],
                'to': self.predictions[-1],
                'time': timestamp
            })
        
        # Clear and redraw
        self._redraw()
    
    def _redraw(self):
        """Redraw all subplots"""
        # Confidence over time
        self.ax_conf.clear()
        if self.confidences:
            self.ax_conf.plot(list(self.timestamps), list(self.confidences), 'b-o', linewidth=2, markersize=4)
            self.ax_conf.axhline(y=60, color='r', linestyle='--', alpha=0.5, label='Threshold (60%)')
            self.ax_conf.set_title('Confidence Score Over Time', fontweight='bold')
            self.ax_conf.set_ylabel('Confidence (%)')
            self.ax_conf.set_ylim([0, 100])
            self.ax_conf.grid(True, alpha=0.3)
            self.ax_conf.legend()
        
        # Current prediction
        self.ax_pred.clear()
        self.ax_pred.axis('off')
        if self.predictions:
            text = f"""
CURRENT PREDICTION

Smell: {self.predictions[-1].upper()}
Confidence: {self.confidences[-1]:.1f}%
Sample #: {self.timestamps[-1]}
            """
            if len(self.predictions) > 1:
                if self.predictions[-1] == self.true_labels[-1]:
                    status = "✓ CORRECT"
                    color = 'green'
                else:
                    status = "✗ WRONG"
                    color = 'red'
                text += f"\nTrue: {self.true_labels[-1]}\n{status}"
                self.ax_pred.text(0.5, 0.5, text, fontsize=12, ha='center', va='center',
                                family='monospace', bbox=dict(boxstyle='round', facecolor=color, alpha=0.3))
            else:
                self.ax_pred.text(0.5, 0.5, text, fontsize=12, ha='center', va='center',
                                family='monospace', bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.3))
        
        # Smell changes
        self.ax_changes.clear()
        self.ax_changes.set_title(f'Smell Changes Detected ({len(self.smell_changes)})', fontweight='bold')
        if self.smell_changes:
            y_pos = 0
            for change in self.smell_changes[-10:]:  # Show last 10
                label = f"{change['from']} → {change['to']}"
                self.ax_changes.text(change['sample'], y_pos, label, fontsize=9, va='center')
                y_pos += 1
            self.ax_changes.set_xlim([min(self.timestamps) if self.timestamps else 0, max(self.timestamps) if self.timestamps else 10])
            self.ax_changes.set_ylabel('Changes')
            self.ax_changes.grid(True, alpha=0.3, axis='x')
        
        # Confidence distribution
        self.ax_dist.clear()
        if self.confidences:
            self.ax_dist.hist(list(self.confidences), bins=20, color='skyblue', edgecolor='black', alpha=0.7)
            self.ax_dist.set_xlabel('Confidence (%)')
            self.ax_dist.set_ylabel('Frequency')
            self.ax_dist.set_title('Confidence Distribution', fontweight='bold')
            self.ax_dist.axvline(x=60, color='r', linestyle='--', alpha=0.5, label='Threshold')
            self.ax_dist.legend()
        
        # Accuracy metrics
        self.ax_acc.clear()
        self.ax_acc.axis('off')
        if self.predictions:
            correct = sum(1 for p, t in zip(self.predictions, self.true_labels) if p == t)
            total = len(self.predictions)
            accuracy = (correct / total * 100) if total > 0 else 0
            
            avg_confidence = np.mean(list(self.confidences)) if self.confidences else 0
            
            metrics_text = f"""
METRICS

Total Samples: {total}
Correct: {correct}
Accuracy: {accuracy:.1f}%

Avg Confidence: {avg_confidence:.1f}%
Smell Changes: {len(self.smell_changes)}
            """
            self.ax_acc.text(0.5, 0.5, metrics_text, fontsize=11, ha='center', va='center',
                           family='monospace', bbox=dict(boxstyle='round', facecolor='lightyellow', alpha=0.5))
        
        plt.tight_layout()
        plt.pause(0.1)


class SensorMonitorWorkflow:
    """Orchestrate real-time monitoring with visualization"""
    
    def __init__(self, csv_file, bot_token=None, chat_id=None, delay=1.0, 
                 confidence_threshold=0.6, max_samples=None, no_notify=False):
        self.csv_file = csv_file
        self.delay = delay
        self.confidence_threshold = confidence_threshold
        self.no_notify = no_notify
        
        # Initialize components
        self.stream = SensorDataStream(csv_file, delay, max_samples)
        self.predictor = EnsemblePredictor()
        self.notifier = None
        if bot_token and chat_id and not no_notify:
            self.notifier = TelegramNotifier(bot_token, chat_id)
        
        self.visualization = VisualizationManager()
        self.last_prediction = None
    
    def run(self):
        """Run monitoring with visualization"""
        print("\n" + "="*80)
        print("SMELL PLATFORM - REAL-TIME MONITORING WITH VISUALIZATION")
        print("="*80)
        print(f"CSV File: {self.csv_file}")
        print(f"Delay: {self.delay}s per sample")
        print(f"Confidence Threshold: {self.confidence_threshold*100:.0f}%")
        print(f"Notifications: {'DISABLED' if self.no_notify else 'ENABLED'}")
        print("="*80 + "\n")
        
        sample_count = 0
        
        try:
            for sample_id, features, true_label in self.stream.stream():
                sample_count += 1
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                
                # Make prediction
                prediction = self.predictor.predict(features)
                
                # Print to console
                pred_label = prediction['label']
                confidence_pct = prediction['confidence'] * 100
                votes = prediction['votes']
                total_models = prediction['total_models']
                
                status_icon = "✓" if confidence_pct >= self.confidence_threshold * 100 else "⚠"
                correct_icon = "✓" if pred_label == true_label else "✗"
                
                print(f"[{timestamp}] Sample #{sample_id:4d} | "
                      f"True: {true_label:18s} | Pred: {pred_label:18s} | "
                      f"Conf: {confidence_pct:5.1f}% ({votes}/{total_models}) | {status_icon} {correct_icon}")
                
                # Check for smell change
                if self.last_prediction and self.last_prediction != pred_label:
                    if confidence_pct >= self.confidence_threshold * 100:
                        print(f"\n🔔 SMELL CHANGE DETECTED: {self.last_prediction} → {pred_label}\n")
                        
                        if self.notifier:
                            message = (
                                f"🔔 <b>Smell Change Detected!</b>\n\n"
                                f"<b>Previous:</b> {self.last_prediction}\n"
                                f"<b>New:</b> {pred_label}\n"
                                f"<b>Confidence:</b> {confidence_pct:.1f}%\n\n"
                                f"<b>Timestamp:</b> {timestamp}"
                            )
                            self.notifier.send_notification(message)
                
                # Update visualization
                self.visualization.update(sample_id, prediction, true_label, timestamp)
                
                # Store for next iteration
                self.last_prediction = pred_label
                
        except KeyboardInterrupt:
            print("\n\n✓ Monitoring stopped by user")
        except Exception as e:
            print(f"\n✗ Error during monitoring: {e}")
        finally:
            print(f"\n{'='*80}")
            print(f"MONITORING COMPLETE - Processed {sample_count} samples")
            print(f"{'='*80}\n")
            plt.show()


def main():
    parser = argparse.ArgumentParser(description='Smell Platform - Real-time Monitoring with Visualization')
    parser.add_argument('--csv', default='test_data_ordered.csv', help='CSV file with sensor data')
    parser.add_argument('--bot-token', help='Telegram bot token')
    parser.add_argument('--chat-id', help='Telegram chat ID')
    parser.add_argument('--delay', type=float, default=1.0, help='Delay between samples (seconds)')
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
