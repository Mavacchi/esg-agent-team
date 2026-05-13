"""Entry point Streamlit dashboard ESG.

Avvio:
    streamlit run streamlit_app.py

Lo scheletro mostra il layout base. La popolazione effettiva delle pagine
e delle visualizzazioni sara gestita dal visualization-agent durante la
fase di implementazione.
"""
from __future__ import annotations

import streamlit as st

st.set_page_config(
    page_title="ESG Emissions Dashboard",
    page_icon=None,
    layout="wide",
    initial_sidebar_state="expanded",
)

st.title("ESG Emissions Dashboard")
st.caption("Inventario emissioni GHG aziendali — Scope 1, 2, 3 — CSRD-ready")

with st.sidebar:
    st.header("Filtri")
    year = st.selectbox(
        "Anno di reporting",
        options=[2024, 2025],
        index=0,
        help="Anno fiscale dell'inventario",
    )
    scope = st.multiselect(
        "Scope",
        options=["1", "2 location-based", "2 market-based", "3"],
        default=["1", "2 location-based", "2 market-based", "3"],
    )
    gwp_set = st.radio(
        "GWP set",
        options=["AR6", "AR5", "AR4"],
        index=0,
        help="Default AR6. Cambia solo per compatibilita storica.",
    )

st.info(
    "Scheletro iniziale. Le pagine vere (Overview, Scope 1, Scope 2, Scope 3, "
    "Intensity metrics, Audit trail) verranno implementate dal "
    "`visualization-agent` durante la Fase 5 del workflow."
)

st.subheader("Metadata sessione")
st.json(
    {
        "reporting_year": year,
        "scope_filter": scope,
        "gwp_set": gwp_set,
        "boundary": "operational_control",  # TBD da sustainability-expert
        "framework": "CSRD ESRS E1",
        "data_quality_status": "pending",
    }
)
