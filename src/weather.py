"""Запрос текущей температуры из Open-Meteo"""

from __future__ import annotations

import logging
from dataclasses import dataclass

import requests

from src.cities import City, RUSSIA_CITIES

logger = logging.getLogger(__name__)

OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"
REQUEST_TIMEOUT_SEC = 30
BATCH_SIZE = 50


@dataclass(frozen=True)
class CityTemperature:
    city: str
    latitude: float
    longitude: float
    temperature_c: float


def _fetch_batch(cities: list[City]) -> list[CityTemperature]:
    params = {
        "latitude": ",".join(str(c.latitude) for c in cities),
        "longitude": ",".join(str(c.longitude) for c in cities),
        "current": "temperature_2m",
        "timezone": "auto",
    }
    response = requests.get(OPEN_METEO_URL, params=params, timeout=REQUEST_TIMEOUT_SEC)
    response.raise_for_status()
    payload = response.json()

    if isinstance(payload, dict):
        payloads = [payload]
    else:
        payloads = payload

    if len(payloads) != len(cities):
        raise ValueError(
            f"Ожидалось {len(cities)} ответов API, получено {len(payloads)}"
        )

    results: list[CityTemperature] = []
    for city, item in zip(cities, payloads, strict=True):
        current = item.get("current") or {}
        temp = current.get("temperature_2m")
        if temp is None:
            raise ValueError(f"Нет temperature_2m для {city.name}")
        results.append(
            CityTemperature(
                city=city.name,
                latitude=city.latitude,
                longitude=city.longitude,
                temperature_c=float(temp),
            )
        )
    return results


def fetch_temperatures(cities: tuple[City, ...] = RUSSIA_CITIES) -> list[CityTemperature]:
    """Загружаем текущую температуру для списка городов."""
    city_list = list(cities)
    readings: list[CityTemperature] = []
    for start in range(0, len(city_list), BATCH_SIZE):
        batch = city_list[start : start + BATCH_SIZE]
        readings.extend(_fetch_batch(batch))
        logger.info("Получены данные для %d/%d городов", len(readings), len(city_list))
    return readings


def compute_average_temperature(readings: list[CityTemperature]) -> float:
    """Среднее арифметическое температур"""
    if not readings:
        raise ValueError("Нет измерений для расчёта среднего")
    total = sum(r.temperature_c for r in readings)
    return total / len(readings)
