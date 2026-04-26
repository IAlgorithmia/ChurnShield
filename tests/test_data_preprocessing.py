import pytest

from src.data_preprocessing import load_config, load_data


def test_load_config_missing_file_has_actionable_error() -> None:
    with pytest.raises(FileNotFoundError) as exc:
        load_config("missing-config.yaml")

    assert "Configuration file not found" in str(exc.value)
    assert "CONFIG_PATH" in str(exc.value)


def test_load_data_missing_file_has_actionable_error() -> None:
    with pytest.raises(FileNotFoundError) as exc:
        load_data("data/raw/does-not-exist.csv")

    message = str(exc.value)
    assert "Raw dataset not found" in message
    assert "Telco-Customer-Churn.csv" in message
