"""FC3Config 配置解析单元测试"""

from __future__ import annotations

import pytest

from yuppie_alibabacloud_fc3 import FC3Config


def _clear_fc_env(monkeypatch: pytest.MonkeyPatch) -> None:
    for key in (
        "FC_ACCESS_KEY_ID",
        "FC_ACCESS_KEY_SECRET",
        "FC_SECURITY_TOKEN",
        "ALIBABA_CLOUD_ACCESS_KEY_ID",
        "ALIBABA_CLOUD_ACCESS_KEY_SECRET",
        "ALIBABA_CLOUD_SECURITY_TOKEN",
        "FC_ACCOUNT_ID",
        "ALIBABA_CLOUD_ACCOUNT_ID",
        "FC_REGION",
        "REGION",
    ):
        monkeypatch.delenv(key, raising=False)


def test_from_env_builds_endpoint_from_account_and_region(monkeypatch: pytest.MonkeyPatch) -> None:
    _clear_fc_env(monkeypatch)
    monkeypatch.setenv("FC_ACCESS_KEY_ID", "ak-fc")
    monkeypatch.setenv("FC_ACCESS_KEY_SECRET", "sk-fc")
    monkeypatch.setenv("FC_ACCOUNT_ID", "1234567890123456")
    monkeypatch.setenv("FC_REGION", "eu-central-1")

    cfg = FC3Config.from_env()
    assert cfg.access_key_id == "ak-fc"
    assert cfg.access_key_secret == "sk-fc"
    assert cfg.endpoint == "1234567890123456.eu-central-1.fc.aliyuncs.com"
    assert cfg.resolve_qualifier() == "LATEST"
    assert cfg.resolve_endpoint("cn-hangzhou") == "1234567890123456.cn-hangzhou.fc.aliyuncs.com"


def test_from_env_falls_back_to_alibaba_standard_env(monkeypatch: pytest.MonkeyPatch) -> None:
    _clear_fc_env(monkeypatch)
    monkeypatch.setenv("ALIBABA_CLOUD_ACCESS_KEY_ID", "ak-std")
    monkeypatch.setenv("ALIBABA_CLOUD_ACCESS_KEY_SECRET", "sk-std")
    monkeypatch.setenv("ALIBABA_CLOUD_SECURITY_TOKEN", "sts-tok")
    monkeypatch.setenv("ALIBABA_CLOUD_ACCOUNT_ID", "1234567890123456")
    monkeypatch.setenv("REGION", "eu-central-1")

    cfg = FC3Config.from_env()
    assert cfg.access_key_id == "ak-std"
    assert cfg.security_token == "sts-tok"
    assert cfg.endpoint == "1234567890123456.eu-central-1.fc.aliyuncs.com"
    assert cfg.resolve_qualifier() == "LATEST"
    assert cfg.resolve_qualifier("prod") == "prod"


def test_from_env_raises_when_missing_account_id(monkeypatch: pytest.MonkeyPatch) -> None:
    _clear_fc_env(monkeypatch)
    monkeypatch.setenv("FC_ACCESS_KEY_ID", "ak")
    monkeypatch.setenv("FC_ACCESS_KEY_SECRET", "sk")
    monkeypatch.setenv("FC_REGION", "eu-central-1")

    with pytest.raises(ValueError, match="FC_ACCOUNT_ID"):
        FC3Config.from_env()


def test_from_env_raises_when_missing_region(monkeypatch: pytest.MonkeyPatch) -> None:
    _clear_fc_env(monkeypatch)
    monkeypatch.setenv("FC_ACCESS_KEY_ID", "ak")
    monkeypatch.setenv("FC_ACCESS_KEY_SECRET", "sk")
    monkeypatch.setenv("FC_ACCOUNT_ID", "1234567890123456")

    with pytest.raises(ValueError, match="FC_REGION"):
        FC3Config.from_env()
