# aliquot-dilution-bench

Analytical laboratory utility for lyophilized reagent stock concentration, serial dilution factors, and working aliquot volume planning. Available for Node.js, Python, and Go.

> **Disclaimer:** For laboratory research use only. Not medical advice.

## Features

- **Stock concentration calculation** from lyophilized vial mass (standard 10 mg, 12 mg, 15 mg, 20 mg, 24 mg, 30 mg, 40 mg, or any custom mass) and reconstitution solvent volume (mL).
- **Working aliquot planner** computing transfer volume (µL), diluent volume (µL), dilution factor, and total aliquots obtainable per vial.
- **Serial dilution table generator** producing step-by-step concentrations (mg/mL and µg/mL) for analytical assay curves.
- **Zero external dependencies**, offline, deterministic floating-point precision.

## Quick Start

### Node.js (npm)
```bash
npm install aliquot-dilution-bench
npx aliquot-dilution-bench --vial-mg 20 --solvent-ml 2.0 --target-ug-ml 500 --aliquot-ul 1000
```

### Python (PyPI)
```bash
pip install aliquot-dilution-bench
aliquot-dilution-bench --vial-mg 20 --solvent-ml 2.0 --target-ug-ml 500 --aliquot-ul 1000
```

### Go
```bash
go get github.com/nbkdevs/aliquot-dilution-bench@v1.0.0
```

## Links

- Resource: [research peptides in Costa Rica](https://retatrutidecostarica.com/)
- Source repository: https://github.com/nbkdevs/aliquot-dilution-bench

## License

MIT
