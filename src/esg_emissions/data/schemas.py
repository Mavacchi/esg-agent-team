"""Schema pandera per validazione dati input ESG.

Le colonne, i tipi e i constraint riflettono i tre dataset CSV in `data/raw/`:
    - scope1_combustione.csv
    - scope2_elettricita.csv
    - scope3_categorie.csv

L'implementazione completa (regole DQ, soglie outlier per sito/categoria)
verra' fatta dal `data-quality-agent`.
"""
from __future__ import annotations

import pandas as pd
import pandera.pandas as pa
from pandera.typing import Series

FACILITIES = {
    "IANO",
    "VIANO",
    "VIANO_GARGOLA",
    "CASALGRANDE",
    "FIORANO",
    "SASSUOLO",
    "FRASSINORO",
}

FUELS = {"GAS_NAT", "GASOLIO", "BENZINA", "PROCESSO_DECARB"}


class Scope1Schema(pa.DataFrameModel):
    """Schema CSV Scope 1 (combustione diretta + flotta + processo)."""

    scope: Series[int] = pa.Field(eq=1)
    anno: Series[int] = pa.Field(ge=2020, le=2100, alias="Anno")
    codice_sito: Series[str] = pa.Field(isin=FACILITIES, alias="Codice_Sito")
    categoria_s1: Series[str] = pa.Field(alias="Categoria_S1")
    combustibile: Series[str] = pa.Field(isin=FUELS, alias="Combustibile")
    quantita: Series[float] = pa.Field(ge=0, alias="Quantità")
    unita: Series[str] = pa.Field(alias="Unità")

    class Config:
        strict = "filter"
        coerce = True


class Scope2Schema(pa.DataFrameModel):
    """Schema CSV Scope 2 (elettricita' acquistata, GO + Grid)."""

    scope: Series[int] = pa.Field(eq=2)
    anno: Series[int] = pa.Field(ge=2020, le=2100, alias="Anno")
    codice_sito: Series[str] = pa.Field(isin=FACILITIES, alias="Codice_Sito")
    voce_s2: Series[str] = pa.Field(
        isin={"EE_Acquistata_GO", "EE_Acquistata_Grid"},
        alias="Voce_S2",
    )
    quantita: Series[float] = pa.Field(ge=0, alias="Quantità")
    unita: Series[str] = pa.Field(eq="kWh", alias="Unità")

    class Config:
        strict = "filter"
        coerce = True


class Scope3Schema(pa.DataFrameModel):
    """Schema CSV Scope 3 (15 categorie GHG Protocol)."""

    scope: Series[int] = pa.Field(eq=3)
    anno: Series[int] = pa.Field(ge=2020, le=2100, alias="Anno")
    categoria_s3: Series[int] = pa.Field(ge=1, le=15, alias="Categoria_S3")
    sottocategoria: Series[str] = pa.Field(alias="Sottocategoria")
    metodo: Series[str] = pa.Field(
        isin={"Mass-based", "Spend-based", "Distance-based", "Activity-based"},
        alias="Metodo",
    )
    combustibile: Series[str] = pa.Field(nullable=True, alias="Combustibile")
    quantita: Series[float] = pa.Field(ge=0, alias="Quantità")
    unita: Series[str] = pa.Field(
        isin={"t", "tkm", "km", "EUR", "Sm³", "litri", "kWh"},
        alias="Unità",
    )

    class Config:
        strict = "filter"
        coerce = True


def validate_all(
    scope1_df: pd.DataFrame, scope2_df: pd.DataFrame, scope3_df: pd.DataFrame
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Valida i 3 dataset contro i rispettivi schemi pandera.

    Raises:
        pandera.errors.SchemaError: se la validazione fallisce.
    """
    return (
        Scope1Schema.validate(scope1_df),
        Scope2Schema.validate(scope2_df),
        Scope3Schema.validate(scope3_df),
    )
