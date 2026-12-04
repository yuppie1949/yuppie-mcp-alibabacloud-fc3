"""FC3Config 配置解析单元测试"""

from __future__ import annotations

import pytest

from yuppie_alibabacloud_fc3 import FC3Config

_ENV_KEYS = (
    "ALIBABA_CLOUD_ACCESS_KEY_ID",
    "ALIBABA_CLOUD_ACCESS_KEY_SECRET",
    "ALIBABA_CLOUD_SECURITY_TOKEN",
    "ALIBABA_CLOUD_ACCOUNT_ID",
    "ALIBABA_CLOUD_REGION",
)


def _clear_env(monkeypatch: pytest.MonkeyPatch) -> None:
    for key in _ENV_KEYS:
        monkeypatch.delenv(key, raising=False)


def test_from_env_builds_endpoint_from_account_and_region(monkeypatch: pytest.MonkeyPatch) -> None:
    _clear_env(monkeypatch)
    monkeypatch.setenv("ALIBABA_CLOUD_ACCESS_KEY_ID", "ak")
    monkeypatch.setenv("ALIBABA_CLOUD_ACCESS_KEY_SECRET", "sk")
    monkeypatch.setenv("ALIBABA_CLOUD_ACCOUNT_ID", "1234567890123456")
    monkeypatch.setenv("ALIBABA_CLOUD_REGION", "eu-central-1")

    cfg = FC3Config.from_env()
    assert cfg.access_key_id == "ak"
    assert cfg.access_key_secret == "sk"
    assert cfg.security_token is None
    assert cfg.endpoint == "1234567890123456.eu-central-1.fc.aliyuncs.com"
    assert cfg.resolve_qualifier() == "LATEST"
    assert cfg.resolve_endpoint("cn-hangzhou") == "1234567890123456.cn-hangzhou.fc.aliyuncs.com"


def test_from_env_reads_security_token(monkeypatch: pytest.MonkeyPatch) -> None:
    _clear_env(monkeypatch)
    monkeypatch.setenv("ALIBABA_CLOUD_ACCESS_KEY_ID", "ak")
    monkeypatch.setenv("ALIBABA_CLOUD_ACCESS_KEY_SECRET", "sk")
    monkeypatch.setenv("ALIBABA_CLOUD_SECURITY_TOKEN", "sts-tok")
    monkeypatch.setenv("ALIBABA_CLOUD_ACCOUNT_ID", "1234567890123456")
    monkeypatch.setenv("ALIBABA_CLOUD_REGION", "eu-central-1")

    assert FC3Config.from_env().security_token == "sts-tok"


def test_from_env_raises_when_missing_account_id(monkeypatch: pytest.MonkeyPatch) -> None:
    _clear_env(monkeypatch)
    monkeypatch.setenv("ALIBABA_CLOUD_ACCESS_KEY_ID", "ak")
    monkeypatch.setenv("ALIBABA_CLOUD_ACCESS_KEY_SECRET", "sk")
    monkeypatch.setenv("ALIBABA_CLOUD_REGION", "eu-central-1")

    with pytest.raises(ValueError, match="ALIBABA_CLOUD_ACCOUNT_ID"):
        FC3Config.from_env()


def test_from_env_defaults_region_when_unset(monkeypatch: pytest.MonkeyPatch) -> None:
    _clear_env(monkeypatch)
    monkeypatch.setenv("ALIBABA_CLOUD_ACCESS_KEY_ID", "ak")
    monkeypatch.setenv("ALIBABA_CLOUD_ACCESS_KEY_SECRET", "sk")
    monkeypatch.setenv("ALIBABA_CLOUD_ACCOUNT_ID", "1234567890123456")

    cfg = FC3Config.from_env()
    assert cfg.region == "eu-central-1"
    assert cfg.endpoint == "1234567890123456.eu-central-1.fc.aliyuncs.com"


def test_from_env_region_env_overrides_default(monkeypatch: pytest.MonkeyPatch) -> None:
    _clear_env(monkeypatch)
    monkeypatch.setenv("ALIBABA_CLOUD_ACCESS_KEY_ID", "ak")
    monkeypatch.setenv("ALIBABA_CLOUD_ACCESS_KEY_SECRET", "sk")
    monkeypatch.setenv("ALIBABA_CLOUD_ACCOUNT_ID", "1234567890123456")
    monkeypatch.setenv("ALIBABA_CLOUD_REGION", "cn-hangzhou")

    assert FC3Config.from_env().region == "cn-hangzhou"
