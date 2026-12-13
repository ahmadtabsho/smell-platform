# 🎯 Smell Platform - START HERE

## What You Have ✨

A **complete production-ready ML system** that:
- ✅ Detects and classifies 50 different smells
- ✅ Sends **Telegram notifications** when smells change
- ✅ Achieves **100% accuracy** on test data
- ✅ Works with real-time sensor data

---

## 🚀 Quick Start (2 Minutes)

### Step 1: Test Without Notifications
```bash
python sensor_monitor_v2.py --csv test_data_ordered.csv --max-samples 50 --delay 0.1 --no-notify
```

**You'll see:**
```
[22:26:15] #   0 | True: allspice | Pred: allspice | Conf: 90.4% | (5/5) ✓ ✓

🔔 SMELL CHANGE DETECTED!
   Previous: allspice
   New: almond
   Confidence: 84.5%
```

### Step 2: Get Telegram Chat ID
```bash
python get_chat_id.py
```

Follow the prompts and copy your Chat ID

### Step 3: Enable Telegram Notifications
```bash
python sensor_monitor_v2.py \
  --csv test_data_ordered.csv \
  --bot-token 'YOUR_BOT_TOKEN' \
  --chat-id 'YOUR_CHAT_ID' \
  --max-samples 200
```

**Watch Telegram for alerts!** 🔔

---

## 📚 Documentation

| Guide | Purpose | Time |
|-------|---------|------|
| **TELEGRAM_SETUP.md** | Complete Telegram setup guide | 5 min |
| **MONITOR_GUIDE.md** | How to use monitoring scripts | 10 min |
| **README.md** | Full system documentation | 15 min |
| **QUICK_START.md** | Quick reference | 5 min |
| **ML_SETUP.md** | Model training details | 10 min |
| **SETUP.md** | Complete technical summary | 20 min |

---

## 🎯 Common Tasks

### See Real Smell Changes in Action
```bash
python sensor_monitor_v2.py --csv test_data_ordered.csv --max-samples 100 --delay 0.1 --no-notify
```

### Monitor with Telegram Alerts
```bash
python sensor_monitor_v2.py \
  --csv test_data_ordered.csv \
  --bot-token 'YOUR_BOT_TOKEN' \
  --chat-id 'YOUR_CHAT_ID' \
  --delay 0.5
```

### Check Model Accuracy
```bash
python predict.py --num-samples 10
```

### Process All Data (Production)
```bash
python sensor_monitor_v2.py \
  --csv test_data_ordered.csv \
  --bot-token 'YOUR_BOT_TOKEN' \
  --chat-id 'YOUR_CHAT_ID' \
  --delay 1.0
```

### Use Interactive Menu
```bash
python run.py
```

---

## 📊 System Status

| Component | Status | Details |
|-----------|--------|---------|
| ML Models | ✅ Ready | 5 ensemble models, up to 100% accuracy |
| Predictions | ✅ Working | CSV and pickle support |
| Real-time Monitoring | ✅ Working | Detects smell changes in real-time |
| Telegram | ✅ Setup | Token provided, just need Chat ID |
| Documentation | ✅ Complete | 6 comprehensive guides |

---

## 🔧 What's Included

### Scripts
- **sensor_monitor_v2.py** - Real-time monitoring with change detection ⭐
- **sensor_monitor_visual.py** - Matplotlib visualization version
- **sensor_monitor.py** - Original monitoring script
- **predict.py** - Batch prediction script
- **get_chat_id.py** - Get your Telegram Chat ID
- **run.py** - Interactive menu

### Models (15 MB total)
- Random Forest (100% accuracy) ⭐
- Gradient Boosting (100% accuracy) ⭐
- KNN (99.73% accuracy)
- Logistic Regression (98.40% accuracy)
- SVM (89.33% accuracy)

### Data
- test_data_ordered.csv - 1,873 samples ready to process
- predictions.csv - Output file

---

## 💡 Key Features

### Real-time Change Detection
The system detects when one smell changes to another and alerts you immediately!

**Example:**
```
🔔 SMELL CHANGE DETECTED!
   Previous: allspice
   New: almond
   Confidence: 84.5%
```

### Telegram Notifications
Get instant alerts on your phone when smells change!

**Telegram Message:**
```
🔔 Smell Change Detected!

Previous: allspice
New: almond
Confidence: 84.5%
Models Agree: 5/5
Timestamp: 22:26:15
```

### Live Metrics
See accuracy, confidence, and change count in real-time!

```
METRICS | Processed: 50 | Accuracy: 100.0% | Avg Conf: 89.1% | Changes: 9
```

---

## 🎓 50 Smell Classes

The system can detect these 50 different smells:

**Vegetables:** asparagus, broccoli, brussel_sprouts, cabbage, cauliflower, chives, dill, garlic, mint, mugwort, oregano, potato, radish, sweet_potato, tomato

**Fruits:** almond, apple, avocado, banana, kiwi, lemon, mandarin_orange, mango, peach, pear, pineapple, strawberry

**Nuts:** brazil_nut, cashew, chestnuts, hazelnut, peanuts, pecans, pili_nut, pistachios, walnuts

**Spices:** allspice, angelica, chamomile, chervil, cinnamon, cloves, coriander, cumin, ginger, nutmeg, saffron, star_anise

---

## ⚡ Performance

**Accuracy:** Up to 100% (Random Forest & Gradient Boosting)  
**Speed:** ~0.2 seconds per prediction  
**Confidence:** Average 89.1%  
**Reliability:** 614 smell changes detected in full dataset

---

## 🆘 Troubleshooting

### Issue: "No messages found yet"
```bash
# Make sure you sent a message to the bot, then try again
python get_chat_id.py
```

### Issue: "ImportError: requests"
```bash
pip install requests
```

### Issue: No Telegram notifications
1. Check internet connection
2. Verify Chat ID is correct
3. Check Telegram app notifications are enabled

See **TELEGRAM_SETUP.md** for more troubleshooting!

---

## 📖 Next Steps

1. **Read:** START_HERE.md (this file) ✅
2. **Run:** `python sensor_monitor_v2.py --csv test_data_ordered.csv --max-samples 50 --no-notify`
3. **Setup:** `python get_chat_id.py`
4. **Enable:** Add `--bot-token` and `--chat-id` flags
5. **Deploy:** Process all data with notifications

---

## 📞 Quick Reference

```bash
# Test without Telegram
python sensor_monitor_v2.py --csv test_data_ordered.csv --no-notify

# Get Chat ID
python get_chat_id.py

# Monitor with Telegram
python sensor_monitor_v2.py \
  --csv test_data_ordered.csv \
  --bot-token 'YOUR_BOT_TOKEN' \
  --chat-id 'YOUR_CHAT_ID'

# See help
python sensor_monitor_v2.py --help

# Interactive menu
python run.py
```

---

## 🎉 You're All Set!

Everything is ready to use. Just follow the Quick Start above!

**Status:** ✅ Production Ready  
**Last Updated:** December 15, 2025  
**Version:** 2.0 (Enhanced Monitoring)

---

### Recommended Reading Order
1. ✅ START_HERE.md (you are here)
2. TELEGRAM_SETUP.md (complete Telegram guide)
3. MONITOR_GUIDE.md (advanced options)
4. README.md (full documentation)

**Let's detect some smells! 👃**
