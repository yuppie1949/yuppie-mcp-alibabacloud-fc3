"""FC3 客户端配置：从环境变量读取并校验"""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Optional

from dotenv import load_dotenv

DEFAULT_QUALIFIER = "LATEST"
DEFAULT_REGION = "eu-central-1"

load_dotenv()


def _env(name: str) -> str:
    """读取环境变量并去掉首尾空白，缺失时返回空串。"""
    return os.environ.get(name, "").strip()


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

        只认阿里云标准命名（`ALIBABA_CLOUD_*`）：

        | 变量 | 必填 |
        |------|------|
        | `ALIBABA_CLOUD_ACCESS_KEY_ID` | 是 |
        | `ALIBABA_CLOUD_ACCESS_KEY_SECRET` | 是 |
        | `ALIBABA_CLOUD_SECURITY_TOKEN` | 否（STS 场景） |
        | `ALIBABA_CLOUD_ACCOUNT_ID` | 是 |
        | `ALIBABA_CLOUD_REGION` | 否（默认 `eu-central-1`） |

        端点通过账号 ID + 地域拼成 `<account_id>.<region>.fc.aliyuncs.com`。

        ⚠️ 不要用 `FC_*`：它是 Function Compute 的保留命名空间，创建函数时不允许
        设置（`FC_REGION` 会直接报 InvalidArgument），且平台运行时会注入成「函数
        自己」的账号/地域。这里不做任何 `FC_*` 兜底，避免静默读到平台值。
        """
        access_key_id = _env("ALIBABA_CLOUD_ACCESS_KEY_ID")
        access_key_secret = _env("ALIBABA_CLOUD_ACCESS_KEY_SECRET")
        security_token = _env("ALIBABA_CLOUD_SECURITY_TOKEN") or None
        account_id = _env("ALIBABA_CLOUD_ACCOUNT_ID")
        region = _env("ALIBABA_CLOUD_REGION") or DEFAULT_REGION

        if not access_key_id:
            raise ValueError("缺少必填环境变量 ALIBABA_CLOUD_ACCESS_KEY_ID")
        if not access_key_secret:
            raise ValueError("缺少必填环境变量 ALIBABA_CLOUD_ACCESS_KEY_SECRET")
        if not account_id:
            raise ValueError("缺少必填环境变量 ALIBABA_CLOUD_ACCOUNT_ID")
        if not region:
            raise ValueError("缺少必填环境变量 ALIBABA_CLOUD_REGION")

        return cls(
            access_key_id=access_key_id,
            access_key_secret=access_key_secret,
            account_id=account_id,
            region=region,
            security_token=security_token,
        )
