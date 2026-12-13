# smell_platform/ui_data.py

import streamlit as st
import pandas as pd
from pathlib import Path

from data_models import new_measurement


def render(tab, storage, SMELLNET_CSV: Path, BASE_DIR: Path):
    """1️⃣ Veri / Ölçüm sekmesi UI'si"""
    with tab:
        st.header("Veri / Ölçüm Yükleme")

        # Eğer demo dataset yüklenmişse bilgi ver
        if st.session_state.get("smellnet_loaded", False):
            st.info(f"Demo dataset yüklendi: `{SMELLNET_CSV.relative_to(BASE_DIR)}`")

        st.markdown("""
        Buradan:
        - Varsayılan olarak smell-net dataset'i otomatik yüklendi (**smellnet_dataset.csv**),
        - Ek olarak Smell Board'tan aldığın CSV’leri de yükleyebilirsin (opsiyonel),
        - veya tek ölçüm için manuel 64 kanal + sıcaklık + nem girebilirsin.
        """)

        # ---------------- CSV upload kısmı ----------------
        uploaded = st.file_uploader(
            "CSV yükle (64 kanal + temperature + humidity)",
            type=["csv"]
        )

        if uploaded is not None:
            df = pd.read_csv(uploaded)
            st.write("Örnek veri:")
            st.dataframe(df.head())

            channel_cols = [c for c in df.columns if c.lower().startswith("ch")]
            temp_col = next((c for c in df.columns if "temp" in c.lower()), None)
            hum_col = next((c for c in df.columns if "hum" in c.lower()), None)

            if len(channel_cols) != 64 or temp_col is None or hum_col is None:
                st.error(
                    "64 kanal + temp + humidity formatını bulamadım. "
                    "Lütfen kolon isimlerini CH1..CH64, Temperature, Humidity şeklinde ayarla."
                )
            else:
                label = st.selectbox(
                    "Bu ölçüm setinin etiketi (opsiyonel):",
                    ["None"] + [c.name for c in storage.list_classes()]
                )
                baseline_index = st.number_input(
                    "Baseline için kullanılacak satır index’i",
                    min_value=0,
                    max_value=len(df) - 1,
                    value=0,
                    step=1
                )

                if st.button("Bu CSV'den ölçümleri ekle"):
                    baseline_row = df.iloc[baseline_index]
                    baseline_channels = baseline_row[channel_cols].values.astype(float)
                    st.session_state.baseline_channels = baseline_channels

                    for idx, row in df.iterrows():
                        channels = row[channel_cols].values.astype(float)
                        temp = float(row[temp_col])
                        hum = float(row[hum_col])
                        label_val = None if label == "None" else label
                        m = new_measurement(
                            channels,
                            temp,
                            hum,
                            label=label_val,
                            meta={"source": "csv"}
                        )
                        storage.add_measurement(m)
                    st.success(f"{len(df)} ölçüm eklendi.")

        # ---------------- Kayıtlı ölçümler ----------------
        st.subheader("Kayıtlı ölçümler")
        ms = storage.list_measurements()
        st.write(f"Toplam ölçüm: {len(ms)}")

        if ms:
            st.dataframe(
                pd.DataFrame([{
                    "id": m.id,
                    "time": m.timestamp,
                    "label": m.label,
                    "temp": m.temperature,
                    "hum": m.humidity,
                    "source": (m.meta or {}).get("source", None),
                    "group": (m.meta or {}).get("group", None),
                    "true_label": (m.meta or {}).get("true_label", None),
                } for m in ms]).sort_values("time", ascending=False)
            )
