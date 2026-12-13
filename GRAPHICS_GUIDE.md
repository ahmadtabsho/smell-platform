# 📊 Graphics Visualization Guide

## 🎨 Available Visualization Scripts

Your Smell Platform now includes **3 monitoring scripts** with different visualization options:

| Script | Visualization | Best For |
|--------|---------------|----------|
| **sensor_monitor_v2.py** | Console output | Server/CLI use |
| **sensor_monitor_graphics.py** | Live matplotlib charts | Desktop monitoring ⭐ |
| **sensor_monitor_visual.py** | Enhanced matplotlib | Advanced analytics |

---

## 🚀 Quick Start with Graphics

### Desktop (With Display)
```bash
python sensor_monitor_graphics.py \
  --csv test_data_ordered.csv \
  --bot-token 'YOUR_BOT_TOKEN' \
  --chat-id 'YOUR_CHAT_ID' \
  --max-samples 200 \
  --delay 0.5
```

### Server (Headless)
```bash
# Save charts to file instead of displaying
MPLBACKEND=Agg python sensor_monitor_graphics.py --csv test_data_ordered.csv --max-samples 100
```

---

## 📈 What You'll See

The graphics version displays **6 real-time charts**:

### 1. **Confidence Score Over Time** (Top Left)
- 📊 Line chart showing confidence percentage
- Green shaded area = high confidence (above 60%)
- Red dashed line = confidence threshold
- Updates as samples are processed

### 2. **Current Prediction** (Top Right)
- 🎯 Large box showing the current smell
- Confidence percentage
- True label for comparison
- ✓ CORRECT or ✗ WRONG indicator
- Color coded: Green (correct), Red (wrong)

### 3. **Detected Smell Changes** (Middle)
- 🔄 Timeline of all detected changes
- Shows: "Smell A → Smell B (confidence%)"
- Last 5 changes displayed
- Helps track when smells change

### 4. **Confidence Distribution** (Bottom Left)
- 📊 Histogram of all confidence scores
- Shows how many predictions at each confidence level
- Red line = threshold
- Green area = accepted predictions

### 5. **Accuracy Meter** (Bottom Middle)
- ✅ Current accuracy percentage
- Correct/total predictions ratio
- Color coded: Green (>90%), Orange (70-90%), Red (<70%)

### 6. **Quick Stats** (Bottom Right)
- 📋 Summary information
- Total samples processed
- Average confidence
- Total smell changes detected

---

## 🎯 Example Commands

### Test Without Notifications (Console + Graphics)
```bash
python sensor_monitor_graphics.py --csv test_data_ordered.csv --max-samples 50 --delay 0.1 --no-notify
```
**Result:** See real-time charts and console output simultaneously

### Production Mode (Graphics + Telegram)
```bash
python sensor_monitor_graphics.py \
  --csv test_data_ordered.csv \
  --bot-token 'YOUR_BOT_TOKEN' \
  --chat-id 'YOUR_CHAT_ID' \
  --delay 1.0
```
**Result:** Live charts + Telegram alerts + console updates

### High-Speed Testing (Graphics)
```bash
python sensor_monitor_graphics.py \
  --csv test_data_ordered.csv \
  --max-samples 100 \
  --delay 0.05 \
  --confidence 0.6 \
  --no-notify
```
**Result:** Fast processing with visual feedback

### Full Dataset (Graphics + Notifications)
```bash
python sensor_monitor_graphics.py \
  --csv test_data_ordered.csv \
  --bot-token 'YOUR_BOT_TOKEN' \
  --chat-id 'YOUR_CHAT_ID' \
  --delay 2.0
```
**Result:** Monitor all 1,873 samples with live visualization

---

## 📊 Console Output (While Graphics Run)

```
🔧 Initializing components...
📊 Loading ML models...
📈 Initializing visualization...

================================================================================
🔬 SMELL PLATFORM - REAL-TIME MONITORING WITH VISUALIZATION
================================================================================
📁 CSV File: test_data_ordered.csv
⏱️  Delay: 0.5s per sample
📊 Confidence Threshold: 60%
🔔 Telegram: ENABLED
📈 Visualization: ENABLED
================================================================================

Processing samples... (Watch the visualization window!)

[14:32:15] #   0 | True: allspice           | Pred: allspice           | 90.4% | ✓ ✓
[14:32:16] #   1 | True: allspice           | Pred: allspice           | 92.7% | ✓ ✓
[14:32:16] #   2 | True: allspice           | Pred: allspice           | 90.0% | ✓ ✓
[14:32:17] #   3 | True: allspice           | Pred: allspice           | 93.6% | ✓ ✓
[14:32:17] #   4 | True: allspice           | Pred: allspice           | 89.6% | ✓ ✓
[14:32:18] #   5 | True: almond             | Pred: almond             | 84.5% | ✓ ✓

🔔 SMELL CHANGE! allspice → almond

  ✓ Telegram notification sent

[14:32:18] #   6 | True: almond             | Pred: almond             | 86.2% | ✓ ✓

📊 SUMMARY | Samples: 50 | Accuracy: 100.0% | Changes: 9

================================================================================
✅ MONITORING COMPLETE
================================================================================
Total Samples: 100
Smell Changes: 18
Final Accuracy: 99.5%
Avg Confidence: 87.3%
================================================================================
```

---

## 🎨 Customizing Visualization

### Change Chart Style
Edit line in `sensor_monitor_graphics.py`:
```python
plt.style.use('seaborn-v0_8-darkgrid')  # Options: 'ggplot', 'bmh', 'seaborn-v0_8-whitegrid', etc.
```

### Change Figure Size
```python
self.fig = plt.figure(figsize=(16, 10))  # Change to (20, 12) for bigger charts
```

### Adjust Update Frequency
```python
plt.pause(0.01)  # Change to 0.05 for less frequent updates (faster)
```

---

## 🖥️ System Requirements

### For Graphics Display
- **GUI environment** (Windows, macOS, Linux with display)
- Matplotlib installed: `pip install matplotlib`
- Display driver available

### For Headless (Server)
```bash
# Set backend before running
export MPLBACKEND=Agg
python sensor_monitor_graphics.py --csv test_data_ordered.csv --max-samples 50
```

### For Remote Server
```bash
# Use X11 forwarding
ssh -X user@server.com
python sensor_monitor_graphics.py --csv test_data_ordered.csv
```

---

## 💡 Tips & Tricks

### Performance
- **Slow machine?** Use `--delay 0.05` and `--max-samples 50`
- **Fast machine?** Use `--delay 0.01` for real-time feel
- **Server?** Use `MPLBACKEND=Agg` to avoid display overhead

### Monitoring
- **Keep window open** while processing
- **Watch for color changes** in Current Prediction box
- **Check Telegram** for instant alerts
- **Monitor Accuracy** in bottom-middle meter

### Troubleshooting
- **Matplotlib not found?** `pip install matplotlib`
- **Display error?** Use headless mode: `MPLBACKEND=Agg`
- **Charts not updating?** Try `--delay 0.1` (slower updates)

---

## 📋 Comparison: All 3 Scripts

| Feature | v2 (Console) | Graphics | Visual |
|---------|---|---|---|
| Live charts | ❌ | ✅ | ✅ |
| Smell changes | ✅ | ✅ | ✅ |
| Telegram alerts | ✅ | ✅ | ✅ |
| Console output | ✅ | ✅ | ✅ |
| Metrics summary | ✅ | ✅ | ✅ |
| Server friendly | ✅ | ⚠️ | ⚠️ |
| CPU usage | Low | Medium | Medium |

---

## 🚀 Recommended Usage

**For Desktop Monitoring:**
```bash
python sensor_monitor_graphics.py \
  --csv test_data_ordered.csv \
  --bot-token 'YOUR_BOT_TOKEN' \
  --chat-id 'YOUR_CHAT_ID' \
  --delay 0.5
```

**For Server/Headless:**
```bash
python sensor_monitor_v2.py \
  --csv test_data_ordered.csv \
  --bot-token 'YOUR_BOT_TOKEN' \
  --chat-id 'YOUR_CHAT_ID' \
  --delay 1.0
```

**For Development/Testing:**
```bash
python sensor_monitor_graphics.py \
  --csv test_data_ordered.csv \
  --max-samples 100 \
  --delay 0.1 \
  --no-notify
```

---

## 📊 Key Metrics Explained

- **Confidence**: How sure the model is (0-100%)
- **Accuracy**: % of predictions matching true labels
- **Smell Changes**: Number of times predicted smell changed
- **Models Agree**: How many of 5 models predicted the same thing

---

## 🎯 Next Steps

1. **Try graphics monitoring:**
   ```bash
   python sensor_monitor_graphics.py --csv test_data_ordered.csv --max-samples 50 --no-notify
   ```

2. **Enable Telegram:**
   ```bash
   python sensor_monitor_graphics.py \
     --csv test_data_ordered.csv \
     --bot-token 'YOUR_BOT_TOKEN' \
     --chat-id 'YOUR_CHAT_ID' \
     --max-samples 100
   ```

3. **Watch the charts update** in real-time!

4. **Monitor Telegram** for instant alerts

---

**Status:** ✅ Graphics Visualization Ready  
**Scripts:** 3 monitoring options available  
**Display:** Live charts with real-time updates
