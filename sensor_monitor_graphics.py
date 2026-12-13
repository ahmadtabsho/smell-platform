#!/usr/bin/env python3
"""
Enhanced Sensor Monitor with Real-time Matplotlib Visualization
- Live updating charts and graphs
- Real-time smell prediction monitoring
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


class RealtimeVisualizer:
    """Real-time matplotlib visualization"""
    
    def __init__(self, max_history=100):
        self.max_history = max_history
        
        # Data storage
        self.sample_ids = deque(maxlen=max_history)
        self.predictions = deque(maxlen=max_history)
        self.confidences = deque(maxlen=max_history)
        self.true_labels = deque(maxlen=max_history)
        self.smell_changes = []
        self.timestamps = deque(maxlen=max_history)
        
        # Setup matplotlib figure
        plt.style.use('seaborn-v0_8-darkgrid')
        self.fig = plt.figure(figsize=(16, 10))
        self.fig.suptitle('🔬 Smell Platform - Real-time Monitoring', 
                         fontsize=18, fontweight='bold', y=0.98)
        
        gs = GridSpec(3, 3, figure=self.fig, hspace=0.4, wspace=0.3)
        
        # Create subplots
        self.ax_conf_line = self.fig.add_subplot(gs[0, :2])      # Confidence over time
        self.ax_current = self.fig.add_subplot(gs[0, 2])         # Current prediction
        self.ax_changes = self.fig.add_subplot(gs[1, :])         # Changes timeline
        self.ax_conf_hist = self.fig.add_subplot(gs[2, 0])       # Confidence histogram
        self.ax_accuracy = self.fig.add_subplot(gs[2, 1])        # Accuracy gauge
        self.ax_stats = self.fig.add_subplot(gs[2, 2])           # Statistics
        
        self._setup_axes()
        
        # Animation
        self.ani = None
    
    def _setup_axes(self):
        """Configure all axes"""
        # Confidence line
        self.ax_conf_line.set_title('📈 Confidence Score Over Time', fontweight='bold', fontsize=12)
        self.ax_conf_line.set_ylabel('Confidence (%)', fontweight='bold')
        self.ax_conf_line.set_ylim([0, 100])
        self.ax_conf_line.grid(True, alpha=0.3)
        
        # Current prediction
        self.ax_current.set_title('🎯 Current Prediction', fontweight='bold', fontsize=12)
        self.ax_current.axis('off')
        
        # Changes
        self.ax_changes.set_title('🔄 Detected Smell Changes', fontweight='bold', fontsize=12)
        self.ax_changes.set_ylabel('Change #', fontweight='bold')
        self.ax_changes.grid(True, alpha=0.3, axis='x')
        
        # Confidence histogram
        self.ax_conf_hist.set_title('📊 Confidence Distribution', fontweight='bold', fontsize=10)
        self.ax_conf_hist.set_xlabel('Confidence (%)', fontweight='bold', fontsize=9)
        self.ax_conf_hist.set_ylabel('Frequency', fontweight='bold', fontsize=9)
        
        # Accuracy
        self.ax_accuracy.set_title('✅ Accuracy Meter', fontweight='bold', fontsize=10)
        self.ax_accuracy.axis('off')
        
        # Stats
        self.ax_stats.set_title('📋 Quick Stats', fontweight='bold', fontsize=10)
        self.ax_stats.axis('off')
    
    def update(self, sample_id, prediction, true_label, timestamp):
        """Add new data point"""
        self.sample_ids.append(sample_id)
        self.predictions.append(prediction['label'])
        self.confidences.append(prediction['confidence'] * 100)
        self.true_labels.append(true_label)
        self.timestamps.append(timestamp)
        
        # Check for smell change
        if len(self.predictions) > 1 and self.predictions[-2] != self.predictions[-1]:
            self.smell_changes.append({
                'sample': sample_id,
                'from': self.predictions[-2],
                'to': self.predictions[-1],
                'confidence': prediction['confidence']
            })
        
        # Update all plots
        self._update_plots()
    
    def _update_plots(self):
        """Redraw all visualization plots"""
        # Clear previous plots
        self.ax_conf_line.clear()
        self.ax_current.clear()
        self.ax_changes.clear()
        self.ax_conf_hist.clear()
        self.ax_accuracy.clear()
        self.ax_stats.clear()
        
        # 1. Confidence line chart
        if self.confidences:
            self.ax_conf_line.plot(list(self.sample_ids), list(self.confidences), 
                                   'b-o', linewidth=2.5, markersize=5, label='Confidence')
            self.ax_conf_line.axhline(y=60, color='red', linestyle='--', 
                                     alpha=0.5, linewidth=2, label='Threshold (60%)')
            self.ax_conf_line.fill_between(self.sample_ids, self.confidences, 
                                          60, where=(np.array(list(self.confidences)) >= 60),
                                          alpha=0.2, color='green', label='High Confidence')
            self.ax_conf_line.set_title('📈 Confidence Score Over Time', 
                                       fontweight='bold', fontsize=12)
            self.ax_conf_line.set_ylabel('Confidence (%)', fontweight='bold')
            self.ax_conf_line.set_xlabel('Sample #', fontweight='bold')
            self.ax_conf_line.set_ylim([0, 100])
            self.ax_conf_line.grid(True, alpha=0.3)
            self.ax_conf_line.legend(loc='lower right', fontsize=9)
        
        # 2. Current prediction box
        self.ax_current.axis('off')
        if self.predictions:
            pred = self.predictions[-1]
            conf = self.confidences[-1]
            true = self.true_labels[-1]
            correct = "✓ CORRECT" if pred == true else "✗ WRONG"
            color = 'lightgreen' if pred == true else 'lightcoral'
            
            text = f'''
{pred.upper()}

Confidence: {conf:.1f}%

True: {true}
{correct}
            '''
            self.ax_current.text(0.5, 0.5, text, fontsize=11, ha='center', va='center',
                               family='monospace', fontweight='bold',
                               bbox=dict(boxstyle='round', facecolor=color, alpha=0.7, pad=1))
        
        # 3. Smell changes timeline
        self.ax_changes.set_title(f'🔄 Detected Smell Changes ({len(self.smell_changes)} total)', 
                                 fontweight='bold', fontsize=12)
        if self.smell_changes:
            for idx, change in enumerate(self.smell_changes[-5:]):  # Show last 5
                label = f"{change['from'][:8]:8s} → {change['to'][:8]:8s} ({change['confidence']*100:.0f}%)"
                self.ax_changes.text(change['sample'], idx, label, fontsize=9, 
                                   va='center', bbox=dict(boxstyle='round', 
                                   facecolor='lightyellow', alpha=0.7))
            if self.sample_ids:
                self.ax_changes.set_xlim([min(self.sample_ids), max(self.sample_ids)])
            self.ax_changes.set_ylabel('Change #', fontweight='bold')
            self.ax_changes.grid(True, alpha=0.3, axis='x')
        
        # 4. Confidence histogram
        if self.confidences:
            self.ax_conf_hist.hist(list(self.confidences), bins=15, 
                                  color='skyblue', edgecolor='navy', alpha=0.7)
            self.ax_conf_hist.axvline(x=60, color='red', linestyle='--', 
                                     alpha=0.5, linewidth=2)
            self.ax_conf_hist.set_title('📊 Confidence Distribution', 
                                       fontweight='bold', fontsize=10)
            self.ax_conf_hist.set_xlabel('Confidence (%)', fontweight='bold', fontsize=9)
            self.ax_conf_hist.set_ylabel('Frequency', fontweight='bold', fontsize=9)
        
        # 5. Accuracy gauge
        self.ax_accuracy.axis('off')
        if self.predictions:
            correct = sum(1 for p, t in zip(self.predictions, self.true_labels) if p == t)
            total = len(self.predictions)
            accuracy = (correct / total * 100) if total > 0 else 0
            
            # Create simple accuracy text with color
            color = 'green' if accuracy >= 90 else 'orange' if accuracy >= 70 else 'red'
            acc_text = f'''
{accuracy:.1f}%

{correct}/{total}
correct
            '''
            self.ax_accuracy.text(0.5, 0.5, acc_text, fontsize=12, ha='center', 
                                 va='center', family='monospace', fontweight='bold',
                                 bbox=dict(boxstyle='round', facecolor=color, 
                                          alpha=0.3, pad=1))
        
        # 6. Quick stats
        self.ax_stats.axis('off')
        if self.predictions:
            avg_conf = np.mean(list(self.confidences))
            stats_text = f'''
Total: {len(self.predictions)}
Avg Conf: {avg_conf:.1f}%
Changes: {len(self.smell_changes)}
            '''
            self.ax_stats.text(0.5, 0.5, stats_text, fontsize=10, ha='center', 
                             va='center', family='monospace',
                             bbox=dict(boxstyle='round', facecolor='lightblue', 
                                      alpha=0.5, pad=1))
        
        plt.tight_layout()
        plt.pause(0.01)


class SensorMonitorWorkflowWithViz:
    """Monitor with visualization"""
    
    def __init__(self, csv_file, bot_token=None, chat_id=None, delay=1.0, 
                 confidence_threshold=0.6, max_samples=None, no_notify=False):
        self.csv_file = csv_file
        self.delay = delay
        self.confidence_threshold = confidence_threshold
        self.no_notify = no_notify
        
        # Initialize components
        print("\n🔧 Initializing components...")
        self.stream = SensorDataStream(csv_file, delay, max_samples)
        print("📊 Loading ML models...")
        self.predictor = EnsemblePredictor()
        print("📈 Initializing visualization...")
        self.visualizer = RealtimeVisualizer()
        
        self.notifier = None
        if bot_token and chat_id and not no_notify:
            self.notifier = TelegramNotifier(bot_token, chat_id)
        
        self.last_prediction = None
    
    def run(self):
        """Run monitoring with visualization"""
        print("\n" + "="*80)
        print("🔬 SMELL PLATFORM - REAL-TIME MONITORING WITH VISUALIZATION")
        print("="*80)
        print(f"📁 CSV File: {self.csv_file}")
        print(f"⏱️  Delay: {self.delay}s per sample")
        print(f"📊 Confidence Threshold: {self.confidence_threshold*100:.0f}%")
        print(f"🔔 Telegram: {'DISABLED' if self.no_notify else 'ENABLED'}")
        print(f"📈 Visualization: ENABLED")
        print("="*80 + "\n")
        print("Processing samples... (Watch the visualization window!)\n")
        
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
                
                # Determine status
                correct = "✓" if pred_label == true_label else "✗"
                meets_threshold = confidence_pct >= self.confidence_threshold * 100
                status = "✓" if meets_threshold else "⚠"
                
                # Print to console
                print(f"[{timestamp}] #{sample_id:4d} | True: {true_label:18s} | "
                      f"Pred: {pred_label:18s} | {confidence_pct:5.1f}% | {status} {correct}")
                
                # Check for smell change
                if self.last_prediction and meets_threshold:
                    if self.last_prediction != pred_label:
                        changes_detected += 1
                        print(f"\n🔔 SMELL CHANGE! {self.last_prediction} → {pred_label}\n")
                        
                        if self.notifier:
                            message = (
                                f"🔔 <b>Smell Change Detected!</b>\n\n"
                                f"<b>Previous:</b> {self.last_prediction}\n"
                                f"<b>New:</b> {pred_label}\n"
                                f"<b>Confidence:</b> {confidence_pct:.1f}%\n"
                                f"<b>Models Agree:</b> {votes}/5\n\n"
                                f"<b>Timestamp:</b> {timestamp}"
                            )
                            self.notifier.send_notification(message)
                
                # Update visualization
                self.visualizer.update(sample_id, prediction, true_label, timestamp)
                
                # Store for next iteration
                if meets_threshold:
                    self.last_prediction = pred_label
                
                # Print summary every 50 samples
                if sample_count % 50 == 0:
                    if self.visualizer.predictions:
                        correct = sum(1 for p, t in zip(self.visualizer.predictions, 
                                                       self.visualizer.true_labels) if p == t)
                        accuracy = (correct / len(self.visualizer.predictions) * 100)
                        print(f"\n📊 SUMMARY | Samples: {sample_count} | "
                              f"Accuracy: {accuracy:.1f}% | Changes: {changes_detected}\n")
        
        except KeyboardInterrupt:
            print("\n\n✓ Monitoring stopped by user")
        except Exception as e:
            print(f"\n✗ Error: {e}")
            import traceback
            traceback.print_exc()
        finally:
            print("\n" + "="*80)
            print("✅ MONITORING COMPLETE")
            print("="*80)
            print(f"Total Samples: {sample_count}")
            print(f"Smell Changes: {changes_detected}")
            if self.visualizer.predictions:
                correct = sum(1 for p, t in zip(self.visualizer.predictions, 
                                               self.visualizer.true_labels) if p == t)
                accuracy = (correct / len(self.visualizer.predictions) * 100)
                avg_conf = np.mean(list(self.visualizer.confidences))
                print(f"Final Accuracy: {accuracy:.1f}%")
                print(f"Avg Confidence: {avg_conf:.1f}%")
            print("="*80 + "\n")
            
            # Keep visualization window open
            plt.show()


def main():
    parser = argparse.ArgumentParser(description='Smell Platform - Real-time Monitoring with Visualization')
    parser.add_argument('--csv', default='test_data_ordered.csv', help='CSV file with sensor data')
    parser.add_argument('--bot-token', help='Telegram bot token')
    parser.add_argument('--chat-id', help='Telegram chat ID')
    parser.add_argument('--delay', type=float, default=0.5, help='Delay between samples (seconds)')
    parser.add_argument('--confidence', type=float, default=0.6, help='Confidence threshold (0-1)')
    parser.add_argument('--max-samples', type=int, help='Max samples to process')
    parser.add_argument('--no-notify', action='store_true', help='Disable Telegram notifications')
    
    args = parser.parse_args()
    
    workflow = SensorMonitorWorkflowWithViz(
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
