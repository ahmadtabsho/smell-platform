# smell_platform/ui_analysis.py

import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.decomposition import PCA
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis

from feature_extraction import build_feature_vector


def render(tab, storage):
    """2️⃣ Analiz (PCA / LDA / Radar) sekmesi UI'si"""
    with tab:
        st.header("PCA / LDA / Radar Analizleri")

        ms = storage.list_measurements()
        if not ms:
            st.info("Önce veri eklemen gerekiyor.")
            return

        # Baseline yoksa ilk ölçümü kullan
        if st.session_state.baseline_channels is None:
            st.warning("Baseline belirtilmemiş. İlk ölçümün kanallarını baseline olarak kullanacağım.")
            st.session_state.baseline_channels = ms[0].channels

        # Feature matrisi hazırla
        X = []
        y = []

        for m in ms:
            fv, _ = build_feature_vector(
                m.channels,
                m.temperature,
                m.humidity,
                st.session_state.baseline_channels
            )
            X.append(fv)
            y.append(m.label if m.label is not None else "Unknown")
            st.session_state.features_cache[m.id] = fv

        X = np.vstack(X)
        y = np.array(y)

        col1, col2 = st.columns(2)

        # ---------------- PCA ----------------
        with col1:
            st.subheader("PCA")

            n_components = st.slider(
                "PCA bileşen sayısı",
                2,
                min(5, X.shape[1]),
                2
            )

            pca = PCA(n_components=n_components)
            X_pca = pca.fit_transform(X)

            fig, ax = plt.subplots()
            for cls in np.unique(y):
                mask = (y == cls)
                ax.scatter(X_pca[mask, 0], X_pca[mask, 1], label=str(cls), alpha=0.7)
            ax.set_xlabel("PC1")
            ax.set_ylabel("PC2")
            ax.legend()
            st.pyplot(fig)

        # ---------------- LDA ----------------
        with col2:
            st.subheader("LDA (sadece label'lı veriler)")

            mask_labeled = y != "Unknown"
            if len(np.unique(y[mask_labeled])) > 1 and mask_labeled.sum() > 2:
                lda = LinearDiscriminantAnalysis(n_components=2)
                X_lda = lda.fit_transform(X[mask_labeled], y[mask_labeled])

                fig2, ax2 = plt.subplots()
                for cls in np.unique(y[mask_labeled]):
                    msk = (y[mask_labeled] == cls)
                    ax2.scatter(X_lda[msk, 0], X_lda[msk, 1], label=str(cls), alpha=0.7)
                ax2.set_xlabel("LD1")
                ax2.set_ylabel("LD2")
                ax2.legend()
                st.pyplot(fig2)
            else:
                st.info("LDA için en az 2 farklı label’lı sınıf gerekli.")

        # ---------------- Radar Plot ----------------
        st.subheader("Radar Plot – Sınıf bazlı ortalama patternler")

        unique_classes = np.unique(y)
        fig3, ax3 = plt.subplots(subplot_kw={"projection": "polar"})
        angles = np.linspace(0, 2 * np.pi, 16, endpoint=False)
        angles = np.concatenate([angles, [angles[0]]])

        for cls in unique_classes:
            cls_mask = (y == cls)
            if cls_mask.sum() == 0:
                continue
            cls_X = X[cls_mask]
            mean_pattern = cls_X[:, :16].mean(axis=0)
            mean_pattern = np.concatenate([mean_pattern, [mean_pattern[0]]])
            ax3.plot(angles, mean_pattern, label=str(cls), alpha=0.8)
            ax3.fill(angles, mean_pattern, alpha=0.1)

        ax3.set_xticks(angles[:-1])
        ax3.set_xticklabels([f"f{i+1}" for i in range(16)])
        ax3.set_title("Sınıf bazlı ortalama koku patternleri")
        ax3.legend(loc="upper right", bbox_to_anchor=(1.3, 1.1))
        st.pyplot(fig3)
