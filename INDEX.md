# 📚 Smell Platform - Complete Documentation Index

**Version**: 1.0.0  
**Status**: ✅ Production Ready  
**Last Updated**: December 15, 2025

---

## 🎯 Start Here

### New to the Platform?
1. **Read First**: [README.md](README.md) - Complete overview (8.3 KB)
2. **Quick Setup**: [QUICK_START.md](QUICK_START.md) - Get started in 5 minutes (4.9 KB)
3. **Then Try**: `python run.py` - Interactive menu system

### Want to Train Models?
1. **Read First**: [ML_SETUP.md](ML_SETUP.md) - Model training guide (4.8 KB)
2. **Then Run**: `python build_models.py`
3. **Test It**: `python predict.py --num-samples 5`

### Want Real-Time Monitoring?
1. **Read First**: [SENSOR_MONITORING.md](SENSOR_MONITORING.md) - Full monitoring guide (7.0 KB)
2. **Test First**: `python sensor_monitor.py --csv test_data_ordered.csv --no-notify`
3. **Then Deploy**: Setup Telegram with `python get_chat_id.py`

### Need System Details?
1. **Read**: [SETUP.md](SETUP.md) - Complete setup summary (14 KB)

---

## 📖 Documentation Files

### README.md (Main Documentation)
**Size**: 8.3 KB | **Lines**: 240+

**Contains**:
- System overview and features
- Quick start instructions
- File structure and organization
- Model performance table
- All command options
- Data format specification
- Telegram setup instructions
- Use cases and examples
- 50 smell classes list
- Troubleshooting guide
- Requirements and installation

**Read this for**: Complete system understanding

---

### QUICK_START.md (5-Minute Setup)
**Size**: 4.9 KB | **Lines**: 150+

**Contains**:
- Prerequisites checklist
- 3-step quick start
- Bot token (provided)
- Chat ID retrieval instructions
- Testing without notifications
- Enabling full Telegram integration
- Common issues and fixes

**Read this for**: Fast setup without deep dive

---

### ML_SETUP.md (Model Training Guide)
**Size**: 4.8 KB | **Lines**: 160+

**Contains**:
- Data loading and preparation
- Feature extraction process
- Model architecture details
- Training parameters
- Hyperparameter tuning approach
- Accuracy metrics and results
- Model saving and loading
- Retraining instructions
- Performance comparison

**Read this for**: Understanding ML pipeline

---

### SENSOR_MONITORING.md (Real-Time Monitoring)
**Size**: 7.0 KB | **Lines**: 200+

**Contains**:
- Monitoring architecture overview
- Real-time data streaming explained
- Change detection algorithm
- Confidence thresholding system
- Telegram integration details
- Command-line options explained
- Running in different modes
- Performance considerations
- Integration examples
- Troubleshooting tips

**Read this for**: Setting up production monitoring

---

### SETUP.md (This Document)
**Size**: 14 KB | **Lines**: 500+

**Contains**:
- Complete setup summary
- System components overview
- Performance statistics
- Quick start instructions
- Storage structure
- Customization options
- Integration points
- Troubleshooting guide
- Model comparison
- File references
- Next steps
- Production deployment guide

**Read this for**: Complete reference and verification

---

## 🐍 Python Scripts Guide

### Core ML Scripts

#### build_models.py (6.2 KB)
**Purpose**: Train machine learning models

**Key Functions**:
- `load_data()` - Load measurements from pickle files
- `preprocess_data()` - Train/test split and normalization
- `train_models()` - Train 5 different models
- `save_preprocessing_artifacts()` - Save scaler and encoder

**Usage**:
```bash
python build_models.py
```

**Output**: 7 pickle files in `models/` folder

---

#### predict.py (18 KB)
**Purpose**: Make predictions using trained models

**Key Functions**:
- `load_models_and_artifacts()` - Load all models
- `load_test_data()` - Load CSV or pickle data
- `make_predictions()` - Generate predictions with ensemble voting
- `print_results_summary()` - Display accuracy metrics

**Usage**:
```bash
# From pickle (default)
python predict.py --num-samples 5

# From CSV file
python predict.py --csv test_data.csv --num-samples 10
```

**Output**: Individual model predictions + ensemble result

---

#### sensor_monitor.py (13 KB)
**Purpose**: Real-time sensor monitoring with Telegram

**Key Classes**:
- `TelegramNotifier` - Send Telegram messages
- `SensorDataStream` - Read CSV sequentially
- `EnsemblePredictor` - Make predictions
- `SensorMonitorWorkflow` - Orchestrate monitoring

**Usage**:
```bash
# Test mode (no notifications)
python sensor_monitor.py --csv test_data_ordered.csv --no-notify

# With Telegram
python sensor_monitor.py \
  --csv test_data_ordered.csv \
  --bot-token 'TOKEN' \
  --chat-id 'CHAT_ID'
```

**Output**: Real-time predictions with timestamps and confidence

---

### Setup Helper Scripts

#### get_chat_id.py (3.2 KB)
**Purpose**: Retrieve Telegram Chat ID

**Key Functions**:
- `get_telegram_chat_id()` - Fetch Chat ID from bot updates
- `send_test_message()` - Verify Telegram connection

**Usage**:
```bash
python get_chat_id.py
```

**Steps**:
1. Send message to Telegram bot
2. Run script to retrieve Chat ID
3. Copy Chat ID for sensor_monitor.py

---

#### run.py (4.5 KB)
**Purpose**: Interactive menu system

**Menu Options**:
1. Make predictions (CSV/pickle)
2. Train new models
3. Run real-time monitoring (no notifications)
4. Run real-time monitoring (with Telegram)
5. Get Telegram Chat ID
6. Exit

**Usage**:
```bash
python run.py
```

---

### Supporting Scripts

**Other files** (feature_extraction.py, models.py, storage.py, data_models.py, clustering.py, ui_*.py):
- Original Streamlit UI components
- Feature extraction utilities
- Data model definitions
- Storage management
- Clustering functionality

---

## 📊 Data Files Guide

### Training Data

#### measurements.pkl
- **Format**: Python pickle file
- **Contains**: 2,011 Measurement objects
- **Fields**: channels (64), temperature, humidity, label
- **Purpose**: Original training data source

#### classes.pkl
- **Format**: Python pickle file
- **Contains**: Class definitions and metadata
- **Purpose**: Class name mappings

### Testing Data

#### test_data.csv (1.1 MB)
- **Format**: CSV (comma-separated)
- **Rows**: 1,873 samples
- **Columns**: label, temperature, humidity, channel_0 to channel_63
- **Purpose**: Test data export (any order)

#### test_data_ordered.csv (1.1 MB)
- **Format**: CSV (comma-separated)
- **Rows**: 1,873 samples
- **Columns**: label, temperature, humidity, channel_0 to channel_63
- **Purpose**: Test data in original pickle order

**Data Format**:
```
label,temperature,humidity,channel_0,channel_1,...,channel_63
allspice,0.0,0.0,271.22,269.04,...,150.5
almond,0.0,0.0,255.48,306.57,...,160.3
...
```

---

## 🎓 Model Files Guide

### Trained Models (models/ directory)

#### random_forest.pkl (7.9 MB)
- **Algorithm**: Random Forest Classifier
- **Test Accuracy**: 100.0% ✓
- **Hyperparameters**: n_estimators=200, max_depth=20
- **Advantages**: Fast, interpretable, perfect accuracy

#### gradient_boosting.pkl (4.5 MB)
- **Algorithm**: Gradient Boosting Classifier
- **Test Accuracy**: 100.0% ✓
- **Hyperparameters**: n_estimators=150, learning_rate=0.05
- **Advantages**: Perfect accuracy, robust

#### knn.pkl (786 KB)
- **Algorithm**: K-Nearest Neighbors
- **Test Accuracy**: 99.73%
- **Hyperparameters**: n_neighbors=5
- **Advantages**: Fast inference, good accuracy

#### logistic_regression.pkl (28 KB)
- **Algorithm**: Logistic Regression
- **Test Accuracy**: 98.40%
- **Hyperparameters**: max_iter=1000, C=1.0
- **Advantages**: Lightweight, interpretable

#### svm.pkl (1.1 MB)
- **Algorithm**: Support Vector Machine
- **Test Accuracy**: 89.33%
- **Hyperparameters**: kernel='rbf', C=10, gamma='auto'
- **Advantages**: Baseline model

### Preprocessing Artifacts

#### scaler.pkl (2 KB)
- **Type**: StandardScaler from scikit-learn
- **Purpose**: Normalize features (zero mean, unit variance)
- **Used by**: All models (required for consistent predictions)

#### label_encoder.pkl (3.2 KB)
- **Type**: LabelEncoder from scikit-learn
- **Purpose**: Map smell class names to integers and vice versa
- **Classes**: 50 unique smell types

---

## 🔄 Data Flow Diagram

```
📥 INPUT
  ├─ CSV File (test_data.csv)
  │  └─→ Loaded by SensorDataStream
  │      └─→ Features extracted (66 columns)
  │
  └─ Pickle Files (measurements.pkl)
     └─→ Loaded by load_data()
        └─→ Features extracted
            └─→ Normalized by scaler.pkl

🔄 PROCESSING
  ├─ 5 ML Models predict in parallel
  │  ├─ Random Forest → prediction + probability
  │  ├─ Gradient Boosting → prediction + probability
  │  ├─ KNN → prediction + probability
  │  ├─ Logistic Regression → prediction + probability
  │  └─ SVM → prediction + probability
  │
  └─ Ensemble Voting
     ├─ Count votes for each class
     ├─ Select class with most votes
     └─ Calculate confidence (votes / 5)

📊 ANALYSIS
  ├─ Confidence Thresholding
  │  ├─ If confidence ≥ threshold → high confidence
  │  └─ If confidence < threshold → low confidence
  │
  └─ Change Detection
     ├─ Compare current prediction with previous
     ├─ If changed AND high confidence → notify
     └─ Otherwise → silent

📤 OUTPUT
  ├─ Console: Timestamped prediction log
  ├─ Telegram: Notification on smell change
  ├─ File: predictions.csv (optional)
  └─ Log: Change history
```

---

## ⚙️ Configuration Reference

### Command-Line Arguments

#### --csv FILE
- **Purpose**: Load sensor data from CSV file
- **Default**: None (uses pickle data)
- **Example**: `--csv test_data_ordered.csv`

#### --bot-token TOKEN
- **Purpose**: Telegram bot token
- **Default**: None (no notifications)
- **Example**: `--bot-token 'YOUR_BOT_TOKEN'`

#### --chat-id ID
- **Purpose**: Telegram chat ID (user/group ID)
- **Default**: None
- **Example**: `--chat-id '123456789'`

#### --delay SECONDS
- **Purpose**: Delay between samples (simulates real-time)
- **Default**: 1.0
- **Range**: 0.01 to 60.0
- **Example**: `--delay 0.1` (100ms)

#### --confidence 0-1
- **Purpose**: Confidence threshold for notifications
- **Default**: 0.6 (60%)
- **Range**: 0.0 to 1.0
- **Example**: `--confidence 0.8` (stricter)

#### --max-samples NUM
- **Purpose**: Maximum samples to process
- **Default**: All samples
- **Example**: `--max-samples 100`

#### --no-notify
- **Purpose**: Disable Telegram notifications (test mode)
- **Default**: False (notifications enabled if token provided)
- **Example**: `--no-notify`

---

## 🎯 Use Case Examples

### Example 1: Test Model Accuracy
```bash
python predict.py --num-samples 20 --csv test_data_ordered.csv
```
Output: 20 predictions with accuracy summary

### Example 2: Stream Monitoring (5 minutes)
```bash
# 5 sec delay per sample, 60 samples → 5 minutes
python sensor_monitor.py \
  --csv test_data_ordered.csv \
  --delay 5 \
  --max-samples 60 \
  --no-notify
```

### Example 3: Production Monitoring
```bash
python sensor_monitor.py \
  --csv test_data_ordered.csv \
  --bot-token 'YOUR_BOT_TOKEN' \
  --chat-id '123456789' \
  --confidence 0.7 \
  --delay 2 \
  --max-samples -1
```

### Example 4: Strict Confidence Mode
```bash
# Only notify on very confident predictions
python sensor_monitor.py \
  --csv test_data_ordered.csv \
  --bot-token 'TOKEN' \
  --chat-id 'CHAT_ID' \
  --confidence 0.95
```

---

## 🐛 Troubleshooting Guide

### Issue: "ModuleNotFoundError: No module named 'sklearn'"
**Solution**:
```bash
pip install -r requirements.txt
```

### Issue: "FileNotFoundError: models/random_forest.pkl"
**Solution**:
```bash
python build_models.py  # Re-train all models
```

### Issue: "No Telegram notifications received"
**Solution**:
```bash
# Step 1: Get Chat ID
python get_chat_id.py

# Step 2: Verify token
curl https://api.telegram.org/botYOUR_BOT_TOKEN/getMe

# Step 3: Retry with correct parameters
python sensor_monitor.py --bot-token 'TOKEN' --chat-id 'CHAT_ID'
```

### Issue: "Low confidence predictions"
**Solution**:
- Lower threshold: `--confidence 0.5`
- Use only top 2 models: Modify `sensor_monitor.py`
- Verify CSV format matches training data

### Issue: "Slow processing"
**Solution**:
- Reduce delay: `--delay 0.01`
- Reduce samples: `--max-samples 100`
- Check CPU/memory usage

---

## 📈 Performance Benchmarks

### Model Training Time
- Random Forest: ~30 seconds
- Gradient Boosting: ~45 seconds
- KNN: ~1 second
- Logistic Regression: ~2 seconds
- SVM: ~5 seconds
- **Total**: ~1.5 minutes for all models

### Inference Time (Per Sample)
- Random Forest: ~2ms
- Gradient Boosting: ~3ms
- KNN: ~10ms
- Logistic Regression: ~1ms
- SVM: ~2ms
- **Ensemble**: ~20ms total

### Memory Usage
- Models: 15 MB (all loaded in RAM)
- Scaler + Encoder: 5 KB
- Single batch (100 samples): ~10 MB
- **Total**: ~25 MB typical usage

---

## 🔐 Security Notes

### Telegram Token
- Provided token: `YOUR_BOT_TOKEN`
- ⚠️ This is a test/demo token - create your own for production
- Never commit tokens to version control
- Use environment variables in production

### Chat ID
- Obtain via `python get_chat_id.py`
- Keep private (defines notification recipient)
- Don't share publicly

### Data Privacy
- All processing is local (no cloud calls except Telegram)
- Models don't send data anywhere
- CSV files contain test data only

---

## 🚀 Deployment Checklist

- [ ] All models trained and tested
- [ ] CSV data prepared
- [ ] Telegram bot created (own token)
- [ ] Chat ID retrieved via `get_chat_id.py`
- [ ] Tested with `--no-notify` flag
- [ ] Tested with Telegram notifications
- [ ] Verified accuracy on sample data
- [ ] Set appropriate confidence threshold
- [ ] Configured sampling delay
- [ ] Ready for production

---

## 📞 Support Matrix

| Issue | Documentation | Script | Command |
|-------|---|---|---|
| Model training | ML_SETUP.md | build_models.py | `python build_models.py` |
| Predictions | README.md | predict.py | `python predict.py --num-samples 5` |
| Real-time monitoring | SENSOR_MONITORING.md | sensor_monitor.py | `python sensor_monitor.py --no-notify` |
| Telegram setup | QUICK_START.md | get_chat_id.py | `python get_chat_id.py` |
| Interactive mode | README.md | run.py | `python run.py` |
| System overview | README.md | - | - |
| Setup details | SETUP.md | - | - |

---

## 📚 Learning Path

### For Users
1. README.md (main overview)
2. QUICK_START.md (get started)
3. Try: `python run.py`
4. SENSOR_MONITORING.md (if monitoring needed)

### For Developers
1. SETUP.md (system architecture)
2. ML_SETUP.md (model training)
3. Source code: build_models.py → predict.py → sensor_monitor.py
4. Extend as needed

### For DevOps/Operations
1. SETUP.md (complete reference)
2. QUICK_START.md (deployment)
3. SENSOR_MONITORING.md (running in production)
4. Troubleshooting section

---

## 🎯 Version History

| Version | Date | Changes |
|---------|------|---------|
| 1.0.0 | Dec 15, 2025 | Initial release with full ML pipeline and Telegram integration |

---

## 📄 File Locations

All files in: `smell_platform/`

```
.
├── 📖 Documentation (21 KB)
│   ├── README.md (8.3 KB)
│   ├── QUICK_START.md (4.9 KB)
│   ├── ML_SETUP.md (4.8 KB)
│   ├── SENSOR_MONITORING.md (7.0 KB)
│   ├── SETUP.md (14 KB)
│   └── INDEX.md (this file)
│
├── 🐍 Scripts (80 KB, 18 files)
│   ├── build_models.py
│   ├── predict.py
│   ├── sensor_monitor.py
│   ├── get_chat_id.py
│   └── [14 more files]
│
├── 🤖 Models (15 MB, 7 files)
│   └── models/
│       ├── random_forest.pkl
│       ├── gradient_boosting.pkl
│       ├── knn.pkl
│       ├── logistic_regression.pkl
│       ├── svm.pkl
│       ├── scaler.pkl
│       └── label_encoder.pkl
│
└── 📊 Data (2.3 MB)
    ├── test_data.csv (1.1 MB)
    ├── test_data_ordered.csv (1.1 MB)
    └── smell_data/
        ├── measurements.pkl
        └── classes.pkl
```

---

**Ready to Start?**

1. **Quick**: `python run.py`
2. **Testing**: `python predict.py --num-samples 5`
3. **Monitoring**: `python sensor_monitor.py --csv test_data_ordered.csv --no-notify`
4. **Production**: See QUICK_START.md

---

*Last Updated: December 15, 2025*  
*Status: ✅ Production Ready*  
*Version: 1.0.0*
