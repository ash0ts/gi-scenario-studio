import type { GuidedFixture } from "./demo";

type Design = GuidedFixture["alternatives"][number];

export function inspectRuns(design: Design, storms: GuidedFixture["storms"]) {
  const runs = design.storm_runs;
  const ids = new Set(storms.map((storm) => storm.storm_id));
  if (ids.size !== 4 || storms.length !== 4 || runs.length !== ids.size ||
      new Set(runs.map((run) => run.run_id)).size !== runs.length ||
      !runs.every((run) => /^run_[a-f0-9]{20}$/.test(run.run_id) && ids.delete(run.storm_id))) {
    throw new Error(`${design.id} needs one run per storm`);
  }
  // Two storms may tie. Use the recorded identity rather than whichever appears first.
  const worst = design.screening.worst_peak_change;
  const peak = runs.find((run) => run.storm_id === worst.storm_id);
  if (!peak || peak.outfall_peak_cfs !== worst.alternative_outfall_peak_cfs ||
      peak.baseline_outfall_peak_cfs !== worst.baseline_outfall_peak_cfs ||
      peak.outfall_peak_delta_cfs !== worst.delta_cfs ||
      worst.delta_cfs !== Math.max(...runs.map((run) => run.outfall_peak_delta_cfs))) {
    throw new Error(`${design.id} has inconsistent peak evidence`);
  }
  const volume = runs.reduce((largest, run) =>
    run.outfall_volume_million_gallons > largest.outfall_volume_million_gallons ? run : largest);
  const accepted = runs.filter((run) => run.qa_status === "accepted").length;
  return { peak, volume, accepted };
}

const ids = ["ALT-017", "ALT-207", "ALT-109", "ALT-014"];
const limits = { minimumReductionPercent: 6, maximumCostThousandUSD: 200, maximumPeakIncreaseCfs: 0 };

export function teachingSample(fixture: GuidedFixture) {
  if (fixture.fixture_id !== "cedar_trace_exact_v2" || fixture.project_kind !== "demo" ||
      fixture.teaching_alternative_ids.length !== ids.length ||
      !ids.every((id) => fixture.teaching_alternative_ids.includes(id))) {
    throw new Error("Expected the four Cedar Trace teaching designs");
  }
  const baselines = new Map(fixture.baseline.runs.map((run) => [run.storm_id, run]));
  if (baselines.size !== 4 || fixture.baseline.runs.length !== 4 ||
      !fixture.storms.every((storm) => baselines.get(storm.storm_id)?.qa.status === "accepted")) {
    throw new Error("Missing or unaccepted Cedar Trace baseline");
  }
  const designs = ids.map((id) => {
    const matches = fixture.alternatives.filter((design) => design.id === id);
    if (matches.length !== 1 || !matches[0].retained_artifacts) throw new Error(`Missing unique evidence for ${id}`);
    const design = matches[0];
    const { peak, volume, accepted } = inspectRuns(design, fixture.storms);
    const reductionPercent = design.outfall_volume_reduction_percent;
    const costThousandUSD = design.present_value_cost_thousand_usd;
    if (accepted !== fixture.storms.length || !design.screening.checks.some((check) =>
      check.rule_id === "solver_qa" && check.passes)) throw new Error(`${id} failed QA`);
    if (![reductionPercent, costThousandUSD].every(Number.isFinite)) throw new Error(`Invalid metrics for ${id}`);
    const runs = design.storm_runs.map((run) => {
      const { outfall_peak_cfs: peakCfs, baseline_outfall_peak_cfs: baselineCfs,
        outfall_peak_delta_cfs: deltaCfs, outfall_volume_million_gallons: volumeMgal } = run;
      if (![peakCfs, baselineCfs, deltaCfs, volumeMgal].every(Number.isFinite) ||
          ![run.input_sha256, run.output_sha256, run.report_sha256].every((value) => /^[a-f0-9]{64}$/.test(value)) ||
          ![run.runoff_continuity_error_percent, run.flow_continuity_error_percent].every((value) =>
            Number.isFinite(value) && Math.abs(value) <= 2) ||
          baselines.get(run.storm_id)?.metrics.outfall_peak_cfs !== baselineCfs ||
          Math.abs(peakCfs - baselineCfs - deltaCfs) > 1e-8) throw new Error(`Invalid storm metrics for ${id}`);
      return {
        storm: fixture.storms.find((storm) => storm.storm_id === run.storm_id)!.name,
        id: run.run_id, baselineCfs, peakCfs, deltaCfs, volumeMgal,
      };
    });
    const rules = {
      volume: reductionPercent >= limits.minimumReductionPercent,
      cost: costThousandUSD <= limits.maximumCostThousandUSD,
      peak: runs.every((run) => run.deltaCfs <= limits.maximumPeakIncreaseCfs),
      qa: accepted === runs.length,
    };
    return { id, reductionPercent, costThousandUSD, accepted, rules, passes: Object.values(rules).every(Boolean),
      worstPeakRun: peak.run_id, largestVolumeRun: volume.run_id, runs };
  });
  if (new Set(designs.flatMap((design) => design.runs.map((run) => run.id))).size !== 16) {
    throw new Error("Duplicate run identifiers");
  }
  return { fixture: fixture.fixture_id, synthetic: true, limits, designs };
}
