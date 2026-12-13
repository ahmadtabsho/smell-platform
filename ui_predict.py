# smell_platform/ui_predict.py

import streamlit as st
import numpy as np
import pandas as pd

from feature_extraction import build_feature_vector


def render(tab, storage, cluster_manager):
    """4️⃣ Tahmin & Koku Önerisi sekmesi UI'si"""
    with tab:
        st.header("Tahmin & Koku Önerisi")

        ms = storage.list_measurements()
        if not ms:
            st.info("Önce veri eklemen gerekiyor.")
            return

        if st.session_state.trained_model is None:
            st.warning("Henüz eğitilmiş model yok. Önce 'Model Eğitme' sekmesinde model eğit.")
            return

        measurement_ids = [m.id for m in ms]
        selected_id = st.selectbox("Tahmin etmek istediğin ölçüm:", measurement_ids)
        m = next(m for m in ms if m.id == selected_id)

        st.write(f"Seçilen ölçüm label: {m.label}, temp={m.temperature}, hum={m.humidity}")

        if st.session_state.baseline_channels is None:
            st.session_state.baseline_channels = m.channels

        fv, dbg = build_feature_vector(
            m.channels,
            m.temperature,
            m.humidity,
            st.session_state.baseline_channels
        )

        model = st.session_state.trained_model

        # Tahmin + olasılıklar
        try:
            probs = model.predict_proba(fv.reshape(1, -1))[0]
            classes = model.classes_
            top_idx = int(np.argmax(probs))
            top_class = classes[top_idx]
            top_conf = probs[top_idx]
        except Exception:
            pred = model.predict(fv.reshape(1, -1))[0]
            top_class = pred
            top_conf = 1.0
            classes = np.array([pred])
            probs = np.array([1.0])

        st.write(f"📌 Önerilen koku: **{top_class}** (güven: {top_conf:.2f})")

        threshold = st.slider("Tanıma eşiği (confidence)", 0.0, 1.0, 0.7, 0.05)

        if top_conf >= threshold and top_class != "Unknown":
            st.success(f"Koku tanındı: **{top_class}**")
            # İstersen burada sınıf olasılıklarını da tablo/grafik yapabilirsin
            probs_df = pd.DataFrame({
                "class": classes,
                "probability": probs
            }).sort_values("probability", ascending=False)
            st.markdown("#### Sınıf Olasılıkları")
            st.dataframe(probs_df)
        else:
            st.warning("Koku model tarafından güvenle tanınamadı. Unknown olarak işleniyor...")

            # Unknown measurement'lar için clustering
            unknown_features = []
            unknown_ids = []
            for mm in ms:
                if mm.label is None or mm.label == "Unknown":
                    fv_u, _ = build_feature_vector(
                        mm.channels,
                        mm.temperature,
                        mm.humidity,
                        st.session_state.baseline_channels
                    )
                    unknown_features.append(fv_u)
                    unknown_ids.append(mm.id)

            if len(unknown_features) >= 2:
                X_unknown = np.vstack(unknown_features)
                info = cluster_manager.fit_clusters(X_unknown)
                st.write("Kümeleme info:", info)

                cid, y_name = cluster_manager.predict_cluster_label(fv)
                st.info(f"Bu ölçüm {y_name} geçici sınıfına atanabilir.")

                if st.button(f"Bu ölçümü {y_name} olarak etiketle"):
                    m.label = y_name
                    storage.add_measurement(m)
                    st.success(
                        f"Ölçüm {y_name} olarak güncellendi. "
                        "Sınıf yönetimi sekmesinden yeniden adlandırabilirsin."
                    )
            else:
                st.info("Unknown veri sayısı kümeleme için yeterli değil (en az 2 gerekli).")
