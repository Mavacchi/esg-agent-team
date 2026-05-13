# Emission Factor Catalog

Catalog versionato dei fattori di emissione usati dal tool. Le decisioni di
quale fonte usare per quale categoria spettano al `sustainability-expert-agent`.

## Struttura attesa

File JSON `catalog_v2024.json`:

```json
{
  "DEFRA_2024": {
    "GAS_NAT": {
      "Sm³": 2.04,
      "_metadata": {
        "unit_out": "kgCO2e",
        "gwp_set": "AR6",
        "factor_year": 2024,
        "region": "GB",
        "source_url": "https://www.gov.uk/.../ghg-conversion-factors-2024",
        "last_review_date": "2024-03-15"
      }
    },
    "GASOLIO": { "litri": 2.51, "_metadata": {...} }
  },
  "ISPRA_2024": {
    "ELECTRICITY_LB_IT": {
      "kWh": 0.257,
      "_metadata": {
        "unit_out": "kgCO2e",
        "factor_year": 2023,
        "region": "IT",
        "source_url": "https://www.isprambiente.gov.it/.../fattori-emissione",
        "last_review_date": "2024-04-01"
      }
    }
  },
  "ecoinvent_v3.10": {
    "argille": {
      "t": 8.5,
      "_metadata": {
        "unit_out": "kgCO2e",
        "lca_method": "ReCiPe 2016 H/A",
        "system_boundary": "cradle-to-gate"
      }
    }
  }
}
```

## Cascata di sorgenti preferite

1. **DEFRA UK GHG Conversion Factors** — trasporti, WTT, T&D losses, business travel
2. **ISPRA Italia** — fattore elettrico nazionale LB, residual mix MB
3. **IEA Emission Factors** — backup internazionale
4. **ecoinvent v3.10** — materiali ceramici (Cat 1, Cat 12)
5. **EXIOBASE / CDP supplier sector ratios** — spend-based
6. **IPCC AR6 GWP100** — multi-gas
7. **EPD specifiche fornitore** — sostituiscono ecoinvent quando disponibili

## Aggiornamento annuale

A ogni nuovo rilascio annuale (DEFRA esce a maggio, ISPRA a marzo):

1. `sustainability-expert-agent` valuta variazioni significative
2. Se variazione > 5% sui factor principali → trigger recalculation policy
3. Aggiorna file `catalog_vYYYY.json` (versione nuova, non overwrite)
4. Aggiorna `docs/methodology.md` con changelog
5. `compliance-agent` verifica audit trail della modifica

## Stato attuale

**File `catalog_v2024.json` non ancora popolato.** Sara' generato dal
`data-engineer-agent` con i fattori effettivi dalle fonti sopra elencate.
