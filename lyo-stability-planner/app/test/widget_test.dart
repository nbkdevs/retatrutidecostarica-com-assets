import 'package:flutter_test/flutter_test.dart';
import 'package:lyo_stability_planner/main.dart';

void main() {
  test('evaluateStability returns LOW for fresh refrigerated stock', () {
    final res = evaluateStability(state: 'reconstituted', tempC: 4, daysElapsed: 7, cycles: 1);
    expect(res.risk, equals('LOW'));
    expect(res.nominalDays, equals(28));
    expect(res.remainingDays, equals(21));
  });

  test('evaluateStability flags HIGH at 4+ freeze-thaw cycles', () {
    final res = evaluateStability(state: 'reconstituted', tempC: 4, daysElapsed: 5, cycles: 4);
    expect(res.risk, equals('HIGH'));
  });
}
