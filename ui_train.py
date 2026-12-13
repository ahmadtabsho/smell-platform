# smell_platform/ui_train.py

import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from feature_extraction import build_feature_vector
from models import train_model, save_model
from storage import MODEL_FILE


def render(tab, storage):
    """3️⃣ Model Eğitme sekmesi UI'si"""
    with tab:
        st.header("Model Eğitme")

        ms = storage.list_measurements()
        if not ms:
            st.info("Önce veri eklemen gerekiyor.")
            return

        # Sadece label'lı ölçümler
        labeled = [m for m in ms if m.label is not None]
        if len(labeled) < 3:
            st.warning("En az 3 label'lı ölçüme ihtiyacımız var.")
        else:
            # Baseline yoksa ilk label'lıyı kullan
            if st.session_state.baseline_channels is None:
                st.session_state.baseline_channels = labeled[0].channels

            X = []
            y = []
            for m in labeled:
                fv, _ = build_feature_vector(
                    m.channels,
                    m.temperature,
                    m.humidity,
                    st.session_state.baseline_channels
                )
                X.append(fv)
                y.append(m.label)
                st.session_state.features_cache[m.id] = fv

            X = np.vstack(X)
            y = np.array(y)

            st.subheader("Model seçimi ve eğitim")

            model_key = st.selectbox(
                "Model seç:",
                ["knn", "random_forest", "svm", "lda", "logreg", "mlp"]
            )

            if st.button("Modeli Eğit"):
                with st.spinner("Eğitiliyor..."):
                    model, info = train_model(X, y, model_key=model_key)
                    st.session_state.trained_model = model
                    st.session_state.model_info = info
                    save_model(model, MODEL_FILE)

                st.success("Model eğitildi! Aşağıda detaylı metrikler ve grafikler gösteriliyor.")

        # --- Eğitilmiş model varsa metrikleri ve grafikleri göster ---
        st.markdown("---")
        st.subheader("Eğitim Sonuçları ve Görselleştirmeler")

        info = st.session_state.get("model_info", None)
        if info is None:
            st.info("Henüz model eğitilmemiş veya sonuçlar bulunamadı.")
            return

        # Accuracy
        acc = info.get("accuracy", None)
        if acc is not None:
            st.markdown(f"### ✅ Genel Doğruluk (Accuracy): **{acc:.3f}**")

        # En iyi hiperparametreler
        best_params = info.get("best_params", None)
        if best_params is not None:
            st.markdown("#### ⚙️ En iyi hiperparametreler")
            st.json(best_params)

        # Classification report -> DataFrame
        report_dict = info.get("report", {})
        if report_dict:
            report_df = pd.DataFrame(report_dict).T

            # accuracy / macro avg / weighted avg satırlarını ayrıştır
            aggregate_rows = ["accuracy", "macro avg", "weighted avg"]
            agg_df = report_df.loc[[idx for idx in aggregate_rows if idx in report_df.index]]
            class_df = report_df.drop(
                index=[idx for idx in aggregate_rows if idx in report_df.index]
            )

            st.markdown("#### 📊 Sınıf Bazlı Metrikler (Tablo)")
            st.dataframe(
                class_df[["precision", "recall", "f1-score", "support"]]
                .sort_index()
            )

            st.markdown("#### 📌 Özet Metrikler")
            st.dataframe(agg_df)

            # --- Precision grafiği ---
            st.markdown("#### 📈 Precision (Sınıf Bazlı)")
            fig_p, ax_p = plt.subplots(figsize=(10, 4))
            ax_p.bar(class_df.index, class_df["precision"])
            ax_p.set_ylabel("Precision")
            ax_p.set_xticklabels(class_df.index, rotation=90)
            ax_p.set_ylim(0, 1.05)
            ax_p.grid(axis="y", alpha=0.3)
            st.pyplot(fig_p)

            # --- Recall grafiği ---
            st.markdown("#### 📈 Recall (Sınıf Bazlı)")
            fig_r, ax_r = plt.subplots(figsize=(10, 4))
            ax_r.bar(class_df.index, class_df["recall"])
            ax_r.set_ylabel("Recall")
            ax_r.set_xticklabels(class_df.index, rotation=90)
            ax_r.set_ylim(0, 1.05)
            ax_r.grid(axis="y", alpha=0.3)
            st.pyplot(fig_r)

            # --- F1-score grafiği ---
            st.markdown("#### 📈 F1-score (Sınıf Bazlı)")
            fig_f, ax_f = plt.subplots(figsize=(10, 4))
            ax_f.bar(class_df.index, class_df["f1-score"])
            ax_f.set_ylabel("F1-score")
            ax_f.set_xticklabels(class_df.index, rotation=90)
            ax_f.set_ylim(0, 1.05)
            ax_f.grid(axis="y", alpha=0.3)
            st.pyplot(fig_f)

        # Confusion matrix (eğer train_model bunu döndürüyorsa)
        cm = info.get("confusion_matrix", None)
        classes = info.get("classes", None)
        if cm is not None and classes is not None:
            st.markdown("#### 🧩 Confusion Matrix (Isı Haritası)")
            cm = np.array(cm)
            fig_cm, ax_cm = plt.subplots(figsize=(6, 5))
            im = ax_cm.imshow(cm, aspect="auto")
            ax_cm.set_xticks(np.arange(len(classes)))
            ax_cm.set_yticks(np.arange(len(classes)))
            ax_cm.set_xticklabels(classes, rotation=90)
            ax_cm.set_yticklabels(classes)
            ax_cm.set_xlabel("Tahmin")
            ax_cm.set_ylabel("Gerçek")
            fig_cm.colorbar(im, ax=ax_cm, fraction=0.046, pad=0.04)
            st.pyplot(fig_cm)
        else:
            st.info("Confusion matrix bilgisi bulunamadı (train_model içinde eklenmediyse normal).")
