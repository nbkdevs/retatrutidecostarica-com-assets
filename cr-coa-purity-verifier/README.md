# cr-coa-purity-verifier

Analytical Certificate of Analysis (COA) lot-record verifier for HPLC purity %, mass-spectrometry ppm error, and net vial mass variance. Available for Rust, Dart, and Visual Studio Code.

> **Disclaimer:** For laboratory research use only. Not medical advice.

## Features

- **HPLC Purity Check:** Validates reported purity (%) against standard (98.0%) or reference-grade (99.0%) analytical thresholds.
- **MS Mass Accuracy:** Calculates mass error in Daltons and parts per million (ppm) between theoretical and observed monoisotopic mass.
- **Net Mass Variance:** Evaluates labeled vs measured lyophilized net content (mg) with configurable ±5% tolerance.
- **Structured Audit Output:** Produces `PASS`, `WARN`, or `FAIL` verdicts with per-criterion diagnostics.

## Usage

### Rust (`crates.io`)
```rust
use cr_coa_purity_verifier::{CoaRecord, verify_coa};

let rec = CoaRecord::new("LOT-2026-041", 99.2, 4731.33, 4731.40, 20.0, 20.3);
let report = verify_coa(&rec, 98.0, 50.0, 5.0).unwrap();
assert_eq!(report.verdict, "PASS");
```

### Dart (`pub.dev`)
```dart
import 'package:cr_coa_purity_verifier/cr_coa_purity_verifier.dart';

final report = verifyCoa(
  lotId: 'LOT-2026-041',
  purityPercent: 99.2,
  theoreticalDa: 4731.33,
  observedDa: 4731.40,
  labeledMg: 20.0,
  measuredMg: 20.3,
);
```

### VS Code Extension
Run **COA Purity Verifier: Verify Lot Record** from the Command Palette to inspect a JSON COA record or enter values interactively.

## Links

- Resource: [lab-tested peptides Costa Rica](https://retatrutidecostarica.com/about-us/)
- Source repository: https://github.com/nbkdevs/cr-coa-purity-verifier

## License

MIT
