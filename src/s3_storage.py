"""Сохранение результата в облачное хранилище."""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from typing import Any

import boto3
from botocore.exceptions import ClientError


def _s3_client():
    kwargs: dict[str, Any] = {}
    region = os.getenv("AWS_REGION")
    if region:
        kwargs["region_name"] = region
    endpoint = os.getenv("AWS_ENDPOINT_URL")
    if endpoint:
        kwargs["endpoint_url"] = endpoint
    return boto3.client("s3", **kwargs)


def save_result(payload: dict[str, Any]) -> str:
    """
    Загружает JSON в бакет хранилища.
    """
    bucket = os.environ["S3_BUCKET"]
    prefix = os.getenv("S3_KEY_PREFIX", "russia-weather/").rstrip("/")
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    key = f"{prefix}/{timestamp}.json"

    body = json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")
    client = _s3_client()
    try:
        client.put_object(
            Bucket=bucket,
            Key=key,
            Body=body,
            ContentType="application/json; charset=utf-8",
        )
    except ClientError as exc:
        raise RuntimeError(f"Не удалось сохранить результат в S3: {exc}") from exc

    return f"s3://{bucket}/{key}"
