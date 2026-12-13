# Real-Time Sensor Monitoring with Telegram Notifications

## Overview
The `sensor_monitor.py` script provides a real-time monitoring workflow that:
- Reads sensor data from CSV file (simulating real-time sensor stream)
- Runs ensemble ML predictions on incoming data
- Sends Telegram notifications when detected smell class changes
- Tracks statistics and provides summary reports

## Features

### Core Functionality
✓ Real-time sensor data streaming from CSV  
✓ Ensemble predictions using 5 trained ML models  
✓ Configurable prediction confidence threshold  
✓ Automatic Telegram notifications on smell changes  
✓ Detailed logging and statistics tracking  
✓ Adjustable sampling rate (simulates sensor delays)  

### Configuration Options
```bash
--csv FILE              # Path to CSV with sensor data (default: test_data.csv)
--bot-token TOKEN       # Telegram bot token
--chat-id ID           # Telegram chat ID for notifications
--delay SECONDS        # Delay between samples (default: 1.0s)
--confidence PERCENT   # Confidence threshold 0-1 (default: 0.6)
--max-samples NUM      # Max samples to process (default: all)
--no-notify           # Disable Telegram notifications (for testing)
```

## Setup

### 1. Create Telegram Bot
1. Message [@BotFather](https://t.me/botfather) on Telegram
2. Create a new bot with `/newbot`
3. Save the **Bot Token**
4. Get your **Chat ID**: Message [@userinfobot](https://t.me/userinfobot) or use the bot to send a message and check logs

### 2. Data Preparation
The workflow uses CSV files with sensor data. Each row should have:
- `label`: True smell class (optional, for validation)
- `temperature`: Temperature reading
- `humidity`: Humidity reading
- `channel_0` to `channel_63`: 64 sensor channel values

**Create CSV from existing data:**
```python
import pickle
import pandas as pd
from pathlib import Path

measurements_path = Path('smell_data') / 'measurements.pkl'
with open(measurements_path, 'rb') as f:
    measurements = pickle.load(f)

data = []
for measurement in measurements:
    if measurement.label is None:
        continue
    row = {
        'label': measurement.label,
        'temperature': measurement.temperature,
        'humidity': measurement.humidity
    }
    for i, val in enumerate(measurement.channels):
        row[f'channel_{i}'] = val
    data.append(row)

df = pd.DataFrame(data)
df.to_csv('sensor_data.csv', index=False)
```

## Usage Examples

### Test Without Notifications
```bash
python sensor_monitor.py --csv test_data_ordered.csv --max-samples 50 --no-notify
```

### With Telegram Notifications
```bash
python sensor_monitor.py \
  --csv test_data_ordered.csv \
  --bot-token "YOUR_BOT_TOKEN" \
  --chat-id "YOUR_CHAT_ID" \
  --max-samples 100 \
  --confidence 0.7
```

### Real-Time Monitoring (All Data)
```bash
python sensor_monitor.py \
  --csv sensor_data.csv \
  --bot-token "YOUR_BOT_TOKEN" \
  --chat-id "YOUR_CHAT_ID" \
  --delay 0.5 \
  --confidence 0.6
```

### Fast Processing (Testing)
```bash
python sensor_monitor.py \
  --csv test_data_ordered.csv \
  --delay 0.01 \
  --max-samples 200 \
  --no-notify
```

## Output

### Console Output
Shows real-time predictions as data is processed:
```
[2025-12-15 21:54:56] Sample #  22 | True: asparagus   | Pred: peach   | Conf: 60%  (3/5) | ✓
```

Legend:
- `✓` = Confidence meets threshold
- `⚠` = Low confidence (below threshold)

### Telegram Notifications
When smell changes (and meets confidence threshold):
```
🔔 Smell Change Detected!

Previous: allspice
New: almond
Confidence: 80%

Timestamp: 2025-12-15 21:54:56
```

### Summary Report
After workflow completion:
```
Total samples processed: 100
Total smell changes detected: 5
Change rate: 5.0%
Processing time: 0:01:45
Average time per sample: 1.04s
Final prediction: banana
Final confidence: 80.0%
```

## Architecture

### Components

**TelegramNotifier**
- Manages Telegram bot communication
- Sends formatted notification messages
- Handles network errors gracefully

**SensorDataStream**
- Reads CSV data sequentially
- Simulates real-time data arrival with configurable delays
- Extracts features and labels

**EnsemblePredictor**
- Loads 5 pre-trained ML models
- Scales features using trained scaler
- Performs majority voting on predictions
- Returns confidence scores

**SensorMonitorWorkflow**
- Orchestrates the complete monitoring pipeline
- Tracks state and detects changes
- Manages notifications
- Generates reports

## Model Details

The workflow uses 5 ensemble models:
1. **Random Forest** (100% test accuracy)
2. **Gradient Boosting** (100% test accuracy)
3. **KNN** (99.73% test accuracy)
4. **Logistic Regression** (98.40% test accuracy)
5. **SVM** (89.33% test accuracy)

**Ensemble Voting:** Majority vote determines final prediction
- 5/5 models agree = 100% confidence
- 3/5 models agree = 60% confidence
- 2/5 models agree = 40% confidence
- 1/5 model agrees = 20% confidence

## Advanced Usage

### Custom Feature Preprocessing
Modify the `load_test_data()` function in `sensor_monitor.py` to handle custom data formats.

### Multiple Chat Recipients
Modify `TelegramNotifier` to send to multiple chat IDs:
```python
for chat_id in chat_ids:
    self.notifier = TelegramNotifier(bot_token, chat_id)
    self.notifier.send_smell_change_notification(...)
```

### Database Logging
Add database integration to `SensorMonitorWorkflow.run()`:
```python
result = self.predictor.predict(features)
# Log to database
db.log_prediction(index, prediction, confidence, timestamp)
```

### Custom Notifications
Extend notification system with email, Slack, or SMS:
```python
class MultiChannelNotifier:
    def __init__(self, telegram_token, slack_webhook, email):
        self.telegram = TelegramNotifier(telegram_token, chat_id)
        self.slack = SlackNotifier(slack_webhook)
        self.email = EmailNotifier(email)
```

## Troubleshooting

### Telegram Notifications Not Sending
1. Verify bot token and chat ID are correct
2. Check internet connection
3. Ensure bot has permission to send messages
4. Check Telegram API rate limits

### Low Prediction Confidence
- Verify test data matches training data format
- Check sensor calibration and data quality
- Lower confidence threshold if needed
- Review model training metrics

### Slow Processing
- Reduce `--delay` parameter
- Use smaller dataset with `--max-samples`
- Check CPU/memory usage
- Profile with Python profiler

## Files Generated

- `test_data_ordered.csv` - Ordered sensor data from pickle files (1.1 MB, 1873 samples)
- `test_data.csv` - Alternative sensor data format
- `predictions.csv` - Output predictions from latest run
- Telegram notification logs in console output

## Best Practices

1. **Start Small**: Test with `--max-samples 100` and `--no-notify` first
2. **Validate Data**: Ensure CSV format matches expected columns
3. **Set Confidence**: Use 0.6-0.8 for reliable notifications
4. **Monitor Logs**: Check console output for errors
5. **Database**: Log all predictions for audit trail
6. **Alerts**: Set up alerting if confidence drops below threshold
