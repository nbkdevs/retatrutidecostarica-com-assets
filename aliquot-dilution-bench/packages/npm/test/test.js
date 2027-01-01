"use strict";
const assert = require("assert");
const { calculateStock, planAliquot, serialDilution } = require("../index.js");

const s = calculateStock(20, 2);
assert.strictEqual(s.stockMgPerMl, 10);
assert.strictEqual(s.stockUgPerMl, 10000);

const p = planAliquot({ vialMg: 20, solventMl: 2, targetUgPerMl: 500, aliquotVolumeUl: 1000 });
assert.strictEqual(p.dilutionFactor, 20);
assert.strictEqual(p.stockTransferUl, 50);
assert.strictEqual(p.diluentUl, 950);
assert.strictEqual(p.maxAliquots, 40);

const series = serialDilution({ startUgPerMl: 1000, factor: 2, steps: 4, volumeUl: 400 });
assert.strictEqual(series.length, 4);
assert.strictEqual(series[3].concUgPerMl, 125);
console.log("npm tests passed");
