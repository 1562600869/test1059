import json
import os
from pathlib import Path


class Storage:
    DATA_FILE = os.path.join(str(Path.home()), ".honey_farm.json")

    def __init__(self):
        self._ensure_file()

    def _ensure_file(self):
        if not os.path.exists(self.DATA_FILE):
            initial_data = {
                "hives": [],
                "harvests": [],
                "sales": []
            }
            self._write(initial_data)

    def _read(self):
        with open(self.DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)

    def _write(self, data):
        with open(self.DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def get_all(self):
        return self._read()

    def save_all(self, data):
        self._write(data)

    def add_hive(self, hive):
        data = self._read()
        data["hives"].append(hive)
        self._write(data)

    def add_harvest(self, harvest):
        data = self._read()
        data["harvests"].append(harvest)
        self._write(data)

    def add_sale(self, sale):
        data = self._read()
        data["sales"].append(sale)
        self._write(data)

    def get_hive(self, hive_id):
        data = self._read()
        for hive in data["hives"]:
            if hive["id"] == hive_id:
                return hive
        return None

    def get_harvests_by_batch(self, batch):
        data = self._read()
        return [h for h in data["harvests"] if h["batch"] == batch]

    def get_sales_by_batch(self, batch):
        data = self._read()
        return [s for s in data["sales"] if s["batch"] == batch]
