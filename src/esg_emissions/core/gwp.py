"""Global Warming Potential (GWP) sets — IPCC AR4, AR5, AR6.

Riferimenti:
    - IPCC AR4 (2007), Working Group I, Table 2.14
    - IPCC AR5 (2013), Working Group I, Chapter 8, Table 8.7
    - IPCC AR6 (2021), Working Group I, Chapter 7, Table 7.15

Tutti i valori sono GWP100 (orizzonte 100 anni), no climate-carbon feedback
(per coerenza con framework di reporting volontario e CSRD ESRS E1).
"""
from __future__ import annotations

from typing import Final, Literal

GwpSet = Literal["AR4", "AR5", "AR6"]

# GWP100 values per i gas serra principali.
# Chiavi: simbolo gas. Valori: GWP100 senza c-c feedback.
GWP_AR4: Final[dict[str, float]] = {
    "CO2": 1.0,
    "CH4": 25.0,
    "N2O": 298.0,
    "HFC-134a": 1430.0,
    "HFC-32": 675.0,
    "HFC-125": 3500.0,
    "HFC-152a": 124.0,
    "SF6": 22800.0,
    "NF3": 17200.0,
}

GWP_AR5: Final[dict[str, float]] = {
    "CO2": 1.0,
    "CH4": 28.0,
    "N2O": 265.0,
    "HFC-134a": 1300.0,
    "HFC-32": 677.0,
    "HFC-125": 3170.0,
    "HFC-152a": 138.0,
    "SF6": 23500.0,
    "NF3": 16100.0,
}

GWP_AR6: Final[dict[str, float]] = {
    "CO2": 1.0,
    "CH4": 27.9,  # fossil CH4; biogenic = 27.0
    "N2O": 273.0,
    "HFC-134a": 1530.0,
    "HFC-32": 771.0,
    "HFC-125": 3740.0,
    "HFC-152a": 164.0,
    "SF6": 25200.0,
    "NF3": 17400.0,
}

GWP_SETS: Final[dict[GwpSet, dict[str, float]]] = {
    "AR4": GWP_AR4,
    "AR5": GWP_AR5,
    "AR6": GWP_AR6,
}


def get_gwp(gas: str, gwp_set: GwpSet = "AR6") -> float:
    """Ritorna il GWP100 di un gas serra per il set IPCC selezionato.

    Args:
        gas: Simbolo del gas (es. "CH4", "N2O", "HFC-134a").
        gwp_set: Set IPCC AR4 / AR5 / AR6 (default AR6).

    Returns:
        GWP100 del gas (adimensionale, riferito a CO2 = 1).

    Raises:
        KeyError: se il gas non e' presente nel set.
    """
    return GWP_SETS[gwp_set][gas]


def apply_gwp(
    activity_kg: dict[str, float],
    gwp_set: GwpSet = "AR6",
) -> dict[str, float]:
    """Applica il GWP a una distribuzione di gas convertendo in CO2 equivalente.

    Args:
        activity_kg: Dizionario {gas: massa_in_kg} (es. {"CH4": 1.5, "N2O": 0.02}).
        gwp_set: Set IPCC da usare (default AR6).

    Returns:
        Dizionario {gas: tCO2e}.

    Example:
        >>> apply_gwp({"CH4": 1.0, "N2O": 1.0}, gwp_set="AR6")
        {'CH4': 0.0279, 'N2O': 0.273}
    """
    KG_PER_TONNE: Final[int] = 1000
    result: dict[str, float] = {}
    for gas, mass_kg in activity_kg.items():
        if mass_kg < 0:
            raise ValueError(f"Massa negativa non ammessa per {gas}: {mass_kg}")
        gwp = get_gwp(gas, gwp_set)
        result[gas] = mass_kg * gwp / KG_PER_TONNE
    return result
