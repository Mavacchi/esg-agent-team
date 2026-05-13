# esg-emissions

Tool di calcolo emissioni GHG aziendali (Scope 1, 2, 3) **CSRD-ready** per
azienda manifatturiera multi-sito. Sviluppato con il team multi-agente Claude
definito in [`.claude/agents/`](.claude/agents/).

## Caratteristiche

- **GHG Protocol Corporate Standard** completo: Scope 1, 2 dual (location-based +
  market-based), Scope 3 sulle 15 categorie
- **GWP set selezionabile**: AR4 / AR5 / AR6 (default AR6)
- **Audit trail immutabile**: tabella `emissions_consolidated` append-only con
  trigger anti-mutation, bitemporal `valid_from` / `valid_to`, correzioni come
  nuova riga + `superseded_by`
- **Retention 10 anni** conforme CSRD
- **Tracciabilità completa**: ogni record con `factor_source`, `factor_version`,
  `gwp_set`, `methodology`, `calc_timestamp`, `created_by`
- **Dashboard interattivo** Streamlit + plotly con drill-down e intensity metrics
- **Export Excel** multi-foglio e **report PDF** CSRD-ready (ESRS E1)
- **API REST** FastAPI con JWT auth e RBAC (data_steward / esg_manager / auditor)
- **Coverage** 85% globale, 100% sui moduli di calcolo emissioni

## Stack

| Layer | Tecnologia |
|---|---|
| Backend API | FastAPI + Pydantic v2 + SQLAlchemy 2.0 |
| Database | PostgreSQL 16 (append-only + RLS) |
| ETL | pandas / polars + pandera (DQ) |
| Dashboard | Streamlit + plotly |
| Export | openpyxl (Excel) + reportlab (PDF) |
| Auth | python-jose JWT + passlib bcrypt |
| Test | pytest + hypothesis (coverage 85+%) |
| Lint | ruff + mypy strict |
| CI/CD | GitHub Actions + Docker multi-stage |

## Quickstart

### 1. Setup ambiente locale

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pre-commit install
cp .env.example .env  # modifica con i tuoi valori
```

### 2. Avvio stack di sviluppo (Docker)

```bash
docker compose up -d postgres
alembic upgrade head
uvicorn esg_emissions.api.main:app --reload
streamlit run streamlit_app.py
```

API su http://localhost:8000/docs, dashboard su http://localhost:8501.

### 3. Carica dati ESG di esempio

I tuoi dati grezzi vanno in `data/raw/` (gitignored). Formato atteso:

- `scope1_combustione.csv` — combustione diretta + flotta + processo
- `scope2_elettricita.csv` — elettricità acquistata (GO + Grid)
- `scope3_categorie.csv` — categorie GHG Protocol 1-15

Schema dettagliato in [`docs/methodology.md`](docs/methodology.md).

### 4. Esegui il calcolo annuale

```bash
python -m esg_emissions.cli compute --year 2024 --gwp AR6
```

## Struttura

```
esg-emissions/
├── .claude/agents/           # 20 system prompt subagent (15 ESG + 5 generici)
├── .github/workflows/        # CI/CD GitHub Actions
├── data/
│   ├── raw/                  # input non versionato (gitignored)
│   └── processed/            # staging intermedi
├── docs/
│   ├── methodology.md        # boundary, scope, factor catalog
│   └── architecture.md       # design tecnico
├── migrations/               # Alembic
├── src/esg_emissions/
│   ├── api/                  # FastAPI routers + auth + main
│   ├── core/                 # calcoli GHG (gwp, scope1, scope2, scope3, intensity)
│   ├── data/                 # loaders + pandera schemas + dq report
│   ├── db/                   # SQLAlchemy models + repositories + session
│   ├── factors/              # emission factor catalog versionato
│   ├── ui/                   # Streamlit pages
│   └── config.py             # pydantic-settings
├── tests/
│   ├── unit/                 # test per modulo (golden values, hypothesis)
│   └── integration/          # test end-to-end con DB
├── streamlit_app.py          # entry point dashboard
├── Dockerfile                # multi-stage production
├── docker-compose.yml        # stack dev
├── alembic.ini               # config migrations
├── pyproject.toml            # build + ruff + mypy + pytest
└── system_prompts_multi_agent_team.md  # documento master 15 agenti ESG
```

## Workflow di sviluppo con il team multi-agente

Apri il progetto in Claude Code e usa il brief in [`docs/methodology.md`](docs/methodology.md)
per attivare il workflow. Il team segue questa sequenza canonica:

1. `requirements-agent` — chiarisce ambiguità del brief
2. `sustainability-expert-agent` — valida metodologia (GHG Protocol, CSRD)
3. `data-quality-agent` — verifica copertura, missing, outlier sui CSV in `data/raw/`
4. `architect-agent` — design tecnico (schema DB, API, UI)
5. `data-engineer-agent` + `backend-agent` + `data-analyst-agent` + `visualization-agent` — implementazione
6. `test-agent` — test (coverage 85+%, golden values, hypothesis su GWP)
7. `reviewer-agent` — code review qualitativa
8. **`security-agent` + `compliance-agent`** — gate **BLOCCANTI**, devono entrambi emettere `APPROVED` prima del deploy
9. `documentation-agent` — `methodology.md`, README, docstring

## Conformità

- **CSRD** ESRS E1 (climate change): Scope 1/2/3 disclosure + intensity + targets
- **GHG Protocol Corporate Standard** (rev. 2004) + **Scope 2 Guidance** (2015)
- **GRI 305** (emissions) come framework di reporting tradizionale
- **GDPR** art. 5/6/30 per dati personali (FTE, commuting)
- **ISO 14064-1** (carbon footprint organizzativo) come riferimento

## Licenza

Proprietary — uso interno aziendale. Non distribuire.
