"""Analytical laboratory stock concentration and aliquot dilution planner.
For laboratory research use only. Not medical advice.
"""
from __future__ import annotations
import math
from typing import Any

STANDARD_VIAL_MG = (10, 12, 15, 20, 24, 30, 40)


def calculate_stock(vial_mg: float, solvent_ml: float) -> dict[str, float]:
    if vial_mg <= 0 or solvent_ml <= 0:
        raise ValueError("vial_mg and solvent_ml must be positive")
    stock_mg_per_ml = vial_mg / solvent_ml
    return {
        "vial_mg": round(vial_mg, 4),
        "solvent_ml": round(solvent_ml, 4),
        "stock_mg_per_ml": round(stock_mg_per_ml, 4),
        "stock_ug_per_ml": round(stock_mg_per_ml * 1000.0, 2),
        "stock_ug_per_ul": round(stock_mg_per_ml, 4),
    }


def plan_aliquot(
    vial_mg: float,
    solvent_ml: float,
    target_ug_per_ml: float,
    aliquot_volume_ul: float = 1000.0,
) -> dict[str, Any]:
    stock = calculate_stock(vial_mg, solvent_ml)
    if target_ug_per_ml <= 0 or aliquot_volume_ul <= 0:
        raise ValueError("target_ug_per_ml and aliquot_volume_ul must be positive")
    if target_ug_per_ml > stock["stock_ug_per_ml"]:
        raise ValueError("target_ug_per_ml cannot exceed stock concentration")
    dilution_factor = stock["stock_ug_per_ml"] / target_ug_per_ml
    stock_transfer_ul = aliquot_volume_ul / dilution_factor
    diluent_ul = aliquot_volume_ul - stock_transfer_ul
    max_aliquots = math.floor((solvent_ml * 1000.0) / stock_transfer_ul)
    return {
        **stock,
        "target_ug_per_ml": round(target_ug_per_ml, 2),
        "aliquot_volume_ul": round(aliquot_volume_ul, 2),
        "dilution_factor": round(dilution_factor, 4),
        "stock_transfer_ul": round(stock_transfer_ul, 2),
        "diluent_ul": round(diluent_ul, 2),
        "max_aliquots": max_aliquots,
    }


def serial_dilution(
    start_ug_per_ml: float,
    factor: float = 2.0,
    steps: int = 6,
    volume_ul: float = 500.0,
) -> list[dict[str, Any]]:
    if start_ug_per_ml <= 0 or factor <= 1 or steps < 1 or volume_ul <= 0:
        raise ValueError("Invalid serial dilution parameters")
    transfer_ul = volume_ul / factor
    diluent_ul = volume_ul - transfer_ul
    rows = []
    for i in range(steps):
        conc = start_ug_per_ml / (factor ** i)
        rows.append({
            "step": i + 1,
            "dilution_label": "1:1 (stock)" if i == 0 else f"1:{round(factor ** i, 2)}",
            "conc_ug_per_ml": round(conc, 4),
            "conc_mg_per_ml": round(conc / 1000.0, 6),
            "transfer_ul": 0.0 if i == 0 else round(transfer_ul, 2),
            "diluent_ul": 0.0 if i == 0 else round(diluent_ul, 2),
        })
    return rows
