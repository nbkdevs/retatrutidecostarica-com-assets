"use strict";
const vscode = require("vscode");

function evaluateCoa(rec) {
  const minPurity = rec.minPurityPercent ?? 98.0;
  const maxPpm = rec.maxPpmError ?? 50.0;
  const maxVar = rec.maxNetVariancePercent ?? 5.0;
  const purityOk = rec.purityPercent >= minPurity;
  const massErrorDa = rec.observedDa - rec.theoreticalDa;
  const massErrorPpm = (massErrorDa / rec.theoreticalDa) * 1e6;
  const massOk = Math.abs(massErrorPpm) <= maxPpm;
  const netVar = ((rec.measuredMg - rec.labeledMg) / rec.labeledMg) * 100;
  const netMassOk = Math.abs(netVar) <= maxVar;
  const verdict = purityOk && massOk && netMassOk ? "PASS" : (purityOk && massOk ? "WARN" : "FAIL");
  return {
    lotId: rec.lotId || "UNKNOWN",
    verdict,
    purityOk,
    massErrorDa: Number(massErrorDa.toFixed(4)),
    massErrorPpm: Number(massErrorPpm.toFixed(2)),
    massOk,
    netVariancePercent: Number(netVar.toFixed(2)),
    netMassOk,
  };
}

function activate(context) {
  const cmd = vscode.commands.registerCommand("coaPurityVerifier.verifySelection", async () => {
    const editor = vscode.window.activeTextEditor;
    let raw = editor ? editor.document.getText(editor.selection).trim() : "";
    if (!raw) {
      raw = await vscode.window.showInputBox({
        prompt: "Paste COA JSON (lotId, purityPercent, theoreticalDa, observedDa, labeledMg, measuredMg)",
        value: JSON.stringify({
          lotId: "LOT-2026-041",
          purityPercent: 99.2,
          theoreticalDa: 4731.33,
          observedDa: 4731.40,
          labeledMg: 20.0,
          measuredMg: 20.3,
        }),
      }) || "";
    }
    if (!raw) return;
    try {
      const rep = evaluateCoa(JSON.parse(raw));
      vscode.window.showInformationMessage(
        `COA ${rep.lotId}: ${rep.verdict} | MS error ${rep.massErrorPpm} ppm | Net var ${rep.netVariancePercent}%`
      );
    } catch (err) {
      vscode.window.showErrorMessage(`Invalid COA JSON: ${err.message}`);
    }
  });
  context.subscriptions.push(cmd);
}

function deactivate() {}

module.exports = { activate, deactivate, evaluateCoa };
