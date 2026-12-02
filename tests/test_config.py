import pytest

from latarb.config import ConfigError, build_app_config, get_secret, load_config


def test_load_and_build(tmp_path):
    path = tmp_path / "config.yaml"
    path.write_text(
        "hub: NY4\n"
        "environment: demo\n"
        "detector:\n"
        "  threshold: 1.5\n"
        "latency:\n"
        "  window_size: 100\n",
        encoding="utf-8",
    )
    data = load_config(str(path))
    cfg = build_app_config(data)
    assert cfg.hub == "NY4"
    assert cfg.environment == "demo"
    assert cfg.detector.threshold == 1.5
    assert cfg.latency.window_size == 100


def test_defaults_when_sections_missing():
    cfg = build_app_config({})
    assert cfg.hub == "LD4"
    assert cfg.detector.threshold == 0.5
    assert cfg.latency.window_size == 5000


def test_non_mapping_root_rejected(tmp_path):
    path = tmp_path / "bad.yaml"
    path.write_text("- just\n- a\n- list\n", encoding="utf-8")
    with pytest.raises(ConfigError):
        load_config(str(path))


def test_bad_values_rejected():
    with pytest.raises(ConfigError):
        build_app_config({"detector": {"threshold": "abc"}})
    with pytest.raises(ConfigError):
        build_app_config({"detector": {"threshold": -1}})
    with pytest.raises(ConfigError):
        build_app_config({"latency": {"window_size": 0}})


def test_secrets_come_from_env_only(monkeypatch):
    monkeypatch.delenv("LAI_TEST_SECRET", raising=False)
    with pytest.raises(ConfigError):
        get_secret("LAI_TEST_SECRET")
    monkeypatch.setenv("LAI_TEST_SECRET", "value")
    assert get_secret("LAI_TEST_SECRET") == "value"
    assert get_secret("LAI_MISSING_OPTIONAL", required=False) is None
