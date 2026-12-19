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

// Match generate_guided_ui_fixture.py. toFixed rounds a tie away from zero,
// whereas Python chooses the even digit. Only treat an exact binary half at
// this precision as a tie (2.675, for example, is stored just below halfway).
function displayed(value: number, digits: number) {
  const scale = 10 ** digits;
  const scaled = value * scale;
  if (Math.abs(scaled % 1) === 0.5 && Number.isInteger(value * 2 ** (digits + 1))) {
    return (2 * Math.round(scaled / 2)) / scale;
  }
  return Number(value.toFixed(digits));
}

const nonnegative = (value: number) => Number.isFinite(value) && value >= 0;
const withinContinuityLimit = (value: number) => Number.isFinite(value) && Math.abs(value) <= 2;
const hash = /^[a-f0-9]{64}$/;

// Reconstruct the unit prices from the versioned basis in the projection.
// Its four-decimal price labels lose precision before multiplying by units.
function unitPrices(fixture: GuidedFixture) {
  const basis = fixture.cost_basis;
  const { unit_costs_thousand_usd: units, analysis_horizon_years: years } = basis;
  const rate = basis.real_discount_rate_percent / 100;
  const slots = fixture.candidate_slots;
  if (!basis.confirmed_for_demo_arithmetic_only || !Number.isSafeInteger(years) || years <= 0 ||
      !nonnegative(rate) || slots.length !== Object.keys(units).length ||
      new Set(slots.map((slot) => slot.slot_id)).size !== slots.length) {
    throw new Error("Invalid Cedar Trace cost basis.");
  }
  const annuity = rate === 0 ? years : (1 - (1 + rate) ** -years) / rate;
  return slots.map((slot) => {
    const id = slot.slot_id as keyof typeof units;
    const unit = units[id];
    if (!unit || ![unit.capex, unit.annual_om, unit.replacement].every(nonnegative) ||
        !unit.replacement_years.every((year) => Number.isSafeInteger(year) && year > 0 && year <= years)) {
      throw new Error(`Invalid cost inputs for ${id}`);
    }
    const replacements = unit.replacement_years.reduce<number>(
      (sum, year) => sum + unit.replacement / (1 + rate) ** year, 0);
    const price = unit.capex + unit.annual_om * annuity + replacements;
    if (!nonnegative(price) || displayed(price, 4) !== fixture.present_value_unit_costs_thousand_usd[id]) {
      throw new Error(`Inconsistent unit cost for ${id}`);
    }
    return { id, price, min: slot.min_additional_units, max: slot.max_additional_units };
  });
}

function verifyDesign(design: Design, prices: ReturnType<typeof unitPrices>, baselineVolume: number) {
  const { id, vector, additional_units: counts } = design;
  if (vector.length !== prices.length || Object.keys(counts).length !== prices.length) {
    throw new Error(`${id} has incomplete quantities`);
  }
  const cost = prices.reduce((sum, slot, index) => {
    const count = vector[index];
    if (!Number.isSafeInteger(count) || count < slot.min || count > slot.max || count !== counts[slot.id]) {
      throw new Error(`${id} has inconsistent quantities for ${slot.id}`);
    }
    return sum + count * slot.price;
  }, 0);
  const volume = design.storm_runs.reduce((sum, run) => sum + run.outfall_volume_million_gallons, 0);
  const reduction = 100 * (baselineVolume - volume) / baselineVolume;
  const peak = Math.max(...design.storm_runs.map((run) => run.outfall_peak_cfs));
  const delta = design.screening.worst_peak_change.delta_cfs;
  // Screen the original numbers. Round only when comparing the projection.
  const rules = {
    volume: reduction >= limits.minimumReductionPercent,
    cost: cost <= limits.maximumCostThousandUSD,
    peak: delta <= limits.maximumPeakIncreaseCfs,
    qa: design.storm_runs.every((run) => run.qa_status === "accepted"),
  };
  if (!rules.qa) throw new Error(`${id} failed QA`);
  const passes = Object.values(rules).every(Boolean);
  const checks = design.screening.checks;
  const shownReduction = displayed(reduction, 2);
  const shownCost = displayed(cost, 2);
  function matches(rule: string, actual: number | string, threshold: number | string, pass: boolean) {
    const check = checks.find((item) => item.rule_id === rule);
    return check?.actual === actual && check.threshold === threshold && check.passes === pass;
  }
  if (!nonnegative(cost) || !nonnegative(volume) || !Number.isFinite(reduction) ||
      displayed(volume, 3) !== design.four_storm_outfall_volume_million_gallons ||
      displayed(peak, 2) !== design.maximum_outfall_peak_cfs ||
      shownReduction !== design.outfall_volume_reduction_percent ||
      shownCost !== design.present_value_cost_thousand_usd ||
      checks.length !== 4 || design.screening.meets_all_rules !== passes ||
      design.screening.status !== (passes ? "meets_all" : "does_not_meet") ||
      !matches("aggregate_volume_reduction", shownReduction, limits.minimumReductionPercent, rules.volume) ||
      !matches("present_value_cost_cap", shownCost, limits.maximumCostThousandUSD, rules.cost) ||
      !matches("no_outfall_peak_increase", delta, limits.maximumPeakIncreaseCfs, rules.peak) ||
      !matches("solver_qa", "accepted", "accepted", rules.qa)) {
    throw new Error(`${id} screening checks disagree with the recorded costs or storm runs.`);
  }
  return { rules, passes };
}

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
  const baselineVolume = fixture.baseline.runs.reduce((sum, { metrics, hashes }) => {
    if (![metrics.outfall_volume_million_gallons, metrics.outfall_peak_cfs].every(nonnegative) ||
        ![metrics.runoff_continuity_error_percent, metrics.flow_continuity_error_percent].every(withinContinuityLimit) ||
        ![hashes.input_sha256, hashes.output_sha256, hashes.report_sha256].every((value) => hash.test(value)) ||
        hashes.solver_sha256 !== fixture.solver.sha256) {
      throw new Error("Invalid Cedar Trace baseline evidence.");
    }
    return sum + metrics.outfall_volume_million_gallons;
  }, 0);
  if (!Number.isFinite(baselineVolume) || baselineVolume <= 0 ||
      displayed(baselineVolume, 3) !== fixture.baseline.four_storm_outfall_volume_million_gallons) {
    throw new Error("Inconsistent Cedar Trace baseline volume.");
  }
  const prices = unitPrices(fixture);
  const policy = fixture.guided_story.rules;
  function hasRule(id: string, operator: string, threshold: number | string) {
    const rule = policy.find((item) => item.rule_id === id);
    return rule?.operator === operator && rule.threshold === threshold;
  }
  if (policy.length !== 4 ||
      !hasRule("aggregate_volume_reduction", "at_least", limits.minimumReductionPercent) ||
      !hasRule("present_value_cost_cap", "at_most", limits.maximumCostThousandUSD) ||
      !hasRule("no_outfall_peak_increase", "at_most", limits.maximumPeakIncreaseCfs) ||
      !hasRule("solver_qa", "equals", "accepted")) {
    throw new Error("The Cedar Trace decision rules disagree with the teaching limits.");
  }
  const stormNames = new Map(fixture.storms.map((storm) => [storm.storm_id, storm.name]));
  const runIds = new Set(fixture.baseline.runs.map((run) => run.run_id));
  if (runIds.size !== 4 || !hash.test(fixture.solver.sha256)) {
    throw new Error("Missing unique baseline runs or solver hash.");
  }
  // The desktop plots every evaluated alternative. Validate them all but
  // only materialize the retained teaching rows for the static download.
  const verified = fixture.alternatives.flatMap((design) => {
    const { id } = design;
    const { peak, volume, accepted } = inspectRuns(design, fixture.storms);
    for (const run of design.storm_runs) {
      const { outfall_peak_cfs: peakCfs, baseline_outfall_peak_cfs: baselineCfs,
        outfall_peak_delta_cfs: deltaCfs, outfall_volume_million_gallons: volumeMgal } = run;
      if (![peakCfs, baselineCfs, volumeMgal].every(nonnegative) || !Number.isFinite(deltaCfs) ||
          ![run.input_sha256, run.output_sha256, run.report_sha256].every((value) => hash.test(value)) ||
          ![run.runoff_continuity_error_percent, run.flow_continuity_error_percent].every(withinContinuityLimit) ||
          baselines.get(run.storm_id)?.metrics.outfall_peak_cfs !== baselineCfs ||
          Math.abs(peakCfs - baselineCfs - deltaCfs) > 1e-8) throw new Error(`Invalid storm metrics for ${id}`);
      if (runIds.has(run.run_id)) throw new Error("Duplicate run identifiers");
      runIds.add(run.run_id);
    }
    const { rules, passes } = verifyDesign(design, prices, baselineVolume);
    if (!ids.includes(id)) return [];
    if (!design.retained_artifacts) throw new Error(`Missing retained evidence for ${id}`);
    const runs = design.storm_runs.map((run) => ({
      storm: stormNames.get(run.storm_id)!,
      id: run.run_id,
      baselineCfs: run.baseline_outfall_peak_cfs,
      peakCfs: run.outfall_peak_cfs,
      deltaCfs: run.outfall_peak_delta_cfs,
      volumeMgal: run.outfall_volume_million_gallons,
    }));
    return [{
      id,
      reductionPercent: design.outfall_volume_reduction_percent,
      costThousandUSD: design.present_value_cost_thousand_usd,
      accepted, rules, passes,
      worstPeakRun: peak.run_id, largestVolumeRun: volume.run_id, runs,
    }];
  });
  const designs = ids.map((id) => {
    const matches = verified.filter((entry) => entry.id === id);
    if (matches.length !== 1) throw new Error(`Missing unique evidence for ${id}`);
    return matches[0];
  });
  return { fixture: fixture.fixture_id, synthetic: true, limits, designs };
}
