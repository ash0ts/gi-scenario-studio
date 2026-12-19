import { describe, expect, it } from "vitest";
import { teachingSample } from "./teachingSample";
import { samplePage } from "./samplePage";
import fixture from "./guidedFixture.json";
import { buildGuidedData, openGuidedData } from "./demo";
import { guidedSummary } from "./guidedSummary";

const { alternatives, evaluatedAlternatives, evidence } = buildGuidedData(fixture);

describe("exact guided fixture projection", () => {
  it("keeps the lazy shell summary synchronized", () => {
    expect(guidedSummary.fixtureId).toBe(fixture.fixture_id);
    expect(guidedSummary.schemaVersion).toBe(fixture.schema_version);
    expect(guidedSummary.solverVersion).toBe(fixture.solver.version);
    expect(guidedSummary.completedJobs).toBe(fixture.job_accounting.completed_jobs);
    expect(guidedSummary.retainedRunSets).toBe(fixture.job_accounting.retained_jobs);
  });

  it("contains the complete executed job ledger", () => {
    expect(fixture.fixture_id).toBe("cedar_trace_exact_v2");
    expect(fixture.schema_version).toBe("2.0");
    expect(fixture.project_kind).toBe("demo");
    expect(fixture.fitness_disposition).toBe("not_assessed");
    expect(fixture.job_accounting).toMatchObject({
      expected_jobs: 884,
      completed_jobs: 884,
      unique_alternative_designs: 220,
      storm_cases: 4,
    });
    expect(evaluatedAlternatives).toHaveLength(220);
    expect(fixture.baseline.runs).toHaveLength(4);
    expect(fixture.alternatives.every((design) => design.storm_runs.length === 4)).toBe(true);
  });

  it("binds every projected hydraulic result to accepted runs and one solver hash", () => {
    const runs = fixture.alternatives.flatMap((design) => design.storm_runs);
    expect(runs).toHaveLength(880);
    expect(runs.every((run) => run.qa_status === "accepted")).toBe(true);
    expect(fixture.solver.version).toBe("5.2.4");
    expect(fixture.solver.sha256).toMatch(/^[a-f0-9]{64}$/);
    expect(runs.every((run) => run.input_sha256.length === 64 && run.output_sha256.length === 64)).toBe(true);
  });

  it("shows only result-independent alternatives whose artifacts were retained", () => {
    expect(alternatives).toHaveLength(4);
    expect(fixture.retained_shortlist_sequences).toEqual([13, 16, 108, 206]);
    expect(alternatives.every((alternative) => alternative.retainedArtifacts)).toBe(true);
    expect(alternatives.every((alternative) => alternative.exactRuns === 4)).toBe(true);
    const retainedRuns = fixture.alternatives
      .filter((alternative) => alternative.retained_artifacts)
      .flatMap((alternative) => alternative.storm_runs);
    expect(retainedRuns).toHaveLength(16);
    expect(fixture.job_accounting.retained_jobs).toBe(20);
    expect(retainedRuns.every((run) => Object.keys(run.artifacts).length === 3)).toBe(true);
  });

  it("projects the four-rule teaching disposition and adverse-result lesson", () => {
    const byId = Object.fromEntries(alternatives.map((alternative) => [alternative.id, alternative]));
    expect(byId["ALT-207"]).toMatchObject({
      vector: [0, 3, 2, 6],
      volumeTargetPass: true,
      costCapPass: true,
      peakGuardrailPass: true,
      qaPass: true,
      meetsAllRules: true,
    });
    expect(byId["ALT-017"]).toMatchObject({
      vector: [0, 0, 1, 6],
      volumeTargetPass: false,
      costCapPass: true,
      peakGuardrailPass: false,
      qaPass: true,
      worstPeakBaseline: 3.14,
      worstPeakAlternative: 3.21,
      worstPeakDelta: 0.07,
    });
    expect(alternatives.filter((alternative) => alternative.meetsAllRules).map((alternative) => alternative.id)).toEqual(["ALT-207"]);
  });

  it("traces every retained alternative through all four storm-specific records and artifacts", () => {
    for (const alternative of alternatives) {
      expect(evidence[alternative.id].runRecords).toHaveLength(4);
      expect(evidence[alternative.id].artifacts).toHaveLength(12);
    }
    expect(evidence["ALT-207"].subtitle).toBe("Candidate to carry forward for site and feasibility review.");
  });
});

describe("public Cedar Trace sample", () => {
  it("binds each quantity to its own storm and run", () => {
    const fields = Object.fromEntries(evidence["ALT-017"].fields.map(({ label, value }) => [label, value]));
    const { designs } = teachingSample(fixture);
    expect(designs.filter((d) => d.passes).map((d) => d.id)).toEqual(["ALT-207"]);
    expect(designs.flatMap((d) => d.runs)).toHaveLength(16);
    const caution = designs.find((d) => d.id === "ALT-017")!;
    expect(caution.runs.find((r) => r.id === fields["Peak run"])).toMatchObject({
      storm: "Synthetic long-duration 2.5 in event", baselineCfs: 3.14, peakCfs: 3.21, deltaCfs: 0.07,
    });
    expect(caution.runs.find((r) => r.id === fields["Volume run"])).toMatchObject({
      storm: "Synthetic symmetric 4.0 in stress event", deltaCfs: 0.01,
    });
    expect(fields["Peak run"]).toBe(caution.worstPeakRun);
    expect(fields["Volume run"]).toBe(caution.largestVolumeRun);
  });

  it("withholds a stale desktop decision and any incomplete run ledger", () => {
    expect(openGuidedData(fixture).alternatives).toHaveLength(4);
    const copy = structuredClone(fixture);
    copy.alternatives.find((d) => d.id === "ALT-207")!.present_value_cost_thousand_usd = 200.001;
    expect(() => openGuidedData(copy)).toThrow(/screening checks disagree/);
    const partial = structuredClone(fixture);
    partial.alternatives.shift();
    expect(() => openGuidedData(partial)).toThrow(/complete set/);
  });

  it("screens before rounding and emits a small script-free table", () => {
    const copy = structuredClone(fixture);
    // The raw reduction misses the threshold although both displayed values round to 6%.
    const target = copy.alternatives.find((d) => d.id === "ALT-207")!;
    const baseline = copy.baseline.four_storm_outfall_volume_million_gallons;
    const original = target.four_storm_outfall_volume_million_gallons;
    target.storm_runs[0].outfall_volume_million_gallons += baseline * (1 - 0.05999) - original;
    target.four_storm_outfall_volume_million_gallons = 0.703;
    target.outfall_volume_reduction_percent = 6;
    const check = target.screening.checks.find((rule) => rule.rule_id === "aggregate_volume_reduction")!;
    check.actual = 6;
    check.passes = false;
    target.screening.meets_all_rules = false;
    target.screening.status = "does_not_meet";
    const sample = teachingSample(copy);
    expect(sample.designs.find((d) => d.id === target.id)?.rules.volume).toBe(false);
    expect(sample.designs.some((d) => d.passes)).toBe(false);
    const html = samplePage(sample);
    expect(html).toContain("3.14 → 3.21");
    expect(html).toContain("Synthetic teaching data");
    expect(html.match(/scope="row"/g)).toHaveLength(20);
    expect(html + JSON.stringify(sample)).not.toMatch(/<script|artifacts|input_sha256|ALT-001|\.inp/);
  });

  it.each([
    "stale run volume", "negative volume", "stale baseline", "bad baseline QA", "negative price",
    "changed quantity", "stale unit price", "stale replacement", "stale reduction", "stale rule",
    "unretained design", "duplicate baseline ID", "changed threshold",
  ])("rejects %s in the static and desktop replay", (fault) => {
    const copy = structuredClone(fixture);
    const design = copy.alternatives.find((d) => d.id === "ALT-207")!;
    if (fault === "stale run volume") design.storm_runs[0].outfall_volume_million_gallons += 1;
    if (fault === "negative volume") design.storm_runs[0].outfall_volume_million_gallons = -1;
    if (fault === "stale baseline") copy.baseline.runs[0].metrics.outfall_volume_million_gallons += 0.01;
    if (fault === "bad baseline QA") copy.baseline.runs[0].metrics.runoff_continuity_error_percent = -2.1;
    if (fault === "negative price") design.present_value_cost_thousand_usd = -200;
    if (fault === "changed quantity") design.vector[0] += 1;
    if (fault === "stale unit price") copy.present_value_unit_costs_thousand_usd.S1_PP += 0.1;
    if (fault === "stale replacement") copy.cost_basis.unit_costs_thousand_usd.S2_RB.replacement_years = [];
    if (fault === "stale reduction") design.outfall_volume_reduction_percent += 0.01;
    if (fault === "stale rule") design.screening.checks[0].passes = false;
    if (fault === "changed threshold") copy.guided_story.rules[0].threshold = 20;
    if (fault === "unretained design") copy.alternatives[0].four_storm_outfall_volume_million_gallons += 1;
    if (fault === "duplicate baseline ID") design.storm_runs[0].run_id = copy.baseline.runs[0].run_id;
    expect(() => teachingSample(copy)).toThrow();
    expect(() => openGuidedData(copy)).toThrow();
  });

  it.each(["missing", "duplicate", "rejected", "wrong peak", "rejected baseline", "mismatched baseline", "bad hash", "continuity", "wrong identifier"])("withholds %s evidence", (failure) => {
    const copy = structuredClone(fixture);
    const design = copy.alternatives.find((d) => d.id === "ALT-207")!;
    const runs = design.storm_runs;
    if (failure === "rejected baseline") copy.baseline.runs[0].qa.status = "rejected";
    if (failure === "mismatched baseline") copy.baseline.runs[0].metrics.outfall_peak_cfs += 0.1;
    if (failure === "bad hash") runs[0].input_sha256 = "";
    if (failure === "continuity") runs[0].runoff_continuity_error_percent = -2.1;
    if (failure === "wrong identifier") runs[0].run_id = "local-draft";
    if (failure === "missing") runs.pop();
    if (failure === "duplicate") runs[0].storm_id = runs[1].storm_id;
    if (failure === "wrong peak") design.screening.worst_peak_change.storm_id = runs[0].storm_id;
    if (failure === "rejected") {
      runs[0].qa_status = "rejected";
      const data = buildGuidedData(copy);
      expect(data.alternatives.find((d) => d.id === design.id)).toMatchObject({ exactRuns: 3, qaPass: false, meetsAllRules: false });
      expect(data.evidence[design.id].claim).toContain("3 of 4");
      expect(data.evidence["qa-continuity"].fields).toContainEqual({ label: "QA status", value: "883 of 884 accepted" });
    }
    expect(() => teachingSample(copy)).toThrow();
  });
});
