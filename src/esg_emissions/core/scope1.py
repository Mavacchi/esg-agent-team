"""Calcolo emissioni Scope 1 — combustione diretta + flotta + processo.

Categorie supportate:
    - Combustione stazionaria (gas naturale, gasolio per riscaldamento)
    - Combustione mobile (flotta: gasolio_auto, benzina_auto)
    - Emissioni di processo (decarbonatazione CaCO3 -> CaO + CO2)

L'implementazione effettiva verra' completata dal `data-analyst-agent`
in collaborazione con `sustainability-expert-agent`. Questo modulo definisce
le firme delle funzioni e i contratti.
"""
from __future__ import annotations

from typing import Final

import pandas as pd

from esg_emissions.core.gwp import GwpSet

# Fattore stechiometrico decarbonatazione CaCO3 -> CaO + CO2
# Massa molecolare CO2 / Massa molecolare CaCO3 = 44.01 / 100.09 = 0.4397
STECHIOMETRIC_FACTOR_CACO3_TO_CO2: Final[float] = 0.4397  # tCO2 / tCaCO3


def calculate_scope1_combustion(
    activity_data: pd.DataFrame,
    factor_catalog: dict[str, float],
    gwp_set: GwpSet = "AR6",
) -> pd.DataFrame:
    """Calcola emissioni Scope 1 da combustione (stazionaria + mobile).

    Args:
        activity_data: DataFrame con colonne `facility_id`, `fuel_type`,
            `quantity`, `unit`, `reporting_year`.
        factor_catalog: Dict {fuel_type: kgCO2e_per_unit}.
        gwp_set: Set GWP IPCC.

    Returns:
        DataFrame con colonne `facility_id`, `fuel_type`, `tco2e`,
        `factor_source`, `factor_version`, `gwp_set`, `methodology`,
        `calc_timestamp`.

    Raises:
        ValueError: se ci sono quantita' negative o fuel_type non in catalog.
    """
    raise NotImplementedError("Implementazione delegata a data-analyst-agent")


def calculate_scope1_process_decarbonation(
    caco3_consumption_kg: pd.Series,
    facility_id: pd.Series,
    reporting_year: int,
) -> pd.DataFrame:
    """Calcola emissioni di processo da decarbonatazione CaCO3.

    Solo sito IANO produce queste emissioni (cottura ceramica grezza).
    Fattore stechiometrico: 0.4397 tCO2 / t CaCO3 (IPCC 2006 GL Vol.3 Ch.2).
    GWP non applicato (CO2 puro).

    Args:
        caco3_consumption_kg: Consumo CaCO3 in kg per record.
        facility_id: ID sede (atteso "IANO" per tutti i record).
        reporting_year: Anno fiscale.

    Returns:
        DataFrame con colonne `facility_id`, `reporting_year`, `tco2e`,
        `factor_source` = "IPCC_2006_GL_Vol3_Ch2", `methodology` =
        "stoichiometric_caco3_decarbonation".
    """
    raise NotImplementedError("Implementazione delegata a data-analyst-agent")
