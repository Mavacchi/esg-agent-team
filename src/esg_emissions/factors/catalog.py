"""Caricamento e gestione catalog emission factor.

Il catalog vero (file JSON o tabella DB `emission_factors`) sara' popolato
dal `data-engineer-agent` in collaborazione con il
`sustainability-expert-agent`. Vedi `factors/README.md` per la struttura
attesa e le fonti.
"""
from __future__ import annotations

import json
from decimal import Decimal
from pathlib import Path
from typing import Any

from esg_emissions.config import settings


class FactorCatalog:
    """Wrapper per accesso al catalog di emission factor.

    Indicizzazione:
        catalog["DEFRA_2024"]["GAS_NAT"]["Sm³"] -> Decimal kgCO2e/Sm³
    """

    def __init__(self, path: str | Path | None = None) -> None:
        self.path = Path(path or settings.factor_catalog_path)
        self._data: dict[str, Any] = {}
        self._load()

    def _load(self) -> None:
        """Carica catalog da JSON. Se file non esiste, lascia catalog vuoto."""
        if not self.path.exists():
            return
        with self.path.open(encoding="utf-8") as f:
            raw = json.load(f)
        # Converti i valori numerici in Decimal per evitare imprecisioni float
        self._data = self._to_decimal(raw)

    @classmethod
    def _to_decimal(cls, obj: Any) -> Any:  # noqa: ANN401
        if isinstance(obj, dict):
            return {k: cls._to_decimal(v) for k, v in obj.items()}
        if isinstance(obj, list):
            return [cls._to_decimal(v) for v in obj]
        if isinstance(obj, (int, float)) and not isinstance(obj, bool):
            return Decimal(str(obj))
        return obj

    def get(self, source: str, fuel_or_material: str, unit_in: str) -> Decimal:
        """Recupera un fattore di emissione dal catalog.

        Args:
            source: Es. "DEFRA_2024", "ISPRA_2024", "ecoinvent_v3.10".
            fuel_or_material: Es. "GAS_NAT", "argille", "freight_road_tkm".
            unit_in: Unita' di input (es. "Sm³", "t", "tkm", "kWh").

        Returns:
            Fattore in `kgCO2e / unit_in`.

        Raises:
            KeyError: se chiave non presente.
        """
        return self._data[source][fuel_or_material][unit_in]

    def list_sources(self) -> list[str]:
        """Lista delle fonti di fattori caricate."""
        return list(self._data.keys())


# Singleton lazy
_catalog: FactorCatalog | None = None


def get_catalog() -> FactorCatalog:
    """Ritorna l'istanza singleton del catalog."""
    global _catalog
    if _catalog is None:
        _catalog = FactorCatalog()
    return _catalog
