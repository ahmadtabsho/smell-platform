# 🚀 Enhanced Monitoring - Usage Guide

## What Changed ✨

Your monitoring system now has:
1. ✅ **Real Smell Change Detection** - Detects when predictions actually change
2. ✅ **Telegram Notifications** - Sends alerts when smells change
3. ✅ **Live Metrics** - Shows accuracy, confidence, and change counts
4. ✅ **Better Visualization** - Console output is cleaner and easier to read

## Quick Start

### Test Without Notifications (Recommended First)
```bash
python sensor_monitor_v2.py --csv test_data_ordered.csv --max-samples 100 --delay 0.1 --no-notify
```

**Expected Output:**
```
[22:26:15] #   0 | True: allspice     | Pred: allspice     | Conf:  90.4% | (5/5) ✓ ✓
[22:26:16] #   5 | True: almond       | Pred: almond       | Conf:  84.5% | (5/5) ✓ ✓

🔔 SMELL CHANGE DETECTED!
   Previous: allspice
   New: almond
   Confidence: 84.5%
```

### Run With Telegram Notifications

**Step 1**: Get your Chat ID (if you haven't already)
```bash
python get_chat_id.py
# Follow the prompts to get your Chat ID
```

**Step 2**: Run with Telegram enabled
```bash
python sensor_monitor_v2.py \
  --csv test_data_ordered.csv \
  --bot-token 'YOUR_BOT_TOKEN' \
  --chat-id 'YOUR_CHAT_ID' \
  --delay 0.5 \
  --max-samples 200
```

Replace `YOUR_CHAT_ID` with your actual Chat ID from Step 1.

## Command Options

```bash
python sensor_monitor_v2.py [OPTIONS]

Options:
  --csv FILE              CSV file with sensor data (default: test_data_ordered.csv)
  --bot-token TOKEN       Telegram bot token for notifications
  --chat-id ID           Your Telegram chat ID
  --delay SECONDS        Delay between samples (default: 0.5s)
  --confidence 0-1       Confidence threshold (default: 0.6)
  --max-samples NUM      Max samples to process (default: all)
  --no-notify           Disable Telegram notifications
```

## Example Commands

### Fast Testing (Quick Preview)
```bash
python sensor_monitor_v2.py --csv test_data_ordered.csv --max-samples 50 --delay 0.05 --no-notify
```

### Production Monitoring (With Notifications)
```bash
python sensor_monitor_v2.py \
  --csv test_data_ordered.csv \
  --bot-token 'YOUR_BOT_TOKEN' \
  --chat-id '123456789' \
  --delay 1.0 \
  --confidence 0.6
```

### High Confidence Only (Fewer Notifications)
```bash
python sensor_monitor_v2.py \
  --csv test_data_ordered.csv \
  --bot-token 'YOUR_BOT_TOKEN' \
  --chat-id '123456789' \
  --confidence 0.8 \
  --max-samples 500
```

### Real-time Simulation (Close to Real Sensor)
```bash
python sensor_monitor_v2.py \
  --csv test_data_ordered.csv \
  --bot-token 'YOUR_BOT_TOKEN' \
  --chat-id '123456789' \
  --delay 2.0
```

## Output Explanation

### Console Output
```
[22:26:15] #   0 | True: allspice | Pred: allspice | Conf:  90.4% | (5/5) ✓ ✓
           │     │   │         │  │           │         │       │     │
           │     │   │         │  │           │         │       │     └─ Correct prediction
           │     │   │         │  │           │         │       └─ All 5 models agree (5/5)
           │     │   │         │  │           │         └─ Confidence 90.4%
           │     │   │         │  │           └─ Predicted smell
           │     │   │         │  └─ True label
           │     │   └─ True smell
           │     └─ Sample number
           └─ Timestamp (HH:MM:SS)

Legend:
  ✓ ✓ = Prediction is correct and confident (meets threshold)
  ✓ ⚠ = Prediction is correct but low confidence
  ✗ ✓ = Prediction is wrong but confident
  ✗ ⚠ = Prediction is wrong and low confidence
```

### Smell Change Alert
```
🔔 SMELL CHANGE DETECTED!
   Previous: allspice
   New: almond
   Confidence: 84.5%
```

When you enable Telegram, you'll also receive this as a message:

```
🔔 Smell Change Detected!

Previous: allspice
New: almond
Confidence: 84.5%
Models Agree: 5/5
Timestamp: 22:26:15
```

### Metrics Summary
Every 50 samples, you'll see:
```
==========================================================================================
METRICS | Processed: 50 | Accuracy (last 20): 100.0% | Avg Conf: 89.1% | Changes: 9
==========================================================================================

Recent Smell Changes:
  #  25: asparagus    → avocado         (Conf:  87.6%)
  #  30: avocado      → banana          (Conf:  92.4%)
  ...
```

## Performance Metrics

The system shows:
- **Accuracy**: % of predictions that match true labels
- **Avg Confidence**: Average confidence of all predictions
- **Changes Detected**: Number of smell changes detected
- **Models Agree**: How many of 5 models predicted the same smell

## Troubleshooting

### "No messages found" when getting Chat ID
1. Make sure you sent a message to your Telegram bot
2. Try again: `python get_chat_id.py`

### Telegram notifications not sending
1. Check bot token is correct
2. Verify Chat ID is correct
3. Check internet connection
4. Try: `python -c "import requests; print(requests.get('https://api.telegram.org/bot[TOKEN]/getMe').json())"`

### Low confidence predictions
- This is normal! Lower the threshold: `--confidence 0.5`
- Or filter to high-confidence only: `--confidence 0.8`

### Missing smell changes
- Make sure `--confidence` threshold is reasonable (default 0.6 is good)
- Lower confidence threshold to detect more changes: `--confidence 0.5`

## Next Steps

1. ✅ Test without notifications: `python sensor_monitor_v2.py --csv test_data_ordered.csv --max-samples 50 --delay 0.1 --no-notify`

2. ✅ Get Telegram Chat ID: `python get_chat_id.py`

3. ✅ Enable notifications and run:
```bash
python sensor_monitor_v2.py \
  --csv test_data_ordered.csv \
  --bot-token 'YOUR_BOT_TOKEN' \
  --chat-id 'YOUR_CHAT_ID' \
  --max-samples 200
```

4. ✅ Watch Telegram for smell change notifications!

## Files Created

- `sensor_monitor_v2.py` - Enhanced monitoring script with change detection
- `sensor_monitor_visual.py` - Alternative with matplotlib visualization (for desktop)

## Architecture

```
sensor_monitor_v2.py
├── SensorDataStream
│   └── Reads CSV data sequentially
├── EnsemblePredictor
│   └── 5 ML models → majority voting
├── TelegramNotifier
│   └── Sends alerts via Telegram API
└── ConsoleVisualizer
    └── Shows metrics and change history
```

---

**Ready to deploy!** 🚀

