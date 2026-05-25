
import math
from dataclasses import dataclass
from typing import Dict, List, Tuple

import numpy as np
import pandas as pd
import streamlit as st
import plotly.graph_objects as go
import plotly.express as px

st.set_page_config(
    page_title="SSA EV & Hydrogen Policy Tools",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# -----------------------------
# Data
# -----------------------------
COUNTRY_PROFILES = {
    "Kenya": {
        "region": "East Africa",
        "currency": "USD",
        "electricity_price": 0.15,
        "fuel_price": 1.40,
        "import_duty_ev": 0.25,
        "import_duty_ice": 0.25,
        "vat": 0.16,
        "financing_rate": 0.15,
        "ev_example_price": 32000,
        "ice_example_price": 18000,
        "h2": {"solar": 4.0, "wind": 3.0, "water": 3.0, "economics": 3.0, "demand": 3.5, "infra": 3.0, "policy": 3.2, "risk": 3.0},
    },
    "South Africa": {
        "region": "Southern Africa",
        "currency": "USD",
        "electricity_price": 0.11,
        "fuel_price": 1.30,
        "import_duty_ev": 0.25,
        "import_duty_ice": 0.18,
        "vat": 0.15,
        "financing_rate": 0.12,
        "ev_example_price": 38000,
        "ice_example_price": 22000,
        "h2": {"solar": 4.2, "wind": 4.1, "water": 2.8, "economics": 3.5, "demand": 4.0, "infra": 4.0, "policy": 3.6, "risk": 3.1},
    },
    "Ghana": {
        "region": "West Africa",
        "currency": "USD",
        "electricity_price": 0.12,
        "fuel_price": 1.35,
        "import_duty_ev": 0.22,
        "import_duty_ice": 0.22,
        "vat": 0.125,
        "financing_rate": 0.16,
        "ev_example_price": 28000,
        "ice_example_price": 16000,
        "h2": {"solar": 4.1, "wind": 2.8, "water": 3.1, "economics": 3.2, "demand": 3.4, "infra": 2.9, "policy": 3.3, "risk": 3.0},
    },
    "Nigeria": {
        "region": "West Africa",
        "currency": "USD",
        "electricity_price": 0.13,
        "fuel_price": 1.20,
        "import_duty_ev": 0.25,
        "import_duty_ice": 0.30,
        "vat": 0.075,
        "financing_rate": 0.18,
        "ev_example_price": 30000,
        "ice_example_price": 17000,
        "h2": {"solar": 4.2, "wind": 2.7, "water": 3.0, "economics": 2.8, "demand": 3.6, "infra": 2.6, "policy": 2.8, "risk": 2.5},
    },
    "Tanzania": {
        "region": "East Africa",
        "currency": "USD",
        "electricity_price": 0.13,
        "fuel_price": 1.30,
        "import_duty_ev": 0.20,
        "import_duty_ice": 0.20,
        "vat": 0.18,
        "financing_rate": 0.17,
        "ev_example_price": 29000,
        "ice_example_price": 17000,
        "h2": {"solar": 4.0, "wind": 3.0, "water": 3.4, "economics": 3.0, "demand": 3.1, "infra": 2.9, "policy": 3.0, "risk": 3.1},
    },
    "Rwanda": {
        "region": "East Africa",
        "currency": "USD",
        "electricity_price": 0.16,
        "fuel_price": 1.45,
        "import_duty_ev": 0.18,
        "import_duty_ice": 0.25,
        "vat": 0.18,
        "financing_rate": 0.16,
        "ev_example_price": 27000,
        "ice_example_price": 16000,
        "h2": {"solar": 3.7, "wind": 2.6, "water": 3.1, "economics": 2.9, "demand": 3.0, "infra": 2.7, "policy": 3.5, "risk": 3.3},
    },
    "Uganda": {
        "region": "East Africa",
        "currency": "USD",
        "electricity_price": 0.14,
        "fuel_price": 1.35,
        "import_duty_ev": 0.18,
        "import_duty_ice": 0.25,
        "vat": 0.18,
        "financing_rate": 0.16,
        "ev_example_price": 28000,
        "ice_example_price": 16000,
        "h2": {"solar": 3.8, "wind": 2.8, "water": 4.0, "economics": 3.0, "demand": 3.0, "infra": 2.7, "policy": 3.0, "risk": 3.2},
    },
    "Namibia": {
        "region": "Southern Africa",
        "currency": "USD",
        "electricity_price": 0.12,
        "fuel_price": 1.40,
        "import_duty_ev": 0.20,
        "import_duty_ice": 0.20,
        "vat": 0.15,
        "financing_rate": 0.14,
        "ev_example_price": 34000,
        "ice_example_price": 19000,
        "h2": {"solar": 4.8, "wind": 4.4, "water": 2.4, "economics": 4.0, "demand": 2.8, "infra": 3.1, "policy": 3.4, "risk": 3.4},
    },
    "Zimbabwe": {
        "region": "Southern Africa",
        "currency": "USD",
        "electricity_price": 0.16,
        "fuel_price": 1.45,
        "import_duty_ev": 0.20,
        "import_duty_ice": 0.25,
        "vat": 0.15,
        "financing_rate": 0.20,
        "ev_example_price": 30000,
        "ice_example_price": 17000,
        "h2": {"solar": 4.2, "wind": 3.2, "water": 2.8, "economics": 2.7, "demand": 2.8, "infra": 2.5, "policy": 2.4, "risk": 2.3},
    },
    "Senegal": {
        "region": "West Africa",
        "currency": "USD",
        "electricity_price": 0.17,
        "fuel_price": 1.40,
        "import_duty_ev": 0.22,
        "import_duty_ice": 0.25,
        "vat": 0.18,
        "financing_rate": 0.17,
        "ev_example_price": 29000,
        "ice_example_price": 17000,
        "h2": {"solar": 4.4, "wind": 3.7, "water": 2.7, "economics": 3.1, "demand": 3.0, "infra": 3.0, "policy": 3.1, "risk": 3.1},
    },
    "Ethiopia": {
        "region": "East Africa",
        "currency": "USD",
        "electricity_price": 0.08,
        "fuel_price": 1.50,
        "import_duty_ev": 0.15,
        "import_duty_ice": 0.20,
        "vat": 0.15,
        "financing_rate": 0.17,
        "ev_example_price": 30000,
        "ice_example_price": 17000,
        "h2": {"solar": 4.6, "wind": 4.0, "water": 3.6, "economics": 3.7, "demand": 3.2, "infra": 2.8, "policy": 3.5, "risk": 3.0},
    },
    "Botswana": {
        "region": "Southern Africa",
        "currency": "USD",
        "electricity_price": 0.13,
        "fuel_price": 1.35,
        "import_duty_ev": 0.20,
        "import_duty_ice": 0.20,
        "vat": 0.14,
        "financing_rate": 0.13,
        "ev_example_price": 33000,
        "ice_example_price": 19000,
        "h2": {"solar": 4.7, "wind": 3.6, "water": 2.5, "economics": 3.5, "demand": 2.6, "infra": 3.0, "policy": 3.0, "risk": 3.5},
    },
    "Zambia": {
        "region": "Southern Africa",
        "currency": "USD",
        "electricity_price": 0.12,
        "fuel_price": 1.40,
        "import_duty_ev": 0.20,
        "import_duty_ice": 0.25,
        "vat": 0.16,
        "financing_rate": 0.17,
        "ev_example_price": 30000,
        "ice_example_price": 17000,
        "h2": {"solar": 4.3, "wind": 3.2, "water": 3.8, "economics": 3.1, "demand": 2.8, "infra": 2.8, "policy": 3.0, "risk": 3.0},
    },
    "Mozambique": {
        "region": "Southern Africa",
        "currency": "USD",
        "electricity_price": 0.11,
        "fuel_price": 1.35,
        "import_duty_ev": 0.20,
        "import_duty_ice": 0.25,
        "vat": 0.17,
        "financing_rate": 0.18,
        "ev_example_price": 29000,
        "ice_example_price": 17000,
        "h2": {"solar": 4.5, "wind": 3.8, "water": 4.1, "economics": 3.0, "demand": 2.7, "infra": 2.6, "policy": 2.9, "risk": 2.9},
    },
}

VEHICLE_DEFAULTS = {
    "Sedan": {"ev_eff": 5.8, "ice_l_per_100km": 7.0, "battery_cost": 5000, "engine_overhaul": 2500},
    "SUV": {"ev_eff": 5.0, "ice_l_per_100km": 9.5, "battery_cost": 6500, "engine_overhaul": 3200},
    "2-3 Wheeler": {"ev_eff": 20.0, "ice_l_per_100km": 3.0, "battery_cost": 1200, "engine_overhaul": 600},
    "Taxi": {"ev_eff": 5.4, "ice_l_per_100km": 8.0, "battery_cost": 6000, "engine_overhaul": 2800},
    "Bus": {"ev_eff": 1.4, "ice_l_per_100km": 28.0, "battery_cost": 30000, "engine_overhaul": 10000},
}

SENSITIVITY_LEVELS = [-0.5, -0.3, 0.0, 0.3, 0.5]


# -----------------------------
# Helpers
# -----------------------------
def pmt(rate_annual: float, term_months: int, principal: float) -> float:
    if principal <= 0:
        return 0.0
    r = rate_annual / 12.0
    if abs(r) < 1e-9:
        return principal / term_months
    return principal * (r * (1 + r) ** term_months) / ((1 + r) ** term_months - 1)


def clamp(x, lo, hi):
    return max(lo, min(hi, x))


def format_money(x):
    return f"${x:,.0f}"


def classify_break_even(year):
    if year is None:
        return "No break-even within horizon"
    if year <= 3:
        return "Very fast"
    if year <= 6:
        return "Fast"
    if year <= 10:
        return "Moderate"
    return "Slow"


def recommendation_from_hfi(hfi: float) -> str:
    if hfi >= 4.5:
        return "Highly feasible — proceed to detailed feasibility study."
    if hfi >= 4.0:
        return "Feasible — proceed, but target the main bottleneck first."
    if hfi >= 3.0:
        return "Moderately feasible — pilot project or conditional investment."
    if hfi >= 2.0:
        return "Challenging — policy support and de-risking required."
    return "Not recommended at this stage — revisit after structural changes."


def hydrate_defaults(country: str) -> dict:
    return COUNTRY_PROFILES.get(country, {
        "region": "Editable",
        "currency": "USD",
        "electricity_price": 0.12,
        "fuel_price": 1.40,
        "import_duty_ev": 0.20,
        "import_duty_ice": 0.20,
        "vat": 0.15,
        "financing_rate": 0.15,
        "ev_example_price": 30000,
        "ice_example_price": 18000,
        "h2": {"solar": 3.5, "wind": 3.0, "water": 3.0, "economics": 3.0, "demand": 3.0, "infra": 3.0, "policy": 3.0, "risk": 3.0},
    })


def compute_ev_ice_tco(params: dict) -> Tuple[pd.DataFrame, dict]:
    years = np.arange(1, params["analysis_years"] + 1)
    discount_rate = params["discount_rate"]
    inflation = params["inflation_rate"]
    mileage0 = params["annual_mileage"]
    mileage_growth = params["mileage_growth"]

    ev_loan_amt = params["ev_price"] * params["loan_pct"]
    ice_loan_amt = params["ice_price"] * params["loan_pct"]
    ev_monthly_payment = pmt(params["interest_rate"], params["loan_term_months"], ev_loan_amt) if params["financing"] == "Loan" else 0.0
    ice_monthly_payment = pmt(params["interest_rate"], params["loan_term_months"], ice_loan_amt) if params["financing"] == "Loan" else 0.0

    rows = []
    ev_cum = 0.0
    ice_cum = 0.0

    for y in years:
        mileage = mileage0 * ((1 + mileage_growth) ** (y - 1))
        annual_km = mileage

        # EV
        ev_upfront = params["ev_price"] * (1 + params["ev_import_duty"]) * (1 + params["vat"]) - params["ev_subsidy"] if y == 1 else 0.0
        ev_energy_kwh = annual_km / params["ev_efficiency"] * (1 + params["charging_loss"])
        ev_energy_cost = ev_energy_kwh * params["electricity_price"]
        ev_maint = params["ev_maint_pct"] * params["ev_price"] * ((1 + inflation) ** (y - 1))
        ev_tires = params["tire_cost"] / 4.0 if y % 4 == 0 else 0.0
        ev_insurance = params["ev_insurance_pct"] * params["ev_price"] * ((1 + inflation) ** (y - 1))
        ev_reg = params["ev_reg_fee"] * ((1 + inflation) ** (y - 1))
        ev_replace = params["battery_cost"] * ((1 + inflation) ** (y - 1)) if y == params["battery_year"] else 0.0
        ev_fin = ev_monthly_payment * 12 if params["financing"] == "Loan" and y <= params["loan_term_months"] / 12 else 0.0
        ev_total = ev_upfront + ev_energy_cost + ev_maint + ev_tires + ev_insurance + ev_reg + ev_replace + ev_fin

        # ICE
        ice_upfront = params["ice_price"] * (1 + params["ice_import_duty"]) * (1 + params["vat"]) - params["ice_subsidy"] if y == 1 else 0.0
        ice_fuel_l = annual_km * params["ice_l_per_100km"] / 100.0
        ice_fuel_cost = ice_fuel_l * params["fuel_price"] * ((1 + inflation) ** (y - 1))
        ice_maint = params["ice_maint_pct"] * params["ice_price"] * ((1 + inflation) ** (y - 1))
        ice_tires = params["tire_cost"] / 4.0 if y % 4 == 0 else 0.0
        ice_insurance = params["ice_insurance_pct"] * params["ice_price"] * ((1 + inflation) ** (y - 1))
        ice_reg = params["ice_reg_fee"] * ((1 + inflation) ** (y - 1))
        ice_overhaul = params["engine_overhaul"] * ((1 + inflation) ** (y - 1)) if y == params["engine_overhaul_year"] else 0.0
        ice_fin = ice_monthly_payment * 12 if params["financing"] == "Loan" and y <= params["loan_term_months"] / 12 else 0.0
        ice_total = ice_upfront + ice_fuel_cost + ice_maint + ice_tires + ice_insurance + ice_reg + ice_overhaul + ice_fin

        # PV
        df = (1 + discount_rate) ** y
        ev_pv = ev_total / df
        ice_pv = ice_total / df
        ev_cum += ev_pv
        ice_cum += ice_pv

        rows.append({
            "Year": y,
            "Annual Mileage (km)": annual_km,
            "EV Total": ev_total,
            "ICE Total": ice_total,
            "EV PV": ev_pv,
            "ICE PV": ice_pv,
            "EV Cum PV": ev_cum,
            "ICE Cum PV": ice_cum,
            "EV Upfront": ev_upfront,
            "EV Energy": ev_energy_cost,
            "EV Maintenance": ev_maint,
            "EV Tires": ev_tires,
            "EV Insurance": ev_insurance,
            "EV Registration": ev_reg,
            "EV Replacement": ev_replace,
            "EV Financing": ev_fin,
            "ICE Upfront": ice_upfront,
            "ICE Fuel": ice_fuel_cost,
            "ICE Maintenance": ice_maint,
            "ICE Tires": ice_tires,
            "ICE Insurance": ice_insurance,
            "ICE Registration": ice_reg,
            "ICE Replacement": ice_overhaul,
            "ICE Financing": ice_fin,
        })

    df = pd.DataFrame(rows)
    be_year = None
    for _, r in df.iterrows():
        if r["EV Cum PV"] <= r["ICE Cum PV"]:
            be_year = int(r["Year"])
            break

    total_ev = df["EV PV"].sum()
    total_ice = df["ICE PV"].sum()
    total_km = df["Annual Mileage (km)"].sum()
    ev_cost_km = total_ev / total_km if total_km else np.nan
    ice_cost_km = total_ice / total_km if total_km else np.nan

    summary = {
        "break_even_year": be_year,
        "ev_total_pv": total_ev,
        "ice_total_pv": total_ice,
        "difference": total_ev - total_ice,
        "ev_cost_per_km": ev_cost_km,
        "ice_cost_per_km": ice_cost_km,
        "total_km": total_km,
        "annual_savings_after_be": (df.loc[df["Year"] >= (be_year or params["analysis_years"]), "ICE PV"].sum() - df.loc[df["Year"] >= (be_year or params["analysis_years"]), "EV PV"].sum()) if be_year else None,
    }
    return df, summary


def run_sensitivity(base_params: dict, base_value_key: str, metric: str):
    results = []
    labels = ["-50%", "-30%", "Base", "+30%", "+50%"]
    factors = [0.5, 0.7, 1.0, 1.3, 1.5]
    for label, f in zip(labels, factors):
        p = dict(base_params)
        p[base_value_key] = base_params[base_value_key] * f
        df, summary = compute_ev_ice_tco(p)
        value = summary["break_even_year"] if metric == "break_even_year" else summary["difference"]
        results.append({"Scenario": label, "Value": value, "Factor": f})
    return pd.DataFrame(results)


def compute_hfi(profile: dict, user_inputs: dict) -> dict:
    # Scores are kept on a 0-5 scale.
    solar = clamp((user_inputs["ghi"] / 5.5) * 2.5 + (user_inputs["solar_cf"] / 25.0) * 1.5 + user_inputs["solar_land_score"], 0, 5)
    wind = clamp((user_inputs["wind_speed"] / 8.5) * 2.5 + (user_inputs["wind_cf"] / 40.0) * 1.5 + user_inputs["wind_land_score"], 0, 5)
    water = clamp((user_inputs["rainfall"] / 800.0) * 2.0 + (user_inputs["groundwater"] / 200.0) * 2.0 + user_inputs["water_conflict_score"], 0, 5)
    resource = (solar * 0.4) + (wind * 0.35) + (water * 0.25)

    capex_score = clamp(5 - (user_inputs["electrolyzer_capex"] - 500) / 300, 0, 5)
    elec_score = clamp(5 - user_inputs["grid_electricity"] * 20, 0, 5)
    scale_score = clamp(user_inputs["project_mw"] / 20, 0, 5)
    economics = (capex_score * 0.3) + (elec_score * 0.5) + (scale_score * 0.2)

    domestic = clamp(user_inputs["industrial_demand_score"], 0, 5)
    export = clamp((user_inputs["export_market_score"] * 0.6) + (user_inputs["logistics_viability"] * 0.4), 0, 5)
    demand = (domestic * 0.45) + (export * 0.40) + (user_inputs["policy_market_support"] * 0.15)

    grid_score = clamp((user_inputs["grid_capacity_mw"] / 500) * 2 + user_inputs["grid_stability"] * 2 + user_inputs["connection_cost_score"], 0, 5)
    logistics = clamp((user_inputs["port_score"] * 0.3) + (user_inputs["road_score"] * 0.3) + (user_inputs["rail_score"] * 0.2) + (user_inputs["pipeline_score"] * 0.2), 0, 5)
    infra = (grid_score * 0.5) + (logistics * 0.35) + (user_inputs["supply_chain_score"] * 0.15)

    policy = clamp(user_inputs["strategy_score"] + user_inputs["gov_support_score"] + user_inputs["carbon_price_score"], 0, 5)
    finance = clamp(user_inputs["concessional_score"] + user_inputs["dfi_score"] + user_inputs["green_bond_score"], 0, 5)
    risk_penalty = (user_inputs["risk_score"] * 0.2)
    policy_finance = max(1.0, (policy * 0.6) + (finance * 0.4) - risk_penalty)

    hfi = (resource * 0.25) + (economics * 0.25) + (demand * 0.20) + (infra * 0.15) + (policy_finance * 0.15)

    return {
        "solar": solar, "wind": wind, "water": water, "resource": resource,
        "capex_score": capex_score, "elec_score": elec_score, "scale_score": scale_score, "economics": economics,
        "domestic": domestic, "export": export, "demand": demand,
        "grid_score": grid_score, "logistics": logistics, "infra": infra,
        "policy": policy, "finance": finance, "policy_finance": policy_finance,
        "hfi": hfi,
    }


def hfi_color(score: float) -> str:
    if score >= 4.5:
        return "🟢"
    if score >= 4.0:
        return "🟢"
    if score >= 3.0:
        return "🟡"
    if score >= 2.0:
        return "🟠"
    return "🔴"


def to_country_df() -> pd.DataFrame:
    rows = []
    for country, v in COUNTRY_PROFILES.items():
        rows.append({
            "Country": country,
            "Region": v["region"],
            "Electricity Price (USD/kWh)": v["electricity_price"],
            "Fuel Price (USD/liter)": v["fuel_price"],
            "EV Import Duty": v["import_duty_ev"],
            "ICE Import Duty": v["import_duty_ice"],
            "VAT": v["vat"],
            "Financing Rate": v["financing_rate"],
        })
    return pd.DataFrame(rows).sort_values("Country")


# -----------------------------
# UI
# -----------------------------
st.title("⚡ SSA EV & Hydrogen Policy Tools")
st.caption(
    "Interactive policy analysis tools for EV total cost of ownership and hydrogen feasibility across Sub-Saharan Africa."
)

with st.sidebar:
    st.header("Workspace")
    country = st.selectbox("Select country", sorted(COUNTRY_PROFILES.keys()))
    tool_mode = st.radio("Tool", ["EV TCO", "Hydrogen Feasibility", "Country Comparison"], index=0)
    st.markdown("---")
    st.info("This is a starter policy platform. You can plug in official country data later via CSV upload or API feeds.")

profile = hydrate_defaults(country)

tabs = st.tabs(["EV TCO Tool", "Hydrogen Feasibility Tool", "Country Comparison", "Deployment Guide"])

# -----------------------------
# EV TCO
# -----------------------------
with tabs[0]:
    st.subheader("EV vs ICE Total Cost of Ownership")
    c1, c2, c3 = st.columns([1.1, 1.0, 1.1])

    with c1:
        vehicle_type = st.selectbox("Vehicle type", list(VEHICLE_DEFAULTS.keys()), index=0)
        use_case = st.selectbox("Primary use case", ["Urban", "Periurban", "Commercial"])
        analysis_years = st.slider("Analysis period (years)", 5, 20, 20)
        annual_mileage = st.number_input("Annual mileage (km/year)", min_value=1000, max_value=100000, value=20000, step=500)
        mileage_growth = st.slider("Annual mileage growth (%)", 0.0, 5.0, 1.0, 0.1) / 100.0
        financing = st.selectbox("Financing option", ["Cash", "Loan", "Lease"])
        loan_pct = st.slider("Loan amount (% of vehicle price)", 0, 100, 80) / 100.0
        interest_rate = st.slider("Interest rate (%)", 0.0, 30.0, float(profile["financing_rate"] * 100), 0.25) / 100.0
        loan_term_months = st.slider("Loan term (months)", 12, 84, 60, 6)

    with c2:
        ev_price = st.number_input("EV list price (USD)", min_value=0.0, value=float(profile["ev_example_price"]), step=500.0)
        ice_price = st.number_input("ICE list price (USD)", min_value=0.0, value=float(profile["ice_example_price"]), step=500.0)
        ev_import_duty = st.slider("EV import duty (%)", 0.0, 100.0, float(profile["import_duty_ev"] * 100), 0.5) / 100.0
        ice_import_duty = st.slider("ICE import duty (%)", 0.0, 100.0, float(profile["import_duty_ice"] * 100), 0.5) / 100.0
        vat = st.slider("VAT (%)", 0.0, 100.0, float(profile["vat"] * 100), 0.5) / 100.0
        ev_subsidy = st.number_input("EV purchase subsidy (USD)", min_value=0.0, value=0.0, step=500.0)
        ice_subsidy = st.number_input("ICE purchase subsidy (USD)", min_value=0.0, value=0.0, step=500.0)
        electricity_price = st.number_input("Electricity price (USD/kWh)", min_value=0.0, value=float(profile["electricity_price"]), step=0.01, format="%.3f")
        fuel_price = st.number_input("Fuel price (USD/liter)", min_value=0.0, value=float(profile["fuel_price"]), step=0.01, format="%.3f")

    with c3:
        default = VEHICLE_DEFAULTS[vehicle_type]
        ev_efficiency = st.number_input("EV efficiency (km/kWh)", min_value=0.1, value=float(default["ev_eff"]), step=0.1, format="%.2f")
        ice_l_per_100km = st.number_input("ICE fuel efficiency (L/100km)", min_value=0.1, value=float(default["ice_l_per_100km"]), step=0.1, format="%.2f")
        charging_loss = st.slider("Charging loss factor (%)", 0.0, 20.0, 4.0, 0.5) / 100.0
        ev_maint_pct = st.slider("EV maintenance (% of vehicle price/year)", 0.0, 5.0, 0.8, 0.1) / 100.0
        ice_maint_pct = st.slider("ICE maintenance (% of vehicle price/year)", 0.0, 5.0, 2.0, 0.1) / 100.0
        tire_cost = st.number_input("Tire replacement cost (USD/set)", min_value=0.0, value=180.0, step=20.0)
        ev_insurance_pct = st.slider("EV insurance (% of vehicle price/year)", 0.0, 5.0, 1.0, 0.1) / 100.0
        ice_insurance_pct = st.slider("ICE insurance (% of vehicle price/year)", 0.0, 5.0, 0.8, 0.1) / 100.0
        ev_reg_fee = st.number_input("EV annual registration/tax (USD)", min_value=0.0, value=150.0, step=10.0)
        ice_reg_fee = st.number_input("ICE annual registration/tax (USD)", min_value=0.0, value=200.0, step=10.0)
        battery_year = st.slider("Battery replacement year", 5, 15, 8)
        battery_cost = st.number_input("Battery replacement cost (USD)", min_value=0.0, value=float(default["battery_cost"]), step=500.0)
        engine_overhaul_year = st.slider("Engine overhaul year", 5, 15, 10)
        engine_overhaul = st.number_input("Engine overhaul cost (USD)", min_value=0.0, value=float(default["engine_overhaul"]), step=500.0)
        discount_rate = st.slider("Discount rate (%)", 0.0, 20.0, 8.0, 0.25) / 100.0
        inflation_rate = st.slider("Inflation rate (%)", 0.0, 20.0, 4.0, 0.25) / 100.0

    params = {
        "analysis_years": analysis_years,
        "annual_mileage": float(annual_mileage),
        "mileage_growth": float(mileage_growth),
        "discount_rate": float(discount_rate),
        "inflation_rate": float(inflation_rate),
        "financing": financing,
        "loan_pct": float(loan_pct),
        "interest_rate": float(interest_rate),
        "loan_term_months": int(loan_term_months),
        "ev_price": float(ev_price),
        "ice_price": float(ice_price),
        "ev_import_duty": float(ev_import_duty),
        "ice_import_duty": float(ice_import_duty),
        "vat": float(vat),
        "ev_subsidy": float(ev_subsidy),
        "ice_subsidy": float(ice_subsidy),
        "electricity_price": float(electricity_price),
        "fuel_price": float(fuel_price),
        "ev_efficiency": float(ev_efficiency),
        "ice_l_per_100km": float(ice_l_per_100km),
        "charging_loss": float(charging_loss),
        "ev_maint_pct": float(ev_maint_pct),
        "ice_maint_pct": float(ice_maint_pct),
        "tire_cost": float(tire_cost),
        "ev_insurance_pct": float(ev_insurance_pct),
        "ice_insurance_pct": float(ice_insurance_pct),
        "ev_reg_fee": float(ev_reg_fee),
        "ice_reg_fee": float(ice_reg_fee),
        "battery_year": int(battery_year),
        "battery_cost": float(battery_cost),
        "engine_overhaul_year": int(engine_overhaul_year),
        "engine_overhaul": float(engine_overhaul),
    }

    tco_df, summary = compute_ev_ice_tco(params)

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Break-even year", summary["break_even_year"] or "No break-even")
    m2.metric("EV total PV", format_money(summary["ev_total_pv"]))
    m3.metric("ICE total PV", format_money(summary["ice_total_pv"]))
    m4.metric("EV vs ICE", format_money(summary["difference"]))

    left, right = st.columns(2)

    with left:
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=tco_df["Year"], y=tco_df["EV Cum PV"], mode="lines+markers", name="EV cumulative PV"))
        fig.add_trace(go.Scatter(x=tco_df["Year"], y=tco_df["ICE Cum PV"], mode="lines+markers", name="ICE cumulative PV"))
        if summary["break_even_year"]:
            be = tco_df.loc[tco_df["Year"] == summary["break_even_year"]].iloc[0]
            fig.add_trace(go.Scatter(
                x=[be["Year"]],
                y=[be["EV Cum PV"]],
                mode="markers",
                marker=dict(size=14),
                name="Break-even",
            ))
        fig.update_layout(height=460, xaxis_title="Year", yaxis_title="Cumulative present value (USD)")
        st.plotly_chart(fig, use_container_width=True)

    with right:
        comp = tco_df[["EV Energy", "EV Maintenance", "EV Insurance", "EV Registration", "EV Replacement", "EV Financing"]].sum()
        comp2 = tco_df[["ICE Fuel", "ICE Maintenance", "ICE Insurance", "ICE Registration", "ICE Replacement", "ICE Financing"]].sum()
        comp_df = pd.DataFrame({
            "Category": ["Energy/Fuel", "Maintenance", "Insurance", "Registration", "Replacement", "Financing"],
            "EV": [comp["EV Energy"], comp["EV Maintenance"], comp["EV Insurance"], comp["EV Registration"], comp["EV Replacement"], comp["EV Financing"]],
            "ICE": [comp2["ICE Fuel"], comp2["ICE Maintenance"], comp2["ICE Insurance"], comp2["ICE Registration"], comp2["ICE Replacement"], comp2["ICE Financing"]],
        })
        fig2 = px.bar(comp_df, x="Category", y=["EV", "ICE"], barmode="group", height=460, title="20-year cost component totals")
        st.plotly_chart(fig2, use_container_width=True)

    st.markdown("### Sensitivity")
    s1, s2, s3, s4 = st.columns(4)
    sens_fuel = run_sensitivity(params, "fuel_price", "break_even_year")
    sens_elec = run_sensitivity(params, "electricity_price", "break_even_year")
    sens_batt = run_sensitivity(params, "battery_cost", "break_even_year")
    sens_mile = run_sensitivity(params, "annual_mileage", "break_even_year")

    s1.metric("Fuel sensitivity", classify_break_even(summary["break_even_year"]))
    s2.metric("Electricity sensitivity", classify_break_even(summary["break_even_year"]))
    s3.metric("Battery sensitivity", classify_break_even(summary["break_even_year"]))
    s4.metric("Mileage sensitivity", classify_break_even(summary["break_even_year"]))

    sens_plot = pd.DataFrame({
        "Scenario": sens_fuel["Scenario"],
        "Fuel price break-even year": sens_fuel["Value"],
        "Electricity price break-even year": sens_elec["Value"],
        "Battery cost break-even year": sens_batt["Value"],
        "Mileage break-even year": sens_mile["Value"],
    })
    fig3 = go.Figure()
    for col in sens_plot.columns[1:]:
        fig3.add_trace(go.Scatter(x=sens_plot["Scenario"], y=sens_plot[col], mode="lines+markers", name=col))
    fig3.update_layout(height=430, xaxis_title="Scenario", yaxis_title="Break-even year")
    st.plotly_chart(fig3, use_container_width=True)

    st.markdown("### Export")
    st.dataframe(tco_df, use_container_width=True, height=320)
    st.download_button(
        "Download EV/ICE TCO results as CSV",
        data=tco_df.to_csv(index=False).encode("utf-8"),
        file_name=f"{country.replace(' ', '_').lower()}_ev_ice_tco_results.csv",
        mime="text/csv",
    )
    st.caption("The logic above follows the guide’s 20-year comparison, input structure, and break-even analysis approach.")

# -----------------------------
# Hydrogen
# -----------------------------
with tabs[1]:
    st.subheader("Hydrogen Feasibility Index (HFI)")
    st.write("Use this as a policy screening tool before committing to full feasibility studies.")

    h1, h2 = st.columns([1, 1])
    with h1:
        ghi = st.slider("Solar GHI (kWh/m²/day)", 0.0, 8.0, 5.5, 0.1)
        solar_cf = st.slider("Solar capacity factor (%)", 0.0, 40.0, 22.0, 0.5)
        solar_land_score = st.slider("Solar land availability score (0-5)", 0.0, 5.0, float(profile["h2"]["solar"]), 0.1)
        wind_speed = st.slider("Wind speed at 100m (m/s)", 0.0, 15.0, 7.0, 0.1)
        wind_cf = st.slider("Wind capacity factor (%)", 0.0, 60.0, 35.0, 0.5)
        wind_land_score = st.slider("Wind land availability score (0-5)", 0.0, 5.0, float(profile["h2"]["wind"]), 0.1)
        rainfall = st.slider("Annual rainfall (mm)", 0.0, 2500.0, 800.0, 10.0)
        groundwater = st.slider("Groundwater recharge (mm/year)", 0.0, 500.0, 180.0, 5.0)
        water_conflict_score = st.slider("Water conflict / stress score (0-5)", 0.0, 5.0, 3.0, 0.1)

    with h2:
        electrolyzer_capex = st.slider("Electrolyzer CAPEX ($/kW)", 200.0, 1500.0, 800.0, 10.0)
        project_mw = st.slider("Project capacity (MW)", 1.0, 200.0, 50.0, 1.0)
        grid_electricity = st.slider("Grid electricity ($/kWh)", 0.03, 0.30, float(profile["electricity_price"]), 0.005)
        industrial_demand_score = st.slider("Domestic industrial demand score (0-5)", 0.0, 5.0, float(profile["h2"]["demand"]), 0.1)
        export_market_score = st.slider("Export market score (0-5)", 0.0, 5.0, 3.0, 0.1)
        logistics_viability = st.slider("Logistics viability (0-5)", 0.0, 5.0, float(profile["h2"]["infra"]), 0.1)
        policy_market_support = st.slider("Policy market support (0-5)", 0.0, 5.0, float(profile["h2"]["policy"]), 0.1)
        grid_capacity_mw = st.slider("Grid capacity available (MW)", 0.0, 1000.0, 200.0, 5.0)
        grid_stability = st.slider("Grid stability (0-5)", 0.0, 5.0, float(profile["h2"]["infra"]), 0.1)
        connection_cost_score = st.slider("Grid connection cost feasibility score (0-5)", 0.0, 5.0, 2.8, 0.1)
        port_score = st.slider("Port score (0-5)", 0.0, 5.0, 3.0, 0.1)
        road_score = st.slider("Road score (0-5)", 0.0, 5.0, 3.0, 0.1)
        rail_score = st.slider("Rail score (0-5)", 0.0, 5.0, 2.5, 0.1)
        pipeline_score = st.slider("Pipeline score (0-5)", 0.0, 5.0, 1.5, 0.1)
        supply_chain_score = st.slider("Supply chain score (0-5)", 0.0, 5.0, 3.0, 0.1)
        strategy_score = st.slider("National hydrogen strategy score (0-5)", 0.0, 5.0, 3.0, 0.1)
        gov_support_score = st.slider("Government support score (0-5)", 0.0, 5.0, 3.0, 0.1)
        carbon_price_score = st.slider("Carbon price score (0-5)", 0.0, 5.0, 1.5, 0.1)
        concessional_score = st.slider("Concessional finance score (0-5)", 0.0, 5.0, 2.5, 0.1)
        dfi_score = st.slider("DFI support score (0-5)", 0.0, 5.0, 3.0, 0.1)
        green_bond_score = st.slider("Green bond availability score (0-5)", 0.0, 5.0, 2.0, 0.1)
        risk_score = st.slider("Risk penalty score (0-5)", 0.0, 5.0, float(profile["h2"]["risk"]), 0.1)

    hfi_inputs = {
        "ghi": ghi, "solar_cf": solar_cf, "solar_land_score": solar_land_score,
        "wind_speed": wind_speed, "wind_cf": wind_cf, "wind_land_score": wind_land_score,
        "rainfall": rainfall, "groundwater": groundwater, "water_conflict_score": water_conflict_score,
        "electrolyzer_capex": electrolyzer_capex, "project_mw": project_mw, "grid_electricity": grid_electricity,
        "industrial_demand_score": industrial_demand_score, "export_market_score": export_market_score,
        "logistics_viability": logistics_viability, "policy_market_support": policy_market_support,
        "grid_capacity_mw": grid_capacity_mw, "grid_stability": grid_stability, "connection_cost_score": connection_cost_score,
        "port_score": port_score, "road_score": road_score, "rail_score": rail_score, "pipeline_score": pipeline_score,
        "supply_chain_score": supply_chain_score, "strategy_score": strategy_score, "gov_support_score": gov_support_score,
        "carbon_price_score": carbon_price_score, "concessional_score": concessional_score, "dfi_score": dfi_score,
        "green_bond_score": green_bond_score, "risk_score": risk_score,
    }

    hfi = compute_hfi(profile, hfi_inputs)
    a, b, c, d = st.columns(4)
    a.metric("HFI score", f'{hfi["hfi"]:.2f} / 5.0')
    b.metric("Rating", f'{hfi_color(hfi["hfi"])} {recommendation_from_hfi(hfi["hfi"]).split(" — ")[0]}')
    c.metric("Resource score", f'{hfi["resource"]:.2f}')
    d.metric("Policy-financing score", f'{hfi["policy_finance"]:.2f}')

    g1, g2 = st.columns(2)
    with g1:
        radar_labels = ["Resource", "Economics", "Demand", "Infrastructure", "Policy & finance"]
        radar_values = [hfi["resource"], hfi["economics"], hfi["demand"], hfi["infra"], hfi["policy_finance"]]
        fig = go.Figure()
        fig.add_trace(go.Scatterpolar(r=radar_values + [radar_values[0]], theta=radar_labels + [radar_labels[0]], fill='toself', name='HFI components'))
        fig.update_layout(height=500, polar=dict(radialaxis=dict(visible=True, range=[0,5])), showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

    with g2:
        comp_df = pd.DataFrame({
            "Category": ["Solar", "Wind", "Water", "Economics", "Demand", "Infrastructure", "Policy"],
            "Score": [hfi["solar"], hfi["wind"], hfi["water"], hfi["economics"], hfi["demand"], hfi["infra"], hfi["policy_finance"]],
        })
        fig2 = px.bar(comp_df, x="Category", y="Score", range_y=[0, 5], height=500, title="Component scores")
        st.plotly_chart(fig2, use_container_width=True)

    st.info(recommendation_from_hfi(hfi["hfi"]))
    st.markdown("### Interpretation")
    if hfi["hfi"] >= 4.5:
        st.success("Highly feasible: begin with detailed site screening, bankability checks, and pre-FEED.")
    elif hfi["hfi"] >= 4.0:
        st.success("Feasible: move to feasibility study with targeted risk management.")
    elif hfi["hfi"] >= 3.0:
        st.warning("Moderately feasible: best suited for pilots, demonstration projects, or enabling-policy work.")
    elif hfi["hfi"] >= 2.0:
        st.warning("Challenging: the country likely needs policy, finance, or infrastructure de-risking.")
    else:
        st.error("Not recommended right now: the model suggests structural barriers dominate.")

    st.download_button(
        "Download HFI results as CSV",
        data=pd.DataFrame([{"Country": country, "HFI": hfi["hfi"], **{k: v for k, v in hfi.items() if isinstance(v, (int, float, np.floating))}}]).to_csv(index=False).encode("utf-8"),
        file_name=f"{country.replace(' ', '_').lower()}_hfi_results.csv",
        mime="text/csv",
    )

# -----------------------------
# Country Comparison
# -----------------------------
with tabs[2]:
    st.subheader("Country Comparison")
    st.write("Use this to compare default country profiles and create a policy short-list.")

    country_df = to_country_df()

    compare_selected = st.multiselect("Select countries to compare", country_df["Country"].tolist(), default=["Kenya", "South Africa", "Ghana", "Nigeria", "Namibia"])
    compare_df = country_df[country_df["Country"].isin(compare_selected)].copy()

    left, right = st.columns([1.0, 1.2])
    with left:
        st.dataframe(compare_df, use_container_width=True, height=340)
        st.download_button(
            "Download country defaults as CSV",
            data=country_df.to_csv(index=False).encode("utf-8"),
            file_name="ssa_country_defaults.csv",
            mime="text/csv",
        )

    with right:
        if not compare_df.empty:
            fig = px.bar(compare_df, x="Country", y="Electricity Price (USD/kWh)", title="Electricity price comparison", height=340)
            st.plotly_chart(fig, use_container_width=True)
            fig2 = px.bar(compare_df, x="Country", y="Fuel Price (USD/liter)", title="Fuel price comparison", height=340)
            st.plotly_chart(fig2, use_container_width=True)

    st.markdown("### Editable workflow")
    st.write(
        "For a true SSA-wide deployment, replace the starter defaults with official country datasets from regulators, utilities, customs authorities, and hydrogen/EV policy documents."
    )

# -----------------------------
# Deployment guide
# -----------------------------
with tabs[3]:
    st.subheader("How to deploy this freely on the web")
    st.markdown(
        """
        1. **Create a GitHub repository** and upload `app.py` plus `requirements.txt`.
        2. **Deploy on Streamlit Community Cloud** for a free public webpage.
        3. **Alternative**: deploy on **Hugging Face Spaces** using Streamlit.
        4. Keep all country data in CSV/JSON files so policy analysts can update values without changing code.
        5. Add scheduled data refresh later if you connect APIs for electricity prices, fuel prices, or resource maps.
        """
    )

    st.markdown("### What to include in the repository")
    st.code(
        "ssa_policy_tools/\n"
        "├── app.py\n"
        "├── requirements.txt\n"
        "├── README.md\n"
        "└── data/\n"
        "    └── country_defaults.csv",
        language="text",
    )

    st.markdown("### Suggested next upgrades")
    st.markdown(
        """
        - Add a login page for analyst-only edits.
        - Store country profiles in a Google Sheet or Airtable.
        - Connect live datasets from regulators and public APIs.
        - Add PDF export for policy memos and briefing notes.
        - Add a map view for regional comparison.
        """
    )

st.markdown("---")
st.caption("Built as a policy-screening platform inspired by the EV TCO and hydrogen feasibility structures in your implementation guide.")
