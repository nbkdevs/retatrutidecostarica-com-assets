"use strict";

const STANDARD_VIAL_MG = [10, 12, 15, 20, 24, 30, 40];

function round(val, decimals = 4) {
  const factor = 10 ** decimals;
  return Math.round(val * factor) / factor;
}

/**
 * Compute stock concentration from lyophilized mass (mg) and solvent volume (mL).
 */
function calculateStock(vialMg, solventMl) {
  if (!(vialMg > 0) || !(solventMl > 0)) {
    throw new RangeError("vialMg and solventMl must be positive numbers");
  }
  const stockMgPerMl = vialMg / solventMl;
  const stockUgPerMl = stockMgPerMl * 1000;
  const stockUgPerUl = stockMgPerMl;
  return {
    vialMg: round(vialMg, 4),
    solventMl: round(solventMl, 4),
    stockMgPerMl: round(stockMgPerMl, 4),
    stockUgPerMl: round(stockUgPerMl, 2),
    stockUgPerUl: round(stockUgPerUl, 4),
  };
}

/**
 * Plan a working dilution aliquot from stock concentration.
 */
function planAliquot({ vialMg, solventMl, targetUgPerMl, aliquotVolumeUl = 1000 }) {
  const stock = calculateStock(vialMg, solventMl);
  if (!(targetUgPerMl > 0) || !(aliquotVolumeUl > 0)) {
    throw new RangeError("targetUgPerMl and aliquotVolumeUl must be positive numbers");
  }
  if (targetUgPerMl > stock.stockUgPerMl) {
    throw new RangeError("targetUgPerMl cannot exceed stock concentration");
  }
  const dilutionFactor = stock.stockUgPerMl / targetUgPerMl;
  const stockTransferUl = aliquotVolumeUl / dilutionFactor;
  const diluentUl = aliquotVolumeUl - stockTransferUl;
  const totalStockUl = solventMl * 1000;
  const maxAliquots = Math.floor(totalStockUl / stockTransferUl);
  return {
    ...stock,
    targetUgPerMl: round(targetUgPerMl, 2),
    aliquotVolumeUl: round(aliquotVolumeUl, 2),
    dilutionFactor: round(dilutionFactor, 4),
    stockTransferUl: round(stockTransferUl, 2),
    diluentUl: round(diluentUl, 2),
    maxAliquots,
  };
}

/**
 * Generate a serial dilution series for analytical assay calibration curves.
 */
function serialDilution({ startUgPerMl, factor = 2, steps = 6, volumeUl = 500 }) {
  if (!(startUgPerMl > 0) || !(factor > 1) || !(steps >= 1) || !(volumeUl > 0)) {
    throw new RangeError("Invalid serial dilution parameters");
  }
  const transferUl = volumeUl / factor;
  const diluentUl = volumeUl - transferUl;
  const rows = [];
  for (let i = 0; i < steps; i++) {
    const concUgPerMl = startUgPerMl / (factor ** i);
    rows.push({
      step: i + 1,
      dilutionLabel: i === 0 ? "1:1 (stock)" : `1:${round(factor ** i, 2)}`,
      concUgPerMl: round(concUgPerMl, 4),
      concMgPerMl: round(concUgPerMl / 1000, 6),
      transferUl: i === 0 ? 0 : round(transferUl, 2),
      diluentUl: i === 0 ? 0 : round(diluentUl, 2),
    });
  }
  return rows;
}

module.exports = {
  STANDARD_VIAL_MG,
  calculateStock,
  planAliquot,
  serialDilution,
};
