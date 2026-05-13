"""Calcolo emissioni Scope 3 — 15 categorie GHG Protocol.

Categorie supportate (con metodo):
    Cat 1  - Purchased goods and services (mass-based + spend-based)
    Cat 2  - Capital goods (spend-based)
    Cat 3  - Fuel- and energy-related activities (activity-based, WTT+T&D)
    Cat 4  - Upstream transportation (distance-based, tkm)
    Cat 5  - Waste in operations (mass-based)
    Cat 6  - Business travel (spend-based)
    Cat 7  - Employee commuting (distance-based)
    Cat 9  - Downstream transportation (distance-based, tkm)
    Cat 12 - End-of-life of sold products (mass-based)

Categorie 8, 10, 11, 13, 14, 15: materialita' da valutare con
sustainability-expert-agent (default: non calcolate).
"""
from __future__ import annotations

from typing import Literal

import pandas as pd

Scope3Method = Literal["mass-based", "spend-based", "distance-based", "activity-based"]


def calculate_scope3_category(
    category: int,
    activity_data: pd.DataFrame,
    method: Scope3Method,
    factor_catalog: dict[str, dict[str, float]],
) -> pd.DataFrame:
    """Calcola emissioni di una categoria Scope 3 specifica.

    Args:
        category: Numero categoria GHG Protocol (1-15).
        activity_data: DataFrame con dati di attivita'. Colonne attese variano
            per metodo:
            - mass-based: `material`, `quantity_t`, `unit`
            - spend-based: `supplier_sector`, `spend_eur`
            - distance-based: `mode`, `tkm` (o `km` per Cat 7)
            - activity-based: `fuel_type`, `quantity`, `unit`
        method: Metodo di calcolo applicabile.
        factor_catalog: Dict nested {method: {key: factor}}.

    Returns:
        DataFrame con `category`, `subcategory`, `tco2e`, `method`,
        `factor_source`, `factor_version`, `data_quality_score`.

    Raises:
        ValueError: se categoria fuori 1-15 o metodo incompatibile.
    """
    if not 1 <= category <= 15:
        raise ValueError(f"Categoria Scope 3 deve essere 1-15, ricevuto {category}")
    raise NotImplementedError("Implementazione delegata a data-analyst-agent")


def estimate_bootstrap_ci(
    emissions_estimates: pd.Series,
    n_iterations: int = 1000,
    confidence: float = 0.95,
    random_state: int | None = None,
) -> tuple[float, float]:
    """Stima intervallo di confidenza bootstrap per emissioni Scope 3.

    Utile per categorie spend-based dove l'incertezza e' alta (Cat 1 servizi,
    Cat 2 capital goods).

    Args:
        emissions_estimates: Distribuzione di stime emissive.
        n_iterations: Numero di iterazioni bootstrap.
        confidence: Livello di confidenza (default 95%).
        random_state: Seed per riproducibilita'.

    Returns:
        Tupla (lower_bound, upper_bound) in tCO2e.
    """
    raise NotImplementedError("Implementazione delegata a data-analyst-agent")
