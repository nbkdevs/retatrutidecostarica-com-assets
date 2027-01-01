"use strict";
const DELTA_H_J = 83144.72;
const GAS_R = 8.314472;

function audit(readingsC, intervalMin, minC, maxC) {
  let high = 0, low = 0, expSum = 0;
  for (const c of readingsC) {
    if (c > maxC) high++;
    if (c < minC) low++;
    expSum += Math.exp(-DELTA_H_J / (GAS_R * (c + 273.15)));
  }
  const mktC = ((-DELTA_H_J / GAS_R) / Math.log(expSum / readingsC.length)) - 273.15;
  const excursionMin = (high + low) * intervalMin;
  const peakC = Math.max(...readingsC);
  const lowC = Math.min(...readingsC);
  let verdict = "PASS";
  if (mktC > maxC || peakC > 25 || excursionMin > 120) verdict = "QUARANTINE";
  else if (high > 0 || low > 0) verdict = "WARN";
  return { verdict, mktC: mktC.toFixed(2), lowC: lowC.toFixed(1), peakC: peakC.toFixed(1), excursionMin, high, low };
}

function render() {
  const raw = document.getElementById("readings").value;
  const nums = raw.split(/[,\s]+/).map(Number).filter(Number.isFinite);
  const interval = Math.max(1, Number(document.getElementById("interval").value || 30));
  const minC = Number(document.getElementById("minC").value || 2);
  const maxC = Number(document.getElementById("maxC").value || 8);
  const box = document.getElementById("res");
  if (!nums.length) {
    box.textContent = "Enter at least one numeric temperature reading.";
    return;
  }
  const r = audit(nums, interval, minC, maxC);
  box.innerHTML =
    '<div>Status: <span class="badge ' + r.verdict + '">' + r.verdict + '</span></div>' +
    '<div style="margin-top:6px">Arrhenius MKT: <strong>' + r.mktC + ' °C</strong></div>' +
    '<div>Range: <strong>' + r.lowC + ' °C – ' + r.peakC + ' °C</strong></div>' +
    '<div>Excursion time: <strong>' + r.excursionMin + ' min</strong> (' + r.high + ' high / ' + r.low + ' low)</div>';
}

document.getElementById("calc").addEventListener("click", render);
render();
