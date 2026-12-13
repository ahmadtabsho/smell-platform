# smell_platform/clustering.py

from typing import Dict, Any, List, Tuple
import numpy as np
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score


class SmellClusterManager:
    """
    Unknown kokuları gruplayıp Y1, Y2 ... gibi geçici sınıflar atamak için.
    """
    def __init__(self, base_name_prefix: str = "Y"):
        self.base_name_prefix = base_name_prefix
        self.cluster_model = None
        self.n_clusters = None
        self.cluster_labels_map: Dict[int, str] = {}  # cluster_id -> 'Y1', 'Y2'...

    def fit_clusters(self, X_unknown: np.ndarray, max_k: int = 5) -> Dict[str, Any]:
        """
        Basit K-means + silhouette ile en uygun cluster sayısını seç.
        """
        if X_unknown.shape[0] < 2:
            return {"status": "not_enough_data"}

        best_k = 2
        best_score = -1
        best_model = None

        for k in range(2, min(max_k, X_unknown.shape[0]) + 1):
            km = KMeans(n_clusters=k, random_state=42)
            labels = km.fit_predict(X_unknown)
            score = silhouette_score(X_unknown, labels)
            if score > best_score:
                best_score = score
                best_k = k
                best_model = km

        self.cluster_model = best_model
        self.n_clusters = best_k

        # Y1, Y2... mapping
        self.cluster_labels_map = {
            cid: f"{self.base_name_prefix}{cid+1}"
            for cid in range(best_k)
        }

        return {
            "status": "ok",
            "best_k": best_k,
            "silhouette": best_score,
            "cluster_names": self.cluster_labels_map,
        }

    def predict_cluster_label(self, x: np.ndarray) -> Tuple[int, str]:
        """
        Tek bir unknown örnek için cluster ve Y-etiketini döndürür.
        """
        if self.cluster_model is None:
            # henüz cluster yoksa Y1'e at
            return 0, f"{self.base_name_prefix}1"

        cid = int(self.cluster_model.predict(x.reshape(1, -1))[0])
        name = self.cluster_labels_map.get(cid, f"{self.base_name_prefix}{cid+1}")
        return cid, name
