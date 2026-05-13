"""Fixture pytest condivise."""
from __future__ import annotations

from collections.abc import Generator
from decimal import Decimal

import pandas as pd
import pytest


@pytest.fixture
def sample_scope1_df() -> pd.DataFrame:
    """DataFrame Scope 1 minimale per test."""
    return pd.DataFrame(
        {
            "Anno": [2024, 2024, 2024],
            "Codice_Sito": ["IANO", "SASSUOLO", "IANO"],
            "Categoria_S1": ["Gas_Naturale", "Gasolio_Auto", "Processo_Decarb"],
            "Combustibile": ["GAS_NAT", "GASOLIO", "PROCESSO_DECARB"],
            "Quantità": [22916841.0, 95268.0, 9363616.0],
            "Unità": ["Sm³", "litri", "kg CaCO₃"],
        }
    )


@pytest.fixture
def sample_scope2_df() -> pd.DataFrame:
    """DataFrame Scope 2 minimale per test."""
    return pd.DataFrame(
        {
            "Anno": [2024, 2024],
            "Codice_Sito": ["IANO", "SASSUOLO"],
            "Voce_S2": ["EE_Acquistata_GO", "EE_Acquistata_Grid"],
            "Quantità": [3193698.0, 46786.0],
            "Unità": ["kWh", "kWh"],
        }
    )


@pytest.fixture
def sample_factor_catalog() -> dict[str, dict[str, dict[str, Decimal]]]:
    """Factor catalog minimale per test deterministici.

    Valori indicativi, non da usare per calcoli reali.
    """
    return {
        "DEFRA_2024": {
            "GAS_NAT": {"Sm³": Decimal("2.04")},
            "GASOLIO": {"litri": Decimal("2.51")},
            "BENZINA": {"litri": Decimal("2.18")},
        },
        "ISPRA_2024": {
            "ELECTRICITY_LB_IT": {"kWh": Decimal("0.257")},
            "ELECTRICITY_MB_RESIDUAL_IT": {"kWh": Decimal("0.430")},
            "ELECTRICITY_MB_GO": {"kWh": Decimal("0.0")},
        },
    }


@pytest.fixture
def env_vars(monkeypatch: pytest.MonkeyPatch) -> Generator[None, None, None]:
    """Imposta variabili d'ambiente minime per istanziare Settings nei test."""
    monkeypatch.setenv(
        "DATABASE_URL", "postgresql+psycopg://esg:esg_password@localhost:5432/esg_test"
    )
    monkeypatch.setenv("JWT_SECRET_KEY", "test_secret_key_min_32_chars_for_unittests")
    yield
