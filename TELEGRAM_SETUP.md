# 🔔 Complete Telegram Setup Guide

## Current Status
✅ Your Telegram bot token: `YOUR_BOT_TOKEN`  
✅ Test message received successfully  
⏳ Chat ID needed (last step)

## Step-by-Step Setup

### Step 1: Get Your Chat ID (One-time Setup)

**Open Terminal and Run:**
```bash
python get_chat_id.py
```

**What it does:**
- Connects to your Telegram bot
- Shows recent messages from the bot
- Displays your Chat ID
- Sends you a test notification

**Example Output:**
```
Retrieving your Telegram Chat ID...
Messages found:
  ID: 123456789 | From: YourName | Message: /start
✓ Chat ID: 123456789
```

Copy your Chat ID (e.g., `123456789`)

### Step 2: Run Monitoring with Notifications

**Replace `YOUR_CHAT_ID` with the actual ID from Step 1:**

```bash
python sensor_monitor_v2.py \
  --csv test_data_ordered.csv \
  --bot-token 'YOUR_BOT_TOKEN' \
  --chat-id '123456789' \
  --max-samples 200 \
  --delay 0.5
```

### Step 3: Watch Telegram for Alerts! 🔔

When a smell changes, you'll get a message like:

```
🔔 Smell Change Detected!

Previous: allspice
New: almond
Confidence: 84.5%
Models Agree: 5/5
Timestamp: 22:26:16
```

---

## Complete Example Commands

### Test WITHOUT Telegram (Verify System Works)
```bash
python sensor_monitor_v2.py \
  --csv test_data_ordered.csv \
  --max-samples 50 \
  --delay 0.1 \
  --no-notify
```

Expected: See smell changes in console

---

### WITH Telegram (Replace Chat ID)
```bash
python sensor_monitor_v2.py \
  --csv test_data_ordered.csv \
  --bot-token 'YOUR_BOT_TOKEN' \
  --chat-id '123456789' \
  --delay 0.5 \
  --max-samples 200
```

Expected: Smell changes in console + Telegram notifications

---

### Production Mode (Process All Data)
```bash
python sensor_monitor_v2.py \
  --csv test_data_ordered.csv \
  --bot-token 'YOUR_BOT_TOKEN' \
  --chat-id '123456789' \
  --delay 1.0
```

---

## Troubleshooting

### Problem: `ImportError: No module named 'requests'`
```bash
pip install requests
```

### Problem: "Error: 401 Unauthorized" (Telegram)
- ❌ Wrong bot token
- ✅ Check: `YOUR_BOT_TOKEN`

### Problem: "No messages found yet"
1. Check your Telegram bot
2. Send a message to the bot (any message)
3. Wait 1-2 seconds
4. Run `python get_chat_id.py` again

### Problem: Chat ID not showing
1. Make sure you messaged the bot
2. Try: `python get_chat_id.py` again
3. Verify internet connection

### Problem: No Telegram notifications
- Check Chat ID is correct (from Step 1)
- Check internet connection
- Verify notifications aren't muted
- Check Telegram app is open

---

## Understanding the Output

### Console Output Format:
```
[22:26:15] #   0 | True: allspice | Pred: allspice | Conf: 90.4% | (5/5) ✓ ✓
           │     │   │         │  │           │         │       │     │ │
        Time│Sample  │True Smell  │     Predicted    Confidence   Models  │Prediction
              │                                                         All agree
              Accuracy
              ✓ = Correct
              ✗ = Wrong
```

### Telegram Notification Format:
```
🔔 Smell Change Detected!

Previous: allspice       ← Old smell
New: almond             ← New smell
Confidence: 84.5%       ← How confident the model is
Models Agree: 5/5       ← All 5 models agree
Timestamp: 22:26:15     ← When change detected
```

---

## Telegram Bot Info

**Your Bot Token:** `YOUR_BOT_TOKEN`

This is like a password for your bot. Keep it secret!

**What the Bot Does:**
- Sends you alerts when smells change
- Includes prediction confidence
- Shows timestamps
- Tells you how many models agreed

---

## Advanced Options

### Adjust Notification Frequency
```bash
# Only notify for high confidence (fewer alerts)
python sensor_monitor_v2.py \
  --confidence 0.8 \
  --bot-token 'YOUR_BOT_TOKEN' \
  --chat-id '123456789'
```

### Slow Down for Real-time Feel
```bash
# Simulate real sensor (1-2 seconds per sample)
python sensor_monitor_v2.py \
  --delay 1.0 \
  --bot-token 'YOUR_BOT_TOKEN' \
  --chat-id '123456789'
```

### Speed Up for Testing
```bash
# Process quickly (10ms per sample)
python sensor_monitor_v2.py \
  --delay 0.01 \
  --max-samples 100 \
  --bot-token 'YOUR_BOT_TOKEN' \
  --chat-id '123456789'
```

---

## Testing Checklist

- [ ] Bot token is correct: `YOUR_BOT_TOKEN`
- [ ] Chat ID retrieved from `python get_chat_id.py`
- [ ] Test message received in Telegram ✅
- [ ] Test without notifications: `--no-notify` flag
- [ ] With notifications: Added `--bot-token` and `--chat-id`
- [ ] Received smell change alert on Telegram 🎉

---

## Quick Reference

| Task | Command |
|------|---------|
| Get Chat ID | `python get_chat_id.py` |
| Test system | `python sensor_monitor_v2.py --csv test_data_ordered.csv --max-samples 50 --no-notify` |
| Start monitoring | `python sensor_monitor_v2.py --csv test_data_ordered.csv --bot-token 'TOKEN' --chat-id 'ID'` |
| Help | `python sensor_monitor_v2.py --help` |

---

## Success Indicators ✅

When everything works, you'll see:

**In Console:**
```
🔔 SMELL CHANGE DETECTED!
   Previous: allspice
   New: almond
   Confidence: 84.5%
```

**In Telegram:**
A message appears instantly with the same information!

---

**Status:** ✅ Ready to Deploy  
**Next:** Run `python get_chat_id.py` to get your Chat ID, then enable notifications!
