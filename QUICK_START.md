# Quick Start Guide - Sensor Monitoring with Telegram & Graphics

## What You Have
✅ ML models trained and saved  
✅ Sensor data in CSV format  
✅ Real-time graphics monitoring script ready  
✅ Telegram bot created with token: `YOUR_BOT_TOKEN`
✅ Your Chat ID: `YOUR_CHAT_ID` ✨

## Step 1: Launch Graphics with Telegram Notifications

### Easiest Way - Copy & Paste This Command:
```bash
python sensor_monitor_graphics.py \
  --csv test_data_ordered.csv \
  --bot-token 'YOUR_BOT_TOKEN' \
  --chat-id 'YOUR_CHAT_ID' \
  --max-samples 200 \
  --delay 0.5
```

That's it! This will:
- 🎨 Show 6 live updating charts on your screen
- 📱 Send Telegram notifications whenever smell changes
- 📊 Display real-time metrics (accuracy, confidence, changes)
- 🔔 Alert you instantly when predictions change

## Step 2: See What You'll Get

### On Your Screen - 6 Live Charts:
```
┌─────────────────────────────────┬──────────────┐
│  📈 Confidence Over Time        │  🎯 Current  │
│  (Real-time line chart)         │  Prediction  │
└─────────────────────────────────┴──────────────┘

┌──────────────────────────────────────────────────┐
│  🔄 Detected Smell Changes                       │
│  Showing when predictions changed                │
└──────────────────────────────────────────────────┘

┌──────────────┬──────────────┬──────────────┐
│  📊 Conf.    │  ✅ Accuracy │  📋 Stats    │
│  Histogram   │  Meter       │  Summary     │
└──────────────┴──────────────┴──────────────┘
```

### On Your Phone (Telegram):
```
🔔 Smell Change Detected!

Previous: allspice
New: almond
Confidence: 84.5%

Changes Detected: 5
Overall Accuracy: 100%
```

## Step 3: Adjust Settings (Optional)

### Slower Processing (Better for viewing):
```bash
python sensor_monitor_graphics.py \
  --csv test_data_ordered.csv \
  --bot-token 'YOUR_BOT_TOKEN' \
  --chat-id 'YOUR_CHAT_ID' \
  --max-samples 200 \
  --delay 1.0
```

### Faster Testing:
```bash
python sensor_monitor_graphics.py \
  --csv test_data_ordered.csv \
  --bot-token 'YOUR_BOT_TOKEN' \
  --chat-id 'YOUR_CHAT_ID' \
  --max-samples 100 \
  --delay 0.1
```

### Only High Confidence Alerts:
```bash
python sensor_monitor_graphics.py \
  --csv test_data_ordered.csv \
  --bot-token 'YOUR_BOT_TOKEN' \
  --chat-id 'YOUR_CHAT_ID' \
  --confidence 0.8 \
  --max-samples 500
```

### Test Graphics Without Telegram:
```bash
python sensor_monitor_graphics.py \
  --csv test_data_ordered.csv \
  --max-samples 50 \
  --delay 0.1 \
  --no-notify
```

## Command Options

| Option | Description | Default |
|--------|-------------|---------|
| `--csv FILE` | Path to CSV data | `test_data_ordered.csv` |
| `--bot-token TOKEN` | Telegram bot token | - |
| `--chat-id ID` | Your Telegram chat ID: `YOUR_CHAT_ID` | - |
| `--delay SECONDS` | Delay between samples (0.1=fast, 1.0=slow) | 0.5 |
| `--confidence 0-1` | Confidence threshold for alerts | 0.6 |
| `--max-samples NUM` | How many samples to process | 200 |
| `--no-notify` | Disable Telegram (just show graphics) | False |

## Expected Output

### On Your Screen - Live Charts
```
Time: 12:34:56  |  Samples: 45/200  |  Accuracy: 100%  |  Avg Conf: 89.2%

[████████████████████] Confidence: 92.5%  ✓

Changes Detected: 5
- allspice → almond (84.5%)
- almond → angelica (91.9%)
- angelica → apple (88.3%)
```

The 6 charts update in real-time as data processes!

### In Telegram - Notifications
```
🔔 Smell Change Detected!

Previous: allspice
New: almond
Confidence: 84.5%

Timestamp: [exact time]
Sample: 45/200
```

## Troubleshooting

### Graphics Window Not Appearing
- Make sure you have matplotlib installed: `pip install matplotlib`
- Or use `--no-notify` flag to test without graphics first

### Telegram Alerts Not Working
- Verify you can access Telegram on this device
- Check that Chat ID is correct: `YOUR_CHAT_ID`
- Try sending a test: `python get_chat_id.py`

### Low Prediction Confidence
- This is normal! Lower the `--confidence` threshold
- Try `--confidence 0.5` instead of 0.6
- Or use `--no-notify` to see all predictions

### Slow or Choppy Graphics
- Increase `--delay` to 1.0 or higher
- Or reduce `--max-samples` to process fewer samples
- Close other applications to free up memory

## Files Created

- `test_data_ordered.csv` - Sensor data (1,873 samples)
- `sensor_monitor_graphics.py` - **Main graphics monitoring script** ⭐
- `sensor_monitor_v2.py` - Console-only version
- `get_chat_id.py` - Helper to verify Telegram connection
- `predictions.csv` - Output (created after each run)

## Architecture

The monitoring system has these parts:

1. **SensorDataStream** - Reads CSV data (simulating real-time input)
2. **EnsemblePredictor** - 5 trained ML models voting on predictions
3. **RealtimeVisualizer** - Creates the 6 live updating charts
4. **TelegramNotifier** - Sends alerts when smells change
5. **SensorMonitorWorkflowWithViz** - Coordinates everything

## Next Steps

1. ✅ Copy the command from Step 1
2. ✅ Open terminal in this folder
3. ✅ Paste and run the command
4. ✅ Watch the charts and Telegram alerts!

## Advanced Options

### Save Charts to File (Headless Mode)
For servers without display:
```bash
MPLBACKEND=Agg python sensor_monitor_graphics.py \
  --csv test_data_ordered.csv \
  --bot-token 'YOUR_BOT_TOKEN' \
  --chat-id 'YOUR_CHAT_ID' \
  --max-samples 200
```

### Process All Data
```bash
python sensor_monitor_graphics.py \
  --csv test_data_ordered.csv \
  --bot-token 'YOUR_BOT_TOKEN' \
  --chat-id 'YOUR_CHAT_ID'
```
(No `--max-samples` = processes all 1,873 samples)

## Support

For issues:
1. Make sure matplotlib is installed: `pip install matplotlib`
2. Verify Telegram works: `python get_chat_id.py`
3. Test graphics first: `python sensor_monitor_graphics.py --csv test_data_ordered.csv --max-samples 50 --no-notify`
4. Then enable Telegram by adding the bot-token and chat-id flags

---

## 🎯 TL;DR (Just Copy & Paste This)

```bash
python sensor_monitor_graphics.py \
  --csv test_data_ordered.csv \
  --bot-token 'YOUR_BOT_TOKEN' \
  --chat-id 'YOUR_CHAT_ID' \
  --max-samples 200 \
  --delay 0.5
```

Run this command, then:
- 🎨 Watch 6 live charts on your screen
- 📱 Get Telegram alerts when smells change
- 📊 See real-time accuracy and confidence metrics
- 🔔 Get notified instantly on your phone
