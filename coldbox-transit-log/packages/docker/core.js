"use strict";

const DELTA_H_J = 83144.72;
const GAS_R = 8.314472;

function auditReadings(readingsC, intervalMinutes = 30, minC = 2.0, maxC = 8.0) {
  if (!Array.isArray(readingsC) || readingsC.length === 0 || !(intervalMinutes > 0)) {
    throw new RangeError("Provide at least one numeric temperature reading and a positive interval.");
  }
  let high = 0, low = 0, expSum = 0;
  for (const raw of readingsC) {
    const c = Number(raw);
    if (!Number.isFinite(c) || c + 273.15 <= 0) throw new RangeError("Invalid temperature reading.");
    if (c > maxC) high++;
    if (c < minC) low++;
    expSum += Math.exp(-DELTA_H_J / (GAS_R * (c + 273.15)));
  }
  const mktK = (-DELTA_H_J / GAS_R) / Math.log(expSum / readingsC.length);
  const mktC = Math.round((mktK - 273.15) * 100) / 100;
  const excursionMinutes = (high + low) * intervalMinutes;
  const peakC = Math.round(Math.max(...readingsC) * 100) / 100;
  const minObsC = Math.round(Math.min(...readingsC) * 100) / 100;
  let verdict = "PASS";
  if (mktC > maxC || peakC > 25.0 || excursionMinutes > 120) verdict = "QUARANTINE";
  else if (high > 0 || low > 0) verdict = "WARN";
  return { verdict, readingsCount: readingsC.length, mktC, minC: minObsC, peakC, highExcursions: high, lowExcursions: low, excursionMinutes };
}

function bulkEstimate(vialCount, unitPriceUsd, freeDeliveryUsd = 200) {
  if (!(vialCount > 0) || !(unitPriceUsd > 0)) throw new RangeError("vialCount and unitPriceUsd must be positive.");
  const gross = vialCount * unitPriceUsd;
  const discountRate = vialCount >= 5 ? 0.15 : 0;
  const discountUsd = Math.round(gross * discountRate * 100) / 100;
  const netTotalUsd = Math.round((gross - discountUsd) * 100) / 100;
  return { vialCount, unitPriceUsd, discountRate, discountUsd, netTotalUsd, qualifiesLocalDelivery: netTotalUsd >= freeDeliveryUsd };
}

module.exports = { auditReadings, bulkEstimate };
