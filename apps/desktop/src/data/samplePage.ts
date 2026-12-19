import type { teachingSample } from "./teachingSample";

const escapeHtml = (value: string) => value.replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;");

export function samplePage({ designs, limits }: ReturnType<typeof teachingSample>) {
  return `<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Cedar Trace storm comparison</title>
<style>body{max-width:64rem;margin:auto;padding:1rem;color:#182f31;font:1rem/1.5 system-ui}
table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}
th,td,caption{padding:.6rem;text-align:left;border-bottom:1px solid #b7cdc8}th{background:#edf5f1}
caption{font-weight:bold}section{overflow:auto;margin:1.5rem 0}</style>
<main><h1>Cedar Trace storm comparison</h1>
<p>Synthetic teaching data only. These four designs are examples, not site predictions or engineering recommendations.</p>
<p>Each design must reduce total outfall volume by at least ${limits.minimumReductionPercent}%, cost at most $${limits.maximumCostThousandUSD}k,
raise no storm peak and pass every run quality check. Only displayed values are rounded.</p>
<section tabindex="0" aria-label="Design comparison"><table><caption>Four designs across four storms</caption>
<thead><tr><th>Design</th><th>Reduction</th><th>Cost</th><th>Peak rule</th><th>QA</th><th>Overall</th></tr></thead><tbody>
${designs.map((d) => `<tr><th scope="row">${d.id}</th><td>${d.reductionPercent.toFixed(2)}%</td>
<td>$${d.costThousandUSD.toFixed(2)}k</td><td>${d.rules.peak ? "Pass" : "Fail"}</td><td>${d.accepted}/${d.runs.length}</td>
<td>${d.passes ? "Pass" : "Fail"}</td></tr>`).join("")}</tbody></table></section>
<section tabindex="0" aria-label="Storm evidence"><table><caption>Outfall peaks in ft³/s and volume in million gallons</caption>
<thead><tr><th>Design</th><th>Storm</th><th>Baseline → design</th><th>Change</th><th>Volume</th><th>Evidence</th></tr></thead><tbody>
${designs.flatMap((d) => d.runs.map((r) => `<tr><th scope="row">${d.id}</th><td>${escapeHtml(r.storm)}</td>
<td>${r.baselineCfs.toFixed(2)} → ${r.peakCfs.toFixed(2)}</td><td>${r.deltaCfs > 0 ? "+" : ""}${r.deltaCfs.toFixed(2)}</td>
<td>${r.volumeMgal.toFixed(3)}</td><td>${r.id === d.worstPeakRun ? "Peak rule " : ""}${r.id === d.largestVolumeRun ? "Largest volume" : ""}</td></tr>`)).join("")}
</tbody></table></section><a href="sample.json">Read the recorded values (JSON)</a></main></html>`;
}
