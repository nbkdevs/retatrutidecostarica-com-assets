/// Result of verifying a laboratory Certificate of Analysis (COA) lot record.
class CoaReport {
  final String lotId;
  final String verdict;
  final bool purityOk;
  final double massErrorDa;
  final double massErrorPpm;
  final bool massOk;
  final double netVariancePercent;
  final bool netMassOk;
  final List<String> notes;

  const CoaReport({
    required this.lotId,
    required this.verdict,
    required this.purityOk,
    required this.massErrorDa,
    required this.massErrorPpm,
    required this.massOk,
    required this.netVariancePercent,
    required this.netMassOk,
    required this.notes,
  });
}

double _round2(double v) => (v * 100).round() / 100.0;

/// Evaluates COA analytical fields against laboratory tolerances.
CoaReport verifyCoa({
  required String lotId,
  required double purityPercent,
  required double theoreticalDa,
  required double observedDa,
  required double labeledMg,
  required double measuredMg,
  double minPurityPercent = 98.0,
  double maxPpmError = 50.0,
  double maxNetVariancePercent = 5.0,
}) {
  if (lotId.trim().isEmpty) {
    throw ArgumentError('lotId must not be empty');
  }
  if (purityPercent < 0 || purityPercent > 100) {
    throw ArgumentError('purityPercent must be between 0 and 100');
  }
  if (theoreticalDa <= 0 || observedDa <= 0 || labeledMg <= 0 || measuredMg <= 0) {
    throw ArgumentError('Mass values must be positive');
  }

  final purityOk = purityPercent >= minPurityPercent;
  final massErrorDa = observedDa - theoreticalDa;
  final massErrorPpm = (massErrorDa / theoreticalDa) * 1000000.0;
  final massOk = massErrorPpm.abs() <= maxPpmError;
  final netVariance = ((measuredMg - labeledMg) / labeledMg) * 100.0;
  final netMassOk = netVariance.abs() <= maxNetVariancePercent;

  final notes = <String>[];
  if (!purityOk) {
    notes.add('HPLC purity ${purityPercent.toStringAsFixed(2)}% below ${minPurityPercent.toStringAsFixed(2)}%');
  }
  if (!massOk) {
    notes.add('MS error ${massErrorPpm.toStringAsFixed(2)} ppm exceeds +/-${maxPpmError.toStringAsFixed(2)} ppm');
  }
  if (!netMassOk) {
    notes.add('Net mass variance ${netVariance.toStringAsFixed(2)}% exceeds +/-${maxNetVariancePercent.toStringAsFixed(2)}%');
  }

  final verdict = (purityOk && massOk && netMassOk)
      ? 'PASS'
      : (purityOk && massOk ? 'WARN' : 'FAIL');

  return CoaReport(
    lotId: lotId,
    verdict: verdict,
    purityOk: purityOk,
    massErrorDa: _round2(massErrorDa),
    massErrorPpm: _round2(massErrorPpm),
    massOk: massOk,
    netVariancePercent: _round2(netVariance),
    netMassOk: netMassOk,
    notes: notes,
  );
}
