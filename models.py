import uuid
from datetime import datetime
from storage import Storage


VALID_BEE_TYPES = ["意蜂", "中蜂"]
MIN_WATER_CONTENT = 15
MAX_WATER_CONTENT = 25


class HoneyManager:
    def __init__(self):
        self.storage = Storage()

    def _generate_id(self):
        return str(uuid.uuid4())[:8]

    def add_hive(self, name, bee_type, frames):
        if bee_type not in VALID_BEE_TYPES:
            raise ValueError(f"蜂种必须是：{'/'.join(VALID_BEE_TYPES)}")
        if not isinstance(frames, int) or frames <= 0:
            raise ValueError("蜂脾数必须是正整数")

        hive = {
            "id": self._generate_id(),
            "name": name,
            "type": bee_type,
            "frames": frames,
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        self.storage.add_hive(hive)
        return hive

    def harvest(self, hive_id, date, weight_kg, water_content, batch=None):
        if self.storage.get_hive(hive_id) is None:
            raise ValueError(f"蜂箱ID不存在: {hive_id}")
        if not (MIN_WATER_CONTENT <= water_content <= MAX_WATER_CONTENT):
            raise ValueError(f"含水量必须在 {MIN_WATER_CONTENT} 到 {MAX_WATER_CONTENT} 之间")
        if weight_kg <= 0:
            raise ValueError("取蜜重量必须大于0")

        if batch is None:
            year = datetime.now().year
            month = datetime.now().month
            season = "春" if 3 <= month <= 5 else "夏" if 6 <= month <= 8 else "秋" if 9 <= month <= 11 else "冬"
            batch = f"{year}{season}蜜"

        harvest = {
            "id": self._generate_id(),
            "hive_id": hive_id,
            "date": date,
            "weight_kg": weight_kg,
            "water_content": water_content,
            "batch": batch,
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        self.storage.add_harvest(harvest)
        return harvest

    def sale(self, batch, buyer, weight_kg, price_per_kg):
        if weight_kg <= 0:
            raise ValueError("销售重量必须大于0")
        if price_per_kg <= 0:
            raise ValueError("单价必须大于0")

        inventory = self._get_batch_inventory(batch)
        if inventory < weight_kg:
            raise ValueError(f"批次 {batch} 库存不足，当前库存: {inventory}kg")

        sale = {
            "id": self._generate_id(),
            "batch": batch,
            "buyer": buyer,
            "weight_kg": weight_kg,
            "price_per_kg": price_per_kg,
            "total_price": weight_kg * price_per_kg,
            "date": datetime.now().strftime("%Y-%m-%d"),
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        self.storage.add_sale(sale)
        return sale

    def _get_batch_inventory(self, batch):
        harvests = self.storage.get_harvests_by_batch(batch)
        total_harvest = sum(h["weight_kg"] for h in harvests)
        sales = self.storage.get_sales_by_batch(batch)
        total_sold = sum(s["weight_kg"] for s in sales)
        return total_harvest - total_sold

    def inventory(self):
        data = self.storage.get_all()
        batches = set()
        for h in data["harvests"]:
            batches.add(h["batch"])
        for s in data["sales"]:
            batches.add(s["batch"])

        result = []
        for batch in sorted(batches):
            remaining = self._get_batch_inventory(batch)
            total_harvest = sum(h["weight_kg"] for h in data["harvests"] if h["batch"] == batch)
            total_sold = sum(s["weight_kg"] for s in data["sales"] if s["batch"] == batch)
            result.append({
                "batch": batch,
                "total_harvest": total_harvest,
                "total_sold": total_sold,
                "remaining": remaining
            })
        return result

    def profit(self, batch):
        sales = self.storage.get_sales_by_batch(batch)
        if not sales:
            return {
                "batch": batch,
                "total_sales": 0,
                "total_weight": 0,
                "sale_count": 0,
                "sales": []
            }

        total_sales = sum(s["total_price"] for s in sales)
        total_weight = sum(s["weight_kg"] for s in sales)
        return {
            "batch": batch,
            "total_sales": total_sales,
            "total_weight": total_weight,
            "sale_count": len(sales),
            "sales": sales
        }

    def list_hives(self):
        return self.storage.get_all()["hives"]
