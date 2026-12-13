# smell_platform/ui_live.py

import streamlit as st
import numpy as np
import pandas as pd
from pathlib import Path
import time


@st.cache_data
def load_simulated_sensor_feed(SMELLNET_CSV: Path):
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
    feature_cols = [
        c for c in df.columns
        if c not in non_feature_cols and np.issubdtype(df[c].dtype, np.number)
    ]

    df_features = df.copy()
    df_features["__feature_cols"] = [feature_cols] * len(df_features)
    df_features["__temp_col"] = temp_cols[0]
    df_features["__hum_col"] = hum_cols[0]

    return df_features


def push_one_live_sample(df_feed, storage, buffer_size: int):
    """Canlı akışta tek bir ölçüm ekler ve live_buffer'ı günceller."""
    from data_models import new_measurement  # local import, döngüden kaçınalım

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


def render(tab, storage, SMELLNET_CSV: Path):
    """6️⃣ Canlı Sensör Akışı (Simülasyon) sekmesi UI'si"""
    with tab:
        st.header("Canlı Sensör Akışı (Simülasyon)")

        st.markdown("""
        Bu sekmede, gerçek sensörden veri geliyormuş gibi **smellnet_dataset.csv** içindeki verileri
        canlı akış şeklinde işliyoruz.

        - Akışı **başlat** dediğinde belirli aralıklarla yeni satır sensörden gelmiş gibi işlenir,
        - Eklenen veriler **ölçüm deposuna** kaydedilir, böylece diğer sekmeler (Analiz, Model, Tahmin) bunları kullanabilir,
        - Son N ölçümün anlık değişimini grafiklerle izleyebilirsin.
        """)

        df_feed = load_simulated_sensor_feed(SMELLNET_CSV)
        if df_feed is None:
            st.error("Simülasyon için smellnet_dataset.csv bulunamadı. Lütfen proje köküne bu dosyayı ekleyin.")
            return

        st.success(f"Simüle edilecek toplam satır: {len(df_feed)}")

        # Kaç ölçüm tutacağımız (görselleştirme için)
        buffer_size = st.slider("Grafikte tutulacak son ölçüm sayısı", 10, 200, 50, 10)

        col_live1, col_live2 = st.columns([1, 2])

        with col_live1:
            st.subheader("Sensör Kontrolleri")

            start = st.button("▶️ Akışı Başlat")
            stop = st.button("⏹ Akışı Durdur")

            if start:
                st.session_state.live_running = True
            if stop:
                st.session_state.live_running = False

            if st.session_state.live_running:
                info = push_one_live_sample(df_feed, storage, buffer_size)
                st.success(f"Yeni ölçüm eklendi. Index: {info['idx']}, label: {info['label']}")
                st.caption("Akış devam ediyor... Durdurmak için 'Akışı Durdur' butonuna bas.")
                time.sleep(0.5)
                st.rerun()
            else:
                st.info("Akış durduruldu. Başlatmak için 'Akışı Başlat' butonuna tıkla.")

        with col_live2:
            st.subheader("Anlık Değişimi İzle")

            if not st.session_state.live_buffer:
                st.info("Henüz canlı akıştan veri eklenmedi. Akışı başlatarak ölçüm toplamaya başlayabilirsin.")
                return

            buf_df = pd.DataFrame(st.session_state.live_buffer)

            # Zaman eksenine göre sıralayalım
            buf_df = buf_df.sort_values("time")

            # Sıcaklık / nem için line chart
            st.markdown("**Sıcaklık ve Nem Zaman Serisi**")
            temp_hum_df = buf_df[["time", "temp", "hum"]].set_index("time")
            st.line_chart(temp_hum_df)

            # Label dağılımı (hangi kokular daha çok gelmiş)
            st.markdown("**Son ölçümlerde sınıf dağılımı**")
            class_counts = buf_df["label"].value_counts().rename_axis("label").reset_index(name="count")
            st.bar_chart(class_counts.set_index("label"))

            # Son gelen örneğin özet bilgisi
            last_row = buf_df.iloc[-1]
            st.markdown("**Son gelen ölçüm**")
            st.write({
                "time": str(last_row["time"]),
                "label": last_row["label"],
                "temp": round(float(last_row["temp"]), 2),
                "hum": round(float(last_row["hum"]), 2),
            })
