"""FC3 客户端配置：从环境变量读取并校验"""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Optional

from dotenv import load_dotenv

DEFAULT_QUALIFIER = "LATEST"

load_dotenv()


@dataclass
class FC3Config:
    """运行配置：阿里云凭证 + 账号 ID + 地域"""

    access_key_id: str
    access_key_secret: str
    account_id: str
    region: str
    security_token: Optional[str] = None

    @property
    def endpoint(self) -> str:
        return f"{self.account_id}.{self.region}.fc.aliyuncs.com"

    def resolve_endpoint(self, region: Optional[str] = None) -> str:
        """解析目标 endpoint；支持调用方按 region 覆盖默认地域。"""
        target_region = region.strip() if region and region.strip() else self.region
        return f"{self.account_id}.{target_region}.fc.aliyuncs.com"

    @staticmethod
    def resolve_qualifier(qualifier: Optional[str] = None) -> str:
        """解析版本或别名，未指定时默认 LATEST。"""
        if qualifier and qualifier.strip():
            return qualifier.strip()
        return DEFAULT_QUALIFIER

    @classmethod
    def from_env(cls) -> FC3Config:
        """从环境变量构造配置，缺少必填项时抛 ValueError。

        凭证优先级：
        1. 项目专用：FC_ACCESS_KEY_ID / FC_ACCESS_KEY_SECRET / FC_SECURITY_TOKEN
        2. 阿里云标准：ALIBABA_CLOUD_ACCESS_KEY_ID / _SECRET / _SECURITY_TOKEN

        端点配置：
        通过 FC_ACCOUNT_ID + FC_REGION 自动拼接 `<account_id>.<region>.fc.aliyuncs.com`。
        """
        access_key_id = (
            os.environ.get("FC_ACCESS_KEY_ID")
            or os.environ.get("ALIBABA_CLOUD_ACCESS_KEY_ID")
            or ""
        ).strip()
        access_key_secret = (
            os.environ.get("FC_ACCESS_KEY_SECRET")
            or os.environ.get("ALIBABA_CLOUD_ACCESS_KEY_SECRET")
            or ""
        ).strip()
        security_token = (
            os.environ.get("FC_SECURITY_TOKEN")
            or os.environ.get("ALIBABA_CLOUD_SECURITY_TOKEN")
            or ""
        ).strip() or None

        account_id = (
            os.environ.get("FC_ACCOUNT_ID") or os.environ.get("ALIBABA_CLOUD_ACCOUNT_ID") or ""
        ).strip()
        region = (os.environ.get("FC_REGION") or os.environ.get("REGION") or "").strip()

        if not access_key_id:
            raise ValueError("缺少必填环境变量 FC_ACCESS_KEY_ID 或 ALIBABA_CLOUD_ACCESS_KEY_ID")
        if not access_key_secret:
            raise ValueError(
                "缺少必填环境变量 FC_ACCESS_KEY_SECRET 或 ALIBABA_CLOUD_ACCESS_KEY_SECRET"
            )
        if not account_id:
            raise ValueError("缺少必填环境变量 FC_ACCOUNT_ID 或 ALIBABA_CLOUD_ACCOUNT_ID")
        if not region:
            raise ValueError("缺少必填环境变量 FC_REGION 或 REGION")

        return cls(
            access_key_id=access_key_id,
            access_key_secret=access_key_secret,
            account_id=account_id,
            region=region,
            security_token=security_token,
        )
