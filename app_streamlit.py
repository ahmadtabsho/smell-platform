# smell_platform/app_streamlit.py

import streamlit as st
import numpy as np
import pandas as pd
from sklearn.decomposition import PCA
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
import matplotlib.pyplot as plt
from pathlib import Path
import os

from data_models import new_measurement, new_smell_class
from feature_extraction import build_feature_vector
from models import train_model, save_model, load_model
from clustering import SmellClusterManager
from storage import InMemoryStorage, MODEL_FILE
import time
from pathlib import Path
from ui_data import render as render_data_tab
from ui_analysis import render as render_analysis_tab
from ui_train import render as render_train_tab
from ui_predict import render as render_predict_tab
from ui_classes import render as render_classes_tab
from ui_live import render as render_live_tab



st.set_page_config(page_title="Smell Platform", layout="wide")

# -------------------------------------------------------------------
# Paths: project root + smell-net dataset (relative, no hard-coded abs path)
# -------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent  # project root: .../smellControl
SMELLNET_CSV = BASE_DIR / "smellnet_dataset.csv"
print(f"[app_streamlit] BASE_DIR: {BASE_DIR}, SMELLNET_CSV: {SMELLNET_CSV}")
storage = InMemoryStorage()
cluster_manager = SmellClusterManager()


@st.cache_data
def load_simulated_sensor_feed():
    """
    Sensörden canlı veri geliyormuş gibi kullanacağımız feed.
    Burada smellnet_dataset.csv'yi kullanıyoruz.
    """
    if not SMELLNET_CSV.exists():
        return None

    df = pd.read_csv(SMELLNET_CSV)

    # Sıcaklık / nem kolonları varsa yakalamaya çalış
    temp_cols = [c for c in df.columns if "temp" in c.lower()]
    hum_cols = [c for c in df.columns if "hum" in c.lower()]

    # Yoksa sahte sıcaklık / nem kolonları üret (simülasyon için)
    if not temp_cols:
        df["Temperature"] = 25.0 + 0.5 * np.random.randn(len(df))
        temp_cols = ["Temperature"]
    if not hum_cols:
        df["Humidity"] = 40.0 + 1.0 * np.random.randn(len(df))
        hum_cols = ["Humidity"]

    # Feature kolonları: label / id / sıcaklık / nem dışındaki sayısal kolonlar
    non_feature_cols = set(["label", "class", "true_label", "id", "sample_id"] + temp_cols + hum_cols)
    feature_cols = [c for c in df.columns if c not in non_feature_cols and np.issubdtype(df[c].dtype, np.number)]

    df_features = df.copy()
    df_features["__feature_cols"] = [feature_cols] * len(df_features)
    df_features["__temp_col"] = temp_cols[0]
    df_features["__hum_col"] = hum_cols[0]

    return df_features


# Global state
if "trained_model" not in st.session_state:
    st.session_state.trained_model = None
if "model_info" not in st.session_state:
    st.session_state.model_info = None
if "features_cache" not in st.session_state:
    st.session_state.features_cache = {}  # measurement_id -> feature_vec
if "baseline_channels" not in st.session_state:
    st.session_state.baseline_channels = None
if "smellnet_loaded" not in st.session_state:
    st.session_state.smellnet_loaded = False
if "live_index" not in st.session_state:
    st.session_state.live_index = 0
if "live_buffer" not in st.session_state:
    st.session_state.live_buffer = []  # son N ölçümü görselleştirmek için
if "live_running" not in st.session_state:
    st.session_state.live_running = False



def auto_load_smellnet_dataset():
    """
    smellnet_dataset.csv (hazır feature'lar) dosyasını ölçüm olarak belleğe yükler.

    Her satır:
    - f1..fN feature'larını 64 kanala padleyerek "channels" gibi kullanır
    - sıcaklık / nem 0.0 atanır (bu dataset'te yok)
    - label sütunu ölçüm label'ı olarak alınır (Unknown/NaN -> None)
    - sample_id, group, true_label meta'ya eklenir
    """
    if st.session_state.smellnet_loaded:
        return

    if not SMELLNET_CSV.exists():
        return

    try:
        df = pd.read_csv(SMELLNET_CSV)
    except Exception as e:
        print(f"[auto_load_smellnet_dataset] Failed to read {SMELLNET_CSV}: {e}")
        return

    # f1, f2, ... şeklindeki feature kolonlarını bul
    feat_cols = [c for c in df.columns if c.startswith("f")]
    if not feat_cols:
        print("[auto_load_smellnet_dataset] No feature columns starting with 'f'.")
        return

    for _, row in df.iterrows():
        feat_values = row[feat_cols].values.astype(float)

        # 64 kanala pad et (ilk N feature, geri kalanı 0)
        channels_64 = np.zeros(64, dtype=float)
        n = min(len(feat_values), 64)
        channels_64[:n] = feat_values[:n]

        temp = 0.0
        hum = 0.0

        label_raw = row.get("label", None)
        if pd.isna(label_raw) or str(label_raw) == "Unknown":
            label_val = None
        else:
            label_val = str(label_raw)

        meta = {
            "source": "smellnet_dataset",
            "sample_id": row.get("sample_id", None),
            "group": row.get("group", None),
            "true_label": row.get("true_label", None),
        }

        m = new_measurement(channels_64, temp, hum, label=label_val, meta=meta)
        storage.add_measurement(m)

    ms = storage.list_measurements()
    if st.session_state.baseline_channels is None and ms:
        st.session_state.baseline_channels = ms[0].channels

    st.session_state.smellnet_loaded = True
    print(f"[auto_load_smellnet_dataset] Loaded {len(ms)} measurements from {SMELLNET_CSV}")


def load_trained_model_if_exists():
    """Kayıtlı bir model varsa diskte, onu yükler."""
    if os.path.exists(MODEL_FILE) and st.session_state.trained_model is None:
        try:
            st.session_state.trained_model = load_model(MODEL_FILE)
            print("[app_streamlit] Mevcut model yüklendi.")
        except Exception as e:
            print(f"[app_streamlit] Model yüklenemedi: {e}")


def push_one_live_sample(df_feed, buffer_size: int):
    """Canlı akışta tek bir ölçüm ekler ve live_buffer'ı günceller."""
    # Döngüsel index
    idx = st.session_state.live_index % len(df_feed)
    row = df_feed.iloc[idx]

    feature_cols = row["__feature_cols"]
    temp_col = row["__temp_col"]
    hum_col = row["__hum_col"]

    # 64 kanal gibi davranmak için: feature'ları 64 uzunluğa pad et (gerekirse)
    raw_features = row[feature_cols].values.astype(float)
    if raw_features.shape[0] < 64:
        padded = np.zeros(64, dtype=float)
        padded[:raw_features.shape[0]] = raw_features
        channels_64 = padded
    else:
        channels_64 = raw_features[:64]

    temp = float(row[temp_col])
    hum = float(row[hum_col])

    # Label varsa, yoksa Unknown
    possible_label_cols = ["label", "class", "true_label"]
    label_val = None
    for colname in possible_label_cols:
        if colname in df_feed.columns:
            val = row[colname]
            if isinstance(val, str) and val.strip() != "":
                label_val = val
                break

    m = new_measurement(
        channels=channels_64,
        temperature=temp,
        humidity=hum,
        label=label_val,
        meta={"source": "simulated_sensor", "row_index": int(idx)}
    )
    storage.add_measurement(m)

    # buffer'a ekle
    st.session_state.live_buffer.append({
        "time": m.timestamp,
        "label": m.label if m.label is not None else "Unknown",
        "temp": m.temperature,
        "hum": m.humidity,
    })
    # buffer'ı sabit boyutta tut
    if len(st.session_state.live_buffer) > buffer_size:
        st.session_state.live_buffer = st.session_state.live_buffer[-buffer_size:]

    st.session_state.live_index += 1

    return {
        "idx": idx,
        "label": label_val if label_val is not None else "Unknown"
    }


# initialize model + dataset
load_trained_model_if_exists()
auto_load_smellnet_dataset()

st.title("🌫️ Smell Platform – Parametre Bağımsız Koku Analiz Sistemi")

tabs = st.tabs([
    "1️⃣ Veri / Ölçüm",
    "2️⃣ Analiz (PCA / LDA / Radar)",
    "3️⃣ Model Eğitme",
    "4️⃣ Tahmin & Koku Önerisi",
    "5️⃣ Sınıf Yönetimi",
    "6️⃣ Canlı Sensör Akışı (Simülasyon)",
])



# 1) Veri / Ölçüm
render_data_tab(tabs[0], storage, SMELLNET_CSV, BASE_DIR)

# 2) Analiz (PCA / LDA / Radar)
render_analysis_tab(tabs[1], storage)

# 3) Model Eğitme
render_train_tab(tabs[2], storage)

# 4) Tahmin & Koku Önerisi
render_predict_tab(tabs[3], storage, cluster_manager)

# 5) Sınıf Yönetimi
render_classes_tab(tabs[4], storage)

# 6) Canlı Sensör Akışı (Simülasyon)
render_live_tab(tabs[5], storage, SMELLNET_CSV)
