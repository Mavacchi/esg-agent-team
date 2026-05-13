"""Test modulo GWP — parametrizzati AR4/AR5/AR6.

Verifica i valori GWP100 contro tabelle IPCC ufficiali.
"""
from __future__ import annotations

import pytest
from hypothesis import given
from hypothesis import strategies as st

from esg_emissions.core.gwp import GWP_AR4, GWP_AR5, GWP_AR6, apply_gwp, get_gwp


class TestGwpValues:
    """Verifica valori GWP contro IPCC reference tables."""

    @pytest.mark.parametrize(
        ("gas", "expected"),
        [
            ("CO2", 1.0),
            ("CH4", 25.0),
            ("N2O", 298.0),
            ("SF6", 22800.0),
        ],
    )
    def test_ar4_values(self, gas: str, expected: float) -> None:
        assert GWP_AR4[gas] == expected

    @pytest.mark.parametrize(
        ("gas", "expected"),
        [
            ("CO2", 1.0),
            ("CH4", 28.0),
            ("N2O", 265.0),
            ("SF6", 23500.0),
        ],
    )
    def test_ar5_values(self, gas: str, expected: float) -> None:
        assert GWP_AR5[gas] == expected

    @pytest.mark.parametrize(
        ("gas", "expected"),
        [
            ("CO2", 1.0),
            ("CH4", 27.9),
            ("N2O", 273.0),
            ("SF6", 25200.0),
        ],
    )
    def test_ar6_values(self, gas: str, expected: float) -> None:
        assert GWP_AR6[gas] == expected


class TestGetGwp:
    """Test funzione `get_gwp`."""

    def test_default_set_is_ar6(self) -> None:
        assert get_gwp("CH4") == 27.9

    def test_explicit_set(self) -> None:
        assert get_gwp("CH4", gwp_set="AR4") == 25.0
        assert get_gwp("CH4", gwp_set="AR5") == 28.0
        assert get_gwp("CH4", gwp_set="AR6") == 27.9

    def test_unknown_gas_raises(self) -> None:
        with pytest.raises(KeyError):
            get_gwp("UNKNOWN_GAS")


class TestApplyGwp:
    """Test applicazione GWP a una distribuzione di gas."""

    def test_simple_application(self) -> None:
        result = apply_gwp({"CH4": 1.0, "N2O": 1.0}, gwp_set="AR6")
        assert result["CH4"] == pytest.approx(27.9 / 1000)
        assert result["N2O"] == pytest.approx(273.0 / 1000)

    def test_co2_unchanged(self) -> None:
        result = apply_gwp({"CO2": 1000.0}, gwp_set="AR6")
        assert result["CO2"] == pytest.approx(1.0)

    def test_zero_emissions(self) -> None:
        result = apply_gwp({"CH4": 0.0}, gwp_set="AR6")
        assert result["CH4"] == 0.0

    def test_negative_mass_raises(self) -> None:
        with pytest.raises(ValueError, match="negativa"):
            apply_gwp({"CH4": -1.0})

    @given(mass=st.floats(min_value=0.0, max_value=1e9, allow_nan=False))
    def test_non_negative_property(self, mass: float) -> None:
        """Property test: emissioni risultanti >= 0 per qualsiasi massa >= 0."""
        result = apply_gwp({"CH4": mass}, gwp_set="AR6")
        assert result["CH4"] >= 0

    @pytest.mark.parametrize(
        ("gwp_set", "ch4_factor"),
        [("AR4", 25.0), ("AR5", 28.0), ("AR6", 27.9)],
    )
    def test_gwp_set_parametrized(self, gwp_set: str, ch4_factor: float) -> None:
        """Verifica che il GWP set sia rispettato nei calcoli."""
        result = apply_gwp({"CH4": 1.0}, gwp_set=gwp_set)  # type: ignore[arg-type]
        assert result["CH4"] == pytest.approx(ch4_factor / 1000)
