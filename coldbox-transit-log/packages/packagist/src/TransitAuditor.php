<?php
declare(strict_types=1);

namespace CrResearchLab\ColdboxTransitLog;

/**
 * Cold-chain 2-8 C transit excursion and Mean Kinetic Temperature (MKT) auditor.
 * For laboratory research use only. Not medical advice.
 */
final class TransitAuditor
{
    private const DELTA_H_J = 83144.72;
    private const GAS_R = 8.314472;

    /**
     * @param float[] $readingsC
     * @return array<string, mixed>
     */
    public static function audit(
        array $readingsC,
        int $intervalMinutes = 30,
        float $minC = 2.0,
        float $maxC = 8.0
    ): array {
        if (count($readingsC) === 0 || $intervalMinutes <= 0) {
            throw new \InvalidArgumentException("readingsC must be non-empty and intervalMinutes positive");
        }
        $highCount = 0;
        $lowCount = 0;
        $expSum = 0.0;
        foreach ($readingsC as $c) {
            $k = $c + 273.15;
            if ($k <= 0) {
                throw new \InvalidArgumentException("Invalid temperature reading");
            }
            if ($c > $maxC) $highCount++;
            if ($c < $minC) $lowCount++;
            $expSum += exp(-self::DELTA_H_J / (self::GAS_R * $k));
        }
        $n = count($readingsC);
        $mktK = (-self::DELTA_H_J / self::GAS_R) / log($expSum / $n);
        $mktC = round($mktK - 273.15, 2);
        $excursionMinutes = ($highCount + $lowCount) * $intervalMinutes;
        $peakC = round(max($readingsC), 2);
        $minObsC = round(min($readingsC), 2);

        $verdict = "PASS";
        if ($mktC > $maxC || $peakC > 25.0 || $excursionMinutes > 120) {
            $verdict = "QUARANTINE";
        } elseif ($highCount > 0 || $lowCount > 0) {
            $verdict = "WARN";
        }

        return [
            "verdict" => $verdict,
            "readings_count" => $n,
            "mkt_c" => $mktC,
            "min_c" => $minObsC,
            "peak_c" => $peakC,
            "high_excursions" => $highCount,
            "low_excursions" => $lowCount,
            "excursion_minutes" => $excursionMinutes,
        ];
    }

    /**
     * Tiered laboratory vial procurement subtotal (15% bulk discount at 5+ vials).
     * @return array<string, mixed>
     */
    public static function bulkEstimate(int $vialCount, float $unitPriceUsd, float $freeDeliveryUsd = 200.0): array
    {
        if ($vialCount <= 0 || $unitPriceUsd <= 0) {
            throw new \InvalidArgumentException("vialCount and unitPriceUsd must be positive");
        }
        $gross = $vialCount * $unitPriceUsd;
        $discountRate = $vialCount >= 5 ? 0.15 : 0.0;
        $discount = round($gross * $discountRate, 2);
        $net = round($gross - $discount, 2);
        return [
            "vial_count" => $vialCount,
            "unit_price_usd" => round($unitPriceUsd, 2),
            "discount_rate" => $discountRate,
            "discount_usd" => $discount,
            "net_total_usd" => $net,
            "qualifies_local_delivery" => $net >= $freeDeliveryUsd,
        ];
    }
}
