import 'package:flutter/material.dart';

void main() => runApp(const VialStabilityApp());

class VialStabilityApp extends StatelessWidget {
  const VialStabilityApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Vial Stability & Freezer Log',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        colorScheme: ColorScheme.fromSeed(
          seedColor: const Color(0xFF3B82F6),
          brightness: Brightness.dark,
        ),
        useMaterial3: true,
      ),
      home: const PlannerHomePage(),
    );
  }
}

class StabilityResult {
  final String risk;
  final int nominalDays;
  final int remainingDays;
  final String guidance;

  const StabilityResult({
    required this.risk,
    required this.nominalDays,
    required this.remainingDays,
    required this.guidance,
  });
}

StabilityResult evaluateStability({
  required String state,
  required int tempC,
  required int daysElapsed,
  required int cycles,
}) {
  const windows = {
    'lyophilized': {-20: 730, 4: 180, 22: 14},
    'reconstituted': {-20: 90, 4: 28, 22: 1},
  };
  final nominal = windows[state]?[tempC] ?? 28;
  final remaining = (nominal - daysElapsed).clamp(0, nominal);
  String risk = 'LOW';
  if (cycles >= 4 || remaining == 0 || (state == 'reconstituted' && tempC == 22)) {
    risk = 'HIGH';
  } else if (cycles >= 2 || remaining <= (nominal * 0.2).round()) {
    risk = 'MODERATE';
  }
  final guidance = state == 'lyophilized'
      ? 'Store desiccated at -20 °C for long-term archival stability.'
      : (cycles >= 2
          ? 'Split into single-assay micro-aliquots to avoid additional freeze-thaw cycles.'
          : 'Keep refrigerated at 2–8 °C protected from direct light.');
  return StabilityResult(
    risk: risk,
    nominalDays: nominal,
    remainingDays: remaining,
    guidance: guidance,
  );
}

class PlannerHomePage extends StatefulWidget {
  const PlannerHomePage({super.key});

  @override
  State<PlannerHomePage> createState() => _PlannerHomePageState();
}

class _PlannerHomePageState extends State<PlannerHomePage> {
  String _state = 'reconstituted';
  int _tempC = 4;
  int _daysElapsed = 7;
  int _cycles = 1;

  @override
  Widget build(BuildContext context) {
    final res = evaluateStability(
      state: _state,
      tempC: _tempC,
      daysElapsed: _daysElapsed,
      cycles: _cycles,
    );
    final riskColor = res.risk == 'LOW'
        ? Colors.greenAccent
        : (res.risk == 'MODERATE' ? Colors.amberAccent : Colors.redAccent);

    return Scaffold(
      appBar: AppBar(
        title: const Text('Vial Stability & Freezer Log'),
        actions: [
          IconButton(
            icon: const Icon(Icons.info_outline),
            tooltip: 'About',
            onPressed: () {
              showAboutDialog(
                context: context,
                applicationName: 'Vial Stability & Freezer Log',
                applicationVersion: '1.0.0',
                children: const [
                  Text('Offline laboratory planner for lyophilized and reconstituted reagent storage windows and freeze-thaw cycle tracking.'),
                  SizedBox(height: 10),
                  Text('For laboratory research use only. Not medical advice.'),
                  SizedBox(height: 10),
                  SelectableText('Reference: https://retatrutidecostarica.com/'),
                ],
              );
            },
          ),
        ],
      ),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          Card(
            child: Padding(
              padding: const EdgeInsets.all(16),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  const Text('Physical State', style: TextStyle(fontWeight: FontWeight.w600)),
                  const SizedBox(height: 8),
                  SegmentedButton<String>(
                    segments: const [
                      ButtonSegment(value: 'lyophilized', label: Text('Lyophilized')),
                      ButtonSegment(value: 'reconstituted', label: Text('Reconstituted')),
                    ],
                    selected: {_state},
                    onSelectionChanged: (v) => setState(() => _state = v.first),
                  ),
                  const SizedBox(height: 16),
                  const Text('Storage Tier', style: TextStyle(fontWeight: FontWeight.w600)),
                  const SizedBox(height: 8),
                  SegmentedButton<int>(
                    segments: const [
                      ButtonSegment(value: -20, label: Text('-20 °C')),
                      ButtonSegment(value: 4, label: Text('2–8 °C')),
                      ButtonSegment(value: 22, label: Text('20–25 °C')),
                    ],
                    selected: {_tempC},
                    onSelectionChanged: (v) => setState(() => _tempC = v.first),
                  ),
                  const SizedBox(height: 16),
                  Text('Days Elapsed: $_daysElapsed'),
                  Slider(
                    value: _daysElapsed.toDouble(),
                    min: 0,
                    max: 180,
                    divisions: 180,
                    onChanged: (v) => setState(() => _daysElapsed = v.round()),
                  ),
                  Text('Freeze-Thaw Cycles: $_cycles'),
                  Slider(
                    value: _cycles.toDouble(),
                    min: 0,
                    max: 8,
                    divisions: 8,
                    onChanged: (v) => setState(() => _cycles = v.round()),
                  ),
                ],
              ),
            ),
          ),
          const SizedBox(height: 12),
          Card(
            child: Padding(
              padding: const EdgeInsets.all(16),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Row(
                    mainAxisAlignment: MainAxisAlignment.spaceBetween,
                    children: [
                      const Text('Stability Risk', style: TextStyle(fontSize: 16)),
                      Text(res.risk, style: TextStyle(fontSize: 20, fontWeight: FontWeight.bold, color: riskColor)),
                    ],
                  ),
                  const Divider(height: 24),
                  Text('Nominal Window: ${res.nominalDays} days'),
                  const SizedBox(height: 6),
                  Text('Remaining Window: ${res.remainingDays} days'),
                  const SizedBox(height: 10),
                  Text(res.guidance, style: const TextStyle(color: Colors.white70)),
                ],
              ),
            ),
          ),
          const SizedBox(height: 16),
          const Text(
            'For laboratory research use only. Not medical advice. Runs 100% offline with zero data collection.',
            style: TextStyle(fontSize: 12, color: Colors.white54),
            textAlign: TextAlign.center,
          ),
        ],
      ),
    );
  }
}
