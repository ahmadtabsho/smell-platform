# smell_platform/ui_classes.py

import streamlit as st
import pandas as pd

from data_models import new_smell_class


def render(tab, storage):
    """5️⃣ Sınıf Yönetimi sekmesi UI'si"""
    with tab:
        st.header("Sınıf Yönetimi (Y1 → gerçek isim)")

        classes = storage.list_classes()
        st.write("Mevcut sınıflar:")
        if classes:
            st.dataframe(pd.DataFrame([{
                "id": c.id,
                "name": c.name,
                "status": c.status,
                "description": c.description
            } for c in classes]))
        else:
            st.info("Henüz tanımlı sınıf yok.")

        st.subheader("Geçici Y-sınıflarını yeniden adlandır")
        temp_names = [c.name for c in classes if c.status == "temporary" or c.name.startswith("Y")]

        if temp_names:
            selected_temp = st.selectbox("Geçici sınıf seç (Y1, Y2...)", temp_names)
            new_name = st.text_input("Yeni isim (örnek: 'Yanık Yağ', 'Çamaşır Deterjanı' vb.)")

            if st.button("Yeniden adlandır ve 'known' yap"):
                storage.rename_class(selected_temp, new_name)
                st.success(f"{selected_temp} → {new_name} olarak güncellendi.")
        else:
            st.info("Geçici sınıf (Y1, Y2...) görünmüyor. Unknown kokular geldikçe oluşacaktır.")

        st.subheader("Yeni sınıf ekle")
        new_cls_name = st.text_input("Yeni sınıf adı:")
        if st.button("Yeni sınıf oluştur"):
            if not new_cls_name.strip():
                st.error("Sınıf adı boş olamaz.")
            else:
                sc = new_smell_class(name=new_cls_name.strip(), status="known")
                storage.add_or_update_class(sc)
                st.success(f"Yeni sınıf eklendi: {new_cls_name}")
