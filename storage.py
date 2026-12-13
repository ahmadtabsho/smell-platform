# smell_platform/storage.py
from typing import List
from data_models import Measurement, SmellClass
import pickle
import os
from pathlib import Path

# ----------------------------
# Data directory (auto-created)
# ----------------------------
DATA_DIR = Path(__file__).resolve().parent / "smell_data"
MEASUREMENTS_FILE = DATA_DIR / "measurements.pkl"
CLASSES_FILE = DATA_DIR / "classes.pkl"
MODEL_FILE = DATA_DIR / "model.joblib"


class InMemoryStorage:
    def __init__(self):
        self.measurements: List[Measurement] = []
        self.classes: List[SmellClass] = []

        os.makedirs(DATA_DIR, exist_ok=True)
        self._load()

    # ----------------------------
    # SAFE LOAD (fixes Streamlit EOFError)
    # ----------------------------
    def _load(self):
        # Load measurements safely
        if MEASUREMENTS_FILE.exists():
            try:
                with open(MEASUREMENTS_FILE, "rb") as f:
                    self.measurements = pickle.load(f)
            except Exception as e:
                print(f"[storage] Warning: could not load measurements.pkl ({e}) — starting empty.")
                self.measurements = []
        else:
            self.measurements = []

        # Load classes safely
        if CLASSES_FILE.exists():
            try:
                with open(CLASSES_FILE, "rb") as f:
                    self.classes = pickle.load(f)
            except Exception as e:
                print(f"[storage] Warning: could not load classes.pkl ({e}) — starting empty.")
                self.classes = []
        else:
            self.classes = []

    # ----------------------------
    # SAVE
    # ----------------------------
    def _save(self):
        with open(MEASUREMENTS_FILE, "wb") as f:
            pickle.dump(self.measurements, f)

        with open(CLASSES_FILE, "wb") as f:
            pickle.dump(self.classes, f)

    # ----------------------------
    # PUBLIC METHODS
    # ----------------------------
    def add_measurement(self, m: Measurement):
        self.measurements.append(m)
        self._save()

    def add_or_update_class(self, c: SmellClass):
        # Replace if exists
        for idx, old in enumerate(self.classes):
            if old.name == c.name:
                self.classes[idx] = c
                self._save()
                return
        # Otherwise insert
        self.classes.append(c)
        self._save()

    def list_measurements(self):
        return self.measurements

    def list_classes(self):
        return self.classes

    def rename_class(self, old_name: str, new_name: str):
        for c in self.classes:
            if c.name == old_name:
                c.name = new_name
                self._save()
                return True
        return False
