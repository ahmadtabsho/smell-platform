# Smell Platform - Machine Learning Models Setup

## Overview
Successfully built, trained, and deployed a complete machine learning pipeline for smell classification using 50 different smell classes.

## What Was Created

### 1. **build_models.py** - Model Training Script
Trains 5 different ML algorithms on the smell dataset:
- **Random Forest** - Test Accuracy: 100%
- **Gradient Boosting** - Test Accuracy: 100%
- **Logistic Regression** - Test Accuracy: 98.40%
- **K-Nearest Neighbors (KNN)** - Test Accuracy: 99.73%
- **Support Vector Machine (SVM)** - Test Accuracy: 89.33%

**Features:**
- Loads data from `smell_data/measurements.pkl` and `smell_data/classes.pkl`
- Extracts 66 features per sample (64 sensor channels + temperature + humidity)
- Splits data into 80% training, 20% testing (1498 train, 375 test samples)
- Normalizes features using StandardScaler
- Encodes labels using LabelEncoder
- Saves all models to `models/` folder

**Usage:**
```bash
python build_models.py
```

### 2. **predict.py** - Ensemble Prediction Script
Makes predictions using all trained models with ensemble voting:

**Features:**
- Loads all 5 trained models
- Reads measurement data from `smell_data/measurements.pkl` OR `test_data.csv`
- Shows individual prediction from each model with confidence scores
- Combines predictions using majority voting (ensemble)
- Displays ensemble confidence (% of models agreeing)
- Compares with true labels if available
- Saves results to `predictions.csv`
- Calculates accuracy when true labels are available

**Usage:**
```bash
# Use default pickle data
python predict.py

# Specify number of samples
python predict.py --num-samples 5

# Use CSV file with test data
python predict.py --csv test_data.csv

# CSV with specific number of samples
python predict.py --csv test_data.csv --num-samples 20
```

## Data Structure

### Input Data
- **measurements.pkl**: List of 2011 `Measurement` objects
  - Each contains: 64 sensor channels, temperature, humidity, label
  - 1873 samples with valid labels (50 smell classes)
  - 138 samples with None labels (excluded from training)

- **test_data.csv**: CSV file with 1873 labeled samples (1.1 MB)
  - Columns: label, temperature, humidity, channel_0 to channel_63
  - Ready to use for batch predictions
  - Alternative to pickle format

### Output Data
- **models/**: Folder containing all trained models and preprocessing artifacts
  - `random_forest.pkl` - Best performer (100% test accuracy)
  - `gradient_boosting.pkl` - Best performer (100% test accuracy)
  - `knn.pkl` - Second best (99.73% test accuracy)
  - `logistic_regression.pkl` - Good performer (98.40% test accuracy)
  - `svm.pkl` - Decent performer (89.33% test accuracy)
  - `scaler.pkl` - StandardScaler for feature normalization
  - `label_encoder.pkl` - LabelEncoder for smell class mapping

- **predictions.csv**: Prediction results with:
  - Sample index
  - Ensemble prediction
  - Individual model predictions
  - Confidence scores

## Smell Classes (50 total)
allspice, almond, angelica, apple, asparagus, avocado, banana, brazil_nut, broccoli, brussel_sprouts, cabbage, cashew, cauliflower, chamomile, chervil, chestnuts, chives, cinnamon, cloves, coriander, cumin, dill, garlic, ginger, hazelnut, kiwi, lemon, mandarin_orange, mango, mint, mugwort, mustard, nutmeg, oregano, peach, peanuts, pear, pecans, pili_nut, pineapple, pistachios, potato, radish, saffron, star_anise, strawberry, sweet_potato, tomato, turnip, walnuts

## How Ensemble Voting Works

1. Each model makes an independent prediction
2. Majority voting selects the most common prediction
3. Ensemble confidence = (number of models voting for prediction) / (total models)
   - 5/5 = 100% confidence (perfect agreement)
   - 3/5 = 60% confidence (majority agreement)
   - 4/5 = 80% confidence (strong agreement)

## Example Predictions

Sample #1:
- Random Forest: allspice (100% confidence)
- Gradient Boosting: allspice (100% confidence)
- SVM: allspice (58.95% confidence)
- Logistic Regression: allspice (93.19% confidence)
- KNN: allspice (100% confidence)
- **Ensemble Result: allspice (100% confidence - 5/5 models agree)**

## Key Features

✓ Automatic feature scaling for consistent model inputs
✓ Label encoding for categorical smell classes
✓ Train/test split with stratification to maintain class distribution
✓ Detailed classification reports with precision/recall/F1-scores
✓ Ensemble voting for robust predictions
✓ Pickle serialization for model portability
✓ CSV export of predictions for further analysis

## Next Steps

You can now:
1. Make predictions on new measurements using the trained models
2. Add new smell classes by retraining
3. Evaluate model performance on test data
4. Fine-tune hyperparameters for better accuracy
5. Deploy models to production environments
