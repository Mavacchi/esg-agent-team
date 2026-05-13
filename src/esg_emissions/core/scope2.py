"""Calcolo emissioni Scope 2 — elettricita' acquistata (dual reporting).

Riferimento normativo: GHG Protocol Scope 2 Guidance (2015).

Calcolo dual obbligatorio:
    - Location-based (LB): fattore medio della rete elettrica geografica
      (es. ISPRA per Italia)
    - Market-based (MB): fattore basato su contratti di acquisto specifici
      (Garanzia d'Origine, PPA, residual mix)

I due valori sono SEMPRE riportati separatamente, mai sommati o aggregati.
"""
from __future__ import annotations

import pandas as pd


def calculate_scope2_dual(
    consumption_kwh: pd.Series,
    lb_factor_kgco2e_per_kwh: pd.Series,
    mb_factor_kgco2e_per_kwh: pd.Series,
    facility_id: pd.Series,
    reporting_year: int,
) -> pd.DataFrame:
    """Calcola Scope 2 location-based e market-based separatamente.

    Args:
        consumption_kwh: Consumo elettrico in kWh per record.
        lb_factor_kgco2e_per_kwh: Fattore location-based (es. ISPRA Italia).
        mb_factor_kgco2e_per_kwh: Fattore market-based (GO certificate, PPA,
            o residual mix per elettricita' senza contratto verde).
        facility_id: ID sede.
        reporting_year: Anno fiscale.

    Returns:
        DataFrame con righe duplicate per scope, una con `scope = "2_LB"` e
        una con `scope = "2_MB"`. Mai unificare i due valori in una somma.

    Raises:
        AssertionError: se consumi negativi.
    """
    assert (consumption_kwh >= 0).all(), "Consumi elettrici negativi non ammessi"
    raise NotImplementedError("Implementazione delegata a data-analyst-agent")


def verify_scope2_quality_criteria(
    contract_type: str,
    has_attribute_disclosure: bool,
    vintage_matches: bool,
    geographic_matches: bool,
) -> tuple[bool, list[str]]:
    """Verifica i 5 Scope 2 Quality Criteria del GHG Protocol Scope 2 Guidance.

    Criteri (per essere considerati validi nel calcolo MB):
        1. Contract instrument (es. GO, REC, PPA): verificato esternamente
        2. Attribute disclosure: emissioni reali del fornitore comunicate
        3. No double counting: certificato ritirato/cancellato
        4. Vintage matching: anno di generazione = anno di consumo
        5. Geographic matching: certificato della stessa area di consumo

    Args:
        contract_type: Tipo contratto (es. "GO_Italy", "PPA", "REC", "Grid").
        has_attribute_disclosure: Fornitore ha disclosure su emission attribute?
        vintage_matches: Vintage certificate = anno di consumo?
        geographic_matches: Certificato Italia per consumo Italia?

    Returns:
        Tupla (is_valid, list_of_violations).
    """
    raise NotImplementedError("Implementazione delegata a sustainability-expert-agent")
