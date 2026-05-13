# Methodology — Inventario emissioni GHG

> **Stato documento**: scheletro iniziale. Sarà espanso dal
> `sustainability-expert-agent` e dal `documentation-agent` durante il workflow.
> Tutte le decisioni metodologiche definitive devono passare da
> `sustainability-expert-agent` prima di essere considerate vincolanti.

## 1. Boundary

### 1.1 Boundary organizzativo
- **Approccio**: TBD (operational control / equity-share / financial control)
- **Sedi consolidate**: 7 siti — IANO, VIANO, VIANO_GARGOLA, CASALGRANDE,
  FIORANO, SASSUOLO, FRASSINORO
- **JV / partecipazioni**: TBD

### 1.2 Boundary operativo
- Scope 1: tutte le emissioni dirette
- Scope 2: dual reporting (location-based + market-based)
- Scope 3: 15 categorie GHG Protocol, materialità da confermare

## 2. Periodo di reporting
- Anno fiscale 1 gennaio – 31 dicembre
- Anni disponibili: 2024 (consolidato), 2025 (TBD — verificare con DQ)
- Anno base: TBD (probabilmente 2024)
- Frequenza ricalcolo: annuale

## 3. Scope 1 — Emissioni dirette

### 3.1 Combustione stazionaria
- Gas naturale per cottura ceramica e riscaldamento
- Unità: Sm³
- Fattore: TBD (DEFRA / ISPRA)

### 3.2 Combustione mobile (flotta)
- Gasolio auto, benzina auto
- Unità: litri
- Fattore: TBD (DEFRA)

### 3.3 Emissioni di processo
- **Decarbonatazione CaCO₃ → CaO + CO₂**
- Solo sito IANO
- Fattore stechiometrico: **0.4397 tCO₂ / t CaCO₃**
- GWP non applicato (CO₂ puro, GWP=1 per definizione)
- Riferimento: IPCC 2006 GL Volume 3 Chapter 2

## 4. Scope 2 — Energia acquistata

### 4.1 Elettricità (dual reporting obbligatorio)

| Voce | Location-based | Market-based |
|---|---|---|
| EE_Acquistata_GO | EF Italia ISPRA | EF Garanzia d'Origine (verifica QC) |
| EE_Acquistata_Grid | EF Italia ISPRA | EF Residual mix Italia |

**Scope 2 Quality Criteria** (GHG Protocol Scope 2 Guidance 2015) da verificare
per GO: contract instrument, no double counting, vintage matching, geographic
matching, attribute disclosure.

## 5. Scope 3 — Altre emissioni indirette

| Cat | Nome | Materialità | Metodo | Fonte fattore |
|---|---|---|---|---|
| 1 | Purchased goods and services | Alta | Mass-based + Spend-based | ecoinvent + EXIOBASE |
| 2 | Capital goods | Media | Spend-based | EXIOBASE |
| 3 | Fuel & energy related | Alta | Activity-based (WTT) | DEFRA |
| 4 | Upstream transportation | Alta | Distance-based (tkm) | DEFRA |
| 5 | Waste in operations | Media | Mass-based | DEFRA |
| 6 | Business travel | Bassa | Spend-based | DEFRA |
| 7 | Employee commuting | Media | Distance-based | DEFRA |
| 8 | Upstream leased assets | TBD | TBD | TBD |
| 9 | Downstream transportation | Alta | Distance-based (tkm) | DEFRA |
| 10 | Processing of sold products | TBD | TBD | TBD |
| 11 | Use of sold products | TBD | TBD | TBD |
| 12 | End-of-life sold products | Media | Mass-based | ecoinvent |
| 13 | Downstream leased assets | N/A | — | — |
| 14 | Franchises | N/A | — | — |
| 15 | Investments | TBD | — | — |

## 6. GWP set

- **Default**: IPCC AR6 (CH₄ = 27.9, N₂O = 273)
- **Compatibilità storica**: AR5 supportato (CH₄ = 28, N₂O = 265)
- **Mai mischiare** set nello stesso report
- Set dichiarato esplicitamente nel `gwp_set` di ogni record

## 7. Emission factor catalog

Catalog versionato in `src/esg_emissions/factors/catalog_v2024.json`. Cascata
preferita di sorgenti:

1. **DEFRA UK GHG Conversion Factors** — trasporti, WTT, T&D losses, business travel
2. **ISPRA Italia** — fattore elettrico nazionale LB, residual mix MB
3. **IEA Emission Factors** — backup internazionale
4. **ecoinvent v3.10** — materiali ceramici (Cat 1, Cat 12)
5. **EXIOBASE / CDP supplier sector ratios** — spend-based
6. **IPCC AR6 GWP100** — multi-gas
7. **EPD specifiche fornitore** — sostituiscono ecoinvent quando disponibili

Ogni fattore ha attributi: `factor_source`, `factor_version`, `factor_year`,
`region`, `unit_in`, `unit_out`, `gwp_set`, `last_review_date`.

## 8. Recalculation policy

Ricalcola la baseline (storico) quando si verifica una di queste:

- **Variazione struttura aziendale** > 5% (M&A, dismissioni, outsourcing)
- **Cambio metodologia** (es. nuovo factor catalog, GWP set diverso)
- **Errori materiali** scoperti su dati storici (> 5% sul totale di scope)
- **Cambio boundary organizzativo**

Soglia di significatività: 5% sul totale di scope o 1% sul totale aziendale.

## 9. Audit trail e immutabilità

- Tabella `emissions_consolidated`: **append-only** con trigger
  `deny_update_delete` (PostgreSQL)
- Correzioni: nuova riga + `superseded_by` puntatore al record corretto
- Validità temporale: `valid_from` / `valid_to` (bitemporal)
- Retention minima: **10 anni** (CSRD requirement)
- Audit log separato in `audit_emissions_log` con `user_id`, `action`,
  `ip_address`, `timestamp`
- Backup giornalieri criptati, ritenuti 7 anni offsite

## 10. Verifica esterna

- **Standard**: ISO 14064-3 oppure ISAE 3000
- **Livello assurance**: TBD (limited o reasonable)
- **Verificatore**: TBD
- Documentazione predisposta: questo file + factor catalog + audit log +
  ricalcolo baseline

## 11. Open methodological questions

Da risolvere con `sustainability-expert-agent`:

1. Boundary organizzativo (control vs equity-share)
2. Materialità Scope 3 Cat 8, 10, 11, 13, 14, 15
3. GO Scope 2 Quality Criteria rispettati?
4. Cat 11 (use of sold products) per piastrelle
5. Targets SBTi: orizzonte e ambizione
6. Livello assurance verifica esterna

## 12. References

- WBCSD/WRI (2004), *GHG Protocol Corporate Standard*, rev. ed.
- WRI (2015), *GHG Protocol Scope 2 Guidance*
- WRI (2011), *Corporate Value Chain (Scope 3) Standard*
- IPCC (2021), *AR6 WGI Report*, Chapter 7 (GWP values)
- IPCC (2006), *Guidelines for National GHG Inventories*, Vol. 3 Ch. 2 (process emissions)
- ISO 14064-1:2018, *Quantification and reporting of GHG emissions*
- EFRAG (2023), *ESRS E1 — Climate change*
- DEFRA (annuale), *UK Government GHG Conversion Factors for Company Reporting*
- ISPRA (annuale), *Fattori di emissione per la produzione e il consumo di energia elettrica in Italia*
