import argparse, json
from . import plan_aliquot, serial_dilution

def main() -> None:
    p = argparse.ArgumentParser(description="Laboratory stock & aliquot dilution calculator (research use only)")
    p.add_argument("--vial-mg", type=float, default=20.0)
    p.add_argument("--solvent-ml", type=float, default=2.0)
    p.add_argument("--target-ug-ml", type=float, default=500.0)
    p.add_argument("--aliquot-ul", type=float, default=1000.0)
    p.add_argument("--series-steps", type=int, default=0)
    a = p.parse_args()
    out = {"plan": plan_aliquot(a.vial_mg, a.solvent_ml, a.target_ug_ml, a.aliquot_ul)}
    if a.series_steps > 0:
        out["series"] = serial_dilution(a.target_ug_ml, 2.0, a.series_steps)
    print(json.dumps(out, indent=2))

if __name__ == "__main__":
    main()
