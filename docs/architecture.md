# Architecture

> **Stato**: scheletro iniziale. Sarà completato dall'`architect-agent` durante
> la Fase 4 del workflow.

## Vista a componenti

```
┌─────────────────┐    ┌─────────────────┐
│  Data sources   │    │  External APIs  │
│  (CSV / Excel)  │    │  (factor srcs)  │
└────────┬────────┘    └────────┬────────┘
         │                      │
         v                      v
   ┌───────────────────────────────────┐
   │           ETL Pipeline            │
   │  (pandas / polars + pandera DQ)   │
   └───────────────┬───────────────────┘
                   │
                   v
   ┌───────────────────────────────────┐
   │       PostgreSQL append-only      │
   │  emissions_consolidated + audit   │
   │  + RLS multi-tenant + bitemporal  │
   └───────────────┬───────────────────┘
                   │
        ┌──────────┴──────────┐
        v                     v
┌──────────────┐    ┌──────────────────┐
│   FastAPI    │    │     Streamlit    │
│  REST API    │    │   Dashboard UI   │
│  JWT + RBAC  │    │   plotly + pdf   │
└──────────────┘    └──────────────────┘
```

## Layers

| Layer | Responsabilità | Modulo |
|---|---|---|
| **API** | HTTP, auth, validation, RBAC | `esg_emissions.api` |
| **Service** | Use case, orchestrazione | TBD (`esg_emissions.services`) |
| **Domain** | Calcoli GHG, GWP, formula | `esg_emissions.core` |
| **Repository** | Persistenza, query | `esg_emissions.db` |
| **Data** | ETL, schema validation | `esg_emissions.data` |
| **UI** | Streamlit pages | `esg_emissions.ui` |

## Pattern adottati

- **Ports & Adapters** (Hexagonal Architecture) — il core domain non dipende da
  FastAPI o SQLAlchemy. Repository interfacce definite nel domain, implementazioni
  in `db/`.
- **Append-only ledger** — tabella `emissions_consolidated` immutabile a livello
  DB (trigger anti-mutation), modello di correzione "supersede" non "update".
- **Bitemporal** — `valid_from` / `valid_to` (validità business) + `tx_time`
  (transazione DB) per consentire rebuild storici "as of".

## Schema DB (placeholder)

Da definire da `architect-agent` e `data-engineer-agent`. Tabelle attese:

- `emissions_consolidated` — fact table, append-only
- `emission_factors` — catalog versionato, link by `factor_source` + `factor_version`
- `facilities` — dimensione sedi
- `reporting_periods` — anni fiscali
- `users` — auth + RBAC role
- `audit_emissions_log` — chi/cosa/quando per ogni operazione di scrittura

## Auth / AuthZ

- **JWT** con scope-based claims
- **RBAC** ruoli: `data_steward` (read+insert emission), `esg_manager`
  (read+insert+supersede), `auditor` (read-only, full audit log)
- **RLS** PostgreSQL per multi-tenant (se applicabile)

## Deployment

- **Dev**: docker-compose (postgres + api + streamlit)
- **Staging / Prod**: TBD — Kubernetes o managed service

## Decisioni architetturali aperte (ADR placeholder)

1. **ADR-001**: scelta ORM (SQLAlchemy 2.0 vs SQLModel) — propendo SQLAlchemy 2.0 native
2. **ADR-002**: pandas vs polars per ETL — TBD in base a volume dati
3. **ADR-003**: storage emission factor (DB vs JSON file versionato) — TBD
4. **ADR-004**: streamlit single-app vs multi-page — TBD
5. **ADR-005**: PDF generation (reportlab vs weasyprint) — TBD
