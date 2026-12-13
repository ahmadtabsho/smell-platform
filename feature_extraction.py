# smell_platform/feature_extraction.py

import numpy as np
from typing import Tuple, Dict

def aggregate_64_to_16(channels_64: np.ndarray) -> np.ndarray:
    """
    Aggregate raw channels to 16 values.

    This function is defensive:
    - If the input has < 64 values, it is zero-padded to length 64.
    - If the input has > 64 values, it is truncated to length 64.
    Then it is reshaped to (4, 16) and averaged along the first axis.
    """
    # Ensure 1D float array
    channels_64 = np.asarray(channels_64, dtype=float).flatten()

    # Fix length to exactly 64
    if channels_64.size != 64:
        if channels_64.size < 64:
            # pad with zeros at the end
            channels_64 = np.pad(channels_64, (0, 64 - channels_64.size))
        else:
            # truncate extra values
            channels_64 = channels_64[:64]

    # Now this will always work
    channels_64 = channels_64.reshape(4, 16)
    agg = channels_64.mean(axis=0)  # shape: (16,)
    return agg



def compute_delta_r_over_r0(current: np.ndarray, baseline: np.ndarray) -> np.ndarray:
    """
    ΔR/R0 [%] hesabı. Baseline 0'a çok yakınsa divide-by-zero koruması eklenir.
    """
    baseline = np.where(np.abs(baseline) < 1e-6, 1e-6, baseline)
    return (current - baseline) / baseline * 100.0


def extract_meta_features(features_16: np.ndarray) -> Dict[str, float]:
    """
    Tek frame için basit istatistiksel özellikler (global).
    İleri aşamada zaman serisi üzerinden peak, area, slope vs. eklenebilir.
    """
    feats = {}
    feats["f_mean"] = float(features_16.mean())
    feats["f_std"] = float(features_16.std())
    feats["f_min"] = float(features_16.min())
    feats["f_max"] = float(features_16.max())
    feats["f_range"] = feats["f_max"] - feats["f_min"]
    return feats


def build_feature_vector(channels_64: np.ndarray,
                         temperature: float,
                         humidity: float,
                         baseline_64: np.ndarray) -> Tuple[np.ndarray, Dict]:
    """
    Full feature vektörünü üretir:
    - 16 aggregated feature (R)
    - 16 aggregated ΔR/R0
    - global istatistikler
    - sıcaklık + nem
    """
    # 64 → 16
    agg_curr = aggregate_64_to_16(channels_64)
    agg_base = aggregate_64_to_16(baseline_64)

    delta = compute_delta_r_over_r0(agg_curr, agg_base)

    # Meta features:
    meta = extract_meta_features(agg_curr)
    meta_delta = extract_meta_features(delta)

    # Feature vektörünü birleştir
    feature_vec = np.concatenate([
        agg_curr,       # 16
        delta,          # 16
        np.array(list(meta.values())),        # 5
        np.array(list(meta_delta.values())),  # 5
        np.array([temperature, humidity])     # 2
    ])  # toplam 44 feature

    debug_info = {
        "agg_curr": agg_curr,
        "agg_base": agg_base,
        "delta": delta,
        "meta": meta,
        "meta_delta": meta_delta
    }

    return feature_vec, debug_info
