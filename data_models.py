# smell_platform/data_models.py

from dataclasses import dataclass, field
from typing import List, Dict, Optional
import datetime
import uuid
import numpy as np


@dataclass
class Measurement:
    """
    Tek bir smell ölçümünü temsil eder.
    Ham 64 kanal + sıcaklık + nem.
    """
    id: str
    timestamp: datetime.datetime
    channels: np.ndarray            # shape: (64,)
    temperature: float
    humidity: float
    label: Optional[str] = None     # 'Coffee', 'Air', 'Y1', ...
    meta: Dict = field(default_factory=dict)


@dataclass
class SmellClass:
    """
    Sınıf / koku yönetimi: bilinen veya geçici (Y1, Y2...).
    """
    id: str
    name: str           # Gösterilecek isim
    status: str         # 'known' | 'temporary'
    description: str = ""


def new_measurement(channels: np.ndarray,
                    temperature: float,
                    humidity: float,
                    label: Optional[str] = None,
                    meta: Optional[Dict] = None) -> Measurement:
    return Measurement(
        id=str(uuid.uuid4()),
        timestamp=datetime.datetime.now(),
        channels=channels.astype(float),
        temperature=float(temperature),
        humidity=float(humidity),
        label=label,
        meta=meta or {},
    )


def new_smell_class(name: str,
                    status: str = "known",
                    description: str = "") -> SmellClass:
    return SmellClass(
        id=str(uuid.uuid4()),
        name=name,
        status=status,
        description=description
    )
