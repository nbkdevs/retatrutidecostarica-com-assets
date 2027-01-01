#!/usr/bin/env node
"use strict";
const { planAliquot, serialDilution } = require("../index.js");

const args = process.argv.slice(2);
function getArg(name, fallback) {
  const idx = args.indexOf(name);
  if (idx !== -1 && idx + 1 < args.length) return Number(args[idx + 1]);
  return fallback;
}

if (args.includes("--help") || args.includes("-h")) {
  console.log("aliquot-dilution-bench — Laboratory stock & aliquot dilution calculator");
  console.log("Usage: aliquot-dilution-bench --vial-mg 20 --solvent-ml 2 --target-ug-ml 500 [--aliquot-ul 1000] [--series-steps 5]");
  console.log("For laboratory research use only. Not medical advice.");
  process.exit(0);
}

const vialMg = getArg("--vial-mg", 20);
const solventMl = getArg("--solvent-ml", 2);
const targetUgPerMl = getArg("--target-ug-ml", 500);
const aliquotVolumeUl = getArg("--aliquot-ul", 1000);
const steps = getArg("--series-steps", 0);

const plan = planAliquot({ vialMg, solventMl, targetUgPerMl, aliquotVolumeUl });
const out = { plan };
if (steps > 0) {
  out.series = serialDilution({ startUgPerMl: targetUgPerMl, factor: 2, steps });
}
console.log(JSON.stringify(out, null, 2));
