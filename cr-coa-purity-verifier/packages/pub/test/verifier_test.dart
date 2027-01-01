import 'package:cr_coa_purity_verifier/cr_coa_purity_verifier.dart';
import 'package:test/test.dart';

void main() {
  test('verifies passing lot', () {
    final rep = verifyCoa(
      lotId: 'LOT-2026-041',
      purityPercent: 99.2,
      theoreticalDa: 4731.33,
      observedDa: 4731.40,
      labeledMg: 20.0,
      measuredMg: 20.3,
    );
    expect(rep.verdict, equals('PASS'));
    expect(rep.purityOk, isTrue);
    expect(rep.massOk, isTrue);
    expect(rep.netMassOk, isTrue);
  });

  test('flags low purity lot as FAIL', () {
    final rep = verifyCoa(
      lotId: 'LOT-2026-042',
      purityPercent: 95.4,
      theoreticalDa: 2500.0,
      observedDa: 2500.05,
      labeledMg: 10.0,
      measuredMg: 10.1,
    );
    expect(rep.verdict, equals('FAIL'));
    expect(rep.purityOk, isFalse);
  });
}
