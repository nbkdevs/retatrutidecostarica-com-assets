"use strict";
const WINDOWS = {
  lyophilized: { "-20": 730, "4": 180, "22": 14 },
  reconstituted: { "-20": 90, "4": 28, "22": 1 }
};
function calc() {
  const state = document.getElementById("state").value;
  const temp = document.getElementById("temp").value;
  const days = Math.max(0, Number(document.getElementById("days").value || 0));
  const cycles = Math.max(0, Number(document.getElementById("cycles").value || 0));
  const maxDays = WINDOWS[state][temp];
  const remaining = Math.max(0, maxDays - days);
  let risk = "LOW";
  if (cycles >= 4 || remaining === 0 || (state === "reconstituted" && temp === "22")) risk = "HIGH";
  else if (cycles >= 2 || remaining <= Math.round(maxDays * 0.2)) risk = "MODERATE";
  document.getElementById("out").innerHTML =
    '<div>Risk Level: <span class="badge ' + risk + '">' + risk + '</span></div>' +
    '<div style="margin-top:6px">Nominal window: <strong>' + maxDays + ' days</strong></div>' +
    '<div>Remaining window: <strong>' + remaining + ' days</strong></div>' +
    '<div>Cycles logged: <strong>' + cycles + '</strong></div>';
}
document.getElementById("go").addEventListener("click", calc);
calc();
