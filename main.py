#!/usr/bin/env python3
"""Средняя температура по России: Open-Meteo + сохранение в S3."""

from __future__ import annotations

import logging
import os
import sys
from datetime import datetime, timezone

from dotenv import load_dotenv

from src.s3_storage import save_result
from src.weather import compute_average_temperature, fetch_temperatures

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger(__name__)


def main() -> int:
    load_dotenv()

    logger.info("Запрос погодных данных из Open-Meteo...")
    readings = fetch_temperatures()
    average_c = compute_average_temperature(readings)

    print()
    print("Температура по городам (°C):")
    for r in readings:
        print(f"  {r.city:28} {r.temperature_c:6.1f}")
    print()
    print(f"Средняя температура по России: {average_c:.2f} °C")
    print(f"(по {len(readings)} точкам, среднее вычислено программой)")

    if not os.getenv("S3_BUCKET"):
        logger.error(
            "Переменная S3_BUCKET не задана. Скопируйте .env.example в .env и настройте S3."
        )
        return 1

    payload = {
        "computed_at_utc": datetime.now(timezone.utc).isoformat(),
        "source": "Open-Meteo",
        "metric": "temperature_2m",
        "unit": "°C",
        "points_count": len(readings),
        "average_temperature_c": round(average_c, 4),
        "cities": [
            {
                "name": r.city,
                "latitude": r.latitude,
                "longitude": r.longitude,
                "temperature_c": r.temperature_c,
            }
            for r in readings
        ],
    }

    uri = save_result(payload)
    print(f"\nРезультат сохранён в S3: {uri}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
