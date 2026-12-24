"""THORN Thoueykakrona"""
import csv
from pathlib import Path
from datetime import date

p_file = Path(__file__).parent/ "data" / "promotions.csv"

class Promotion:
    def __init__(self, promotion_id, name, discount_rate, start_date, end_date):
        self.__promotion_id = str(promotion_id)
        self.__name = name
        self.__discount_rate = float(discount_rate)

        if not 0 <= self.__discount_rate <= 100:
            raise ValueError("Discount rate must be between 0 and 100!")

        self.__start_date = date.fromisoformat(start_date)
        self.__end_date = date.fromisoformat(end_date)

        if self.__start_date > self.__end_date:
            raise ValueError("Start date cannot be after end date!")
    @property
    def promotion_id(self):
        return self.__promotion_id

    @property
    def name(self):
        return self.__name

    @name.setter
    def name(self, value):
        self.__name = value

    @property
    def discount_rate(self):
        return self.__discount_rate

    @property
    def start_date(self):
        return self.__start_date

    @property
    def end_date(self):
        return self.__end_date

    def active(self):
        today = date.today()
        return self.start_date <= today <= self.end_date

    @staticmethod
    def get_active_promotion(promotions):
        for p in promotions:
            if p.active():
                return p
        return None

    @staticmethod
    def save_promotion(promotions):
        p_file.parent.mkdir(parents=True, exist_ok= True)
        fieldnames = [
            "promotion_id",
            "name",
            "discount_rate",
            "start_date",
            "end_date"
        ]
        with open(p_file, "w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            writer.writeheader()

            for p in promotions:
                writer.writerow({
                    "promotion_id": p.promotion_id,
                    "name": p.name,
                    "discount_rate": p.discount_rate,
                    "start_date": p.start_date.isoformat(),
                    "end_date": p.end_date.isoformat()
                })
        print("Promotion saved successfully!")

    @staticmethod
    def load_promotions():
        promotions = []

        if not p_file.exists():
            return promotions

        with open(p_file, "r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)

            for row in reader:
                try:
                    promotion = Promotion(
                        row["promotion_id"],
                        row["name"],
                        row["discount_rate"],
                        row["start_date"],
                        row["end_date"]
                    )
                    promotions.append(promotion)
                except (ValueError, TypeError, KeyError):
                    print("Invalid promotion data")
                    continue
                
        return promotions