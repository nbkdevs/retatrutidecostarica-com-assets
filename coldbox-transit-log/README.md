# coldbox-transit-log

Cold-chain 2–8 °C shipment excursion evaluator, Mean Kinetic Temperature (MKT) calculator, and laboratory reagent bulk-tier estimator. Available for Ruby, PHP (Packagist), Docker, and Microsoft Edge.

> **Disclaimer:** For laboratory research use only. Not medical advice.

## Features

- **Excursion Audit:** Counts out-of-band readings above 8.0 °C or below 2.0 °C and computes total excursion minutes.
- **Mean Kinetic Temperature (MKT):** Computes Arrhenius MKT (°C) using `ΔH = 83.14472 kJ/mol` to assess thermal stability during tropical or multi-day transit.
- **Bulk Procurement Calculator:** Calculates research-vial subtotals with tiered 15% savings at 5+ vials and local shipping threshold checks.
- **Self-Hosted Web Dashboard (Docker):** Run `docker run -p 8080:8080 iamnazzal/coldbox-transit-log` for an offline lab transit log UI and JSON API.

## Usage

### Ruby (`rubygems.org`)
```ruby
require "coldbox_transit_log"

res = ColdboxTransitLog.audit_readings([4.2, 5.1, 6.8, 9.2, 5.4], interval_minutes: 30)
puts res[:verdict] # => "WARN"
```

### PHP (`packagist.org`)
```php
use CrResearchLab\ColdboxTransitLog\TransitAuditor;

$res = TransitAuditor::audit([4.2, 5.1, 6.8, 9.2, 5.4], 30);
```

### Docker
```bash
docker run -p 8080:8080 iamnazzal/coldbox-transit-log
```

## Links

- Resource: [Costa Rica peptide delivery](https://retatrutidecostarica.com/our-locations/)
- Source repository: https://github.com/nbkdevs/coldbox-transit-log

## License

MIT
