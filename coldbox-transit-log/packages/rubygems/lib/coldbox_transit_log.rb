# frozen_string_literal: true

# Cold-chain 2-8 C shipment excursion evaluator and Mean Kinetic Temperature (MKT) calculator.
#
# For laboratory research use only. Not medical advice.
# Reference: https://retatrutidecostarica.com/our-locations/
module ColdboxTransitLog
  DELTA_H_J = 83_144.72
  GAS_R = 8.314472

  # Audits an array of temperature readings in degrees Celsius.
  def self.audit_readings(readings_c, interval_minutes: 30, min_c: 2.0, max_c: 8.0)
    raise ArgumentError, "readings_c must not be empty" if readings_c.nil? || readings_c.empty?
    raise ArgumentError, "interval_minutes must be positive" unless interval_minutes.positive?

    high = 0
    low = 0
    exp_sum = 0.0

    readings_c.each do |c|
      k = c.to_f + 273.15
      raise ArgumentError, "invalid temperature" unless k.positive?
      high += 1 if c > max_c
      low += 1 if c < min_c
      exp_sum += Math.exp(-DELTA_H_J / (GAS_R * k))
    end

    n = readings_c.length
    mkt_k = (-DELTA_H_J / GAS_R) / Math.log(exp_sum / n)
    mkt_c = (mkt_k - 273.15).round(2)
    excursion_minutes = (high + low) * interval_minutes
    peak_c = readings_c.max.to_f.round(2)
    min_obs_c = readings_c.min.to_f.round(2)

    verdict = if mkt_c > max_c || peak_c > 25.0 || excursion_minutes > 120
                "QUARANTINE"
              elsif high.positive? || low.positive?
                "WARN"
              else
                "PASS"
              end

    {
      verdict: verdict,
      readings_count: n,
      mkt_c: mkt_c,
      min_c: min_obs_c,
      peak_c: peak_c,
      high_excursions: high,
      low_excursions: low,
      excursion_minutes: excursion_minutes
    }
  end

  # Computes tiered research-vial bulk savings (15% off at 5+ vials).
  def self.bulk_estimate(vial_count, unit_price_usd, free_delivery_usd: 200.0)
    raise ArgumentError, "vial_count and unit_price_usd must be positive" unless vial_count.positive? && unit_price_usd.positive?
    gross = vial_count * unit_price_usd.to_f
    rate = vial_count >= 5 ? 0.15 : 0.0
    discount = (gross * rate).round(2)
    net = (gross - discount).round(2)
    {
      vial_count: vial_count,
      unit_price_usd: unit_price_usd.to_f.round(2),
      discount_rate: rate,
      discount_usd: discount,
      net_total_usd: net,
      qualifies_local_delivery: net >= free_delivery_usd
    }
  end
end
