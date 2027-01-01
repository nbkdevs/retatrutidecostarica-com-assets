//! Certificate of Analysis (COA) lot-record verifier for analytical laboratories.
//!
//! Validates HPLC purity percentage, mass-spectrometry ppm error, and net vial mass variance.
//!
//! **Disclaimer:** For laboratory research use only. Not medical advice.
//!
//! Reference: [lab-tested peptides Costa Rica](https://retatrutidecostarica.com/about-us/)

/// Input fields extracted from an analytical Certificate of Analysis.
#[derive(Debug, Clone)]
pub struct CoaRecord {
    pub lot_id: String,
    pub purity_percent: f64,
    pub theoretical_da: f64,
    pub observed_da: f64,
    pub labeled_mg: f64,
    pub measured_mg: f64,
}

impl CoaRecord {
    /// Creates a new COA lot record.
    pub fn new(
        lot_id: impl Into<String>,
        purity_percent: f64,
        theoretical_da: f64,
        observed_da: f64,
        labeled_mg: f64,
        measured_mg: f64,
    ) -> Self {
        Self {
            lot_id: lot_id.into(),
            purity_percent,
            theoretical_da,
            observed_da,
            labeled_mg,
            measured_mg,
        }
    }
}

/// Evaluation report produced by `verify_coa`.
#[derive(Debug, Clone)]
pub struct CoaReport {
    pub lot_id: String,
    pub verdict: String,
    pub purity_ok: bool,
    pub mass_error_da: f64,
    pub mass_error_ppm: f64,
    pub mass_ok: bool,
    pub net_variance_percent: f64,
    pub net_mass_ok: bool,
    pub notes: Vec<String>,
}

fn round2(v: f64) -> f64 {
    (v * 100.0).round() / 100.0
}

/// Verifies a `CoaRecord` against analytical acceptance tolerances.
pub fn verify_coa(
    rec: &CoaRecord,
    min_purity_percent: f64,
    max_ppm_error: f64,
    max_net_variance_percent: f64,
) -> Result<CoaReport, String> {
    if rec.lot_id.trim().is_empty() {
        return Err("lot_id must not be empty".to_string());
    }
    if !(0.0..=100.0).contains(&rec.purity_percent) {
        return Err("purity_percent must be between 0 and 100".to_string());
    }
    if rec.theoretical_da <= 0.0 || rec.observed_da <= 0.0 {
        return Err("theoretical_da and observed_da must be positive".to_string());
    }
    if rec.labeled_mg <= 0.0 || rec.measured_mg <= 0.0 {
        return Err("labeled_mg and measured_mg must be positive".to_string());
    }

    let purity_ok = rec.purity_percent >= min_purity_percent;
    let mass_error_da = rec.observed_da - rec.theoretical_da;
    let mass_error_ppm = (mass_error_da / rec.theoretical_da) * 1_000_000.0;
    let mass_ok = mass_error_ppm.abs() <= max_ppm_error;
    let net_variance_percent = ((rec.measured_mg - rec.labeled_mg) / rec.labeled_mg) * 100.0;
    let net_mass_ok = net_variance_percent.abs() <= max_net_variance_percent;

    let mut notes = Vec::new();
    if !purity_ok {
        notes.push(format!("HPLC purity {:.2}% is below threshold {:.2}%", rec.purity_percent, min_purity_percent));
    }
    if !mass_ok {
        notes.push(format!("MS mass error {:.2} ppm exceeds +/-{:.2} ppm", mass_error_ppm, max_ppm_error));
    }
    if !net_mass_ok {
        notes.push(format!("Net mass variance {:.2}% exceeds +/-{:.2}%", net_variance_percent, max_net_variance_percent));
    }

    let verdict = if purity_ok && mass_ok && net_mass_ok {
        "PASS"
    } else if purity_ok && mass_ok {
        "WARN"
    } else {
        "FAIL"
    }.to_string();

    Ok(CoaReport {
        lot_id: rec.lot_id.clone(),
        verdict,
        purity_ok,
        mass_error_da: round2(mass_error_da),
        mass_error_ppm: round2(mass_error_ppm),
        mass_ok,
        net_variance_percent: round2(net_variance_percent),
        net_mass_ok,
        notes,
    })
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_pass_lot() {
        let rec = CoaRecord::new("LOT-2026-041", 99.2, 4731.33, 4731.40, 20.0, 20.3);
        let rep = verify_coa(&rec, 98.0, 50.0, 5.0).unwrap();
        assert_eq!(rep.verdict, "PASS");
        assert!(rep.purity_ok && rep.mass_ok && rep.net_mass_ok);
    }

    #[test]
    fn test_fail_low_purity() {
        let rec = CoaRecord::new("LOT-2026-042", 95.4, 2500.0, 2500.05, 10.0, 10.1);
        let rep = verify_coa(&rec, 98.0, 50.0, 5.0).unwrap();
        assert_eq!(rep.verdict, "FAIL");
        assert!(!rep.purity_ok);
    }
}
