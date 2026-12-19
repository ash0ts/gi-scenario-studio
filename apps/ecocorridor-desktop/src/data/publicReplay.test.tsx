import { fireEvent, render, screen, within } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import projection from "../../../../benchmarks/ecocorridor/ridgeway/ui_projection.json";
import { PublicReplayApp } from "../../../ecocorridor-replay/src/PublicReplayApp";
import { loadPublicRidgewayFixture, parsePublicRidgewayFixture, recordedRidgewayExample } from "../../../ecocorridor-replay/src/replayData";

describe("Ridgeway recorded replay", () => {
  it("recomputes the four safeguard cases and renders the same numbers without relying on color", () => {
    const sample = recordedRidgewayExample(projection);
    expect(sample.mask.filter(Boolean)).toHaveLength(48);
    expect(sample.cases.map((entry) => entry.reviewMaskChangePct.toFixed(2))).toEqual(["47.35", "59.59", "65.65", "64.77"]);
    render(<PublicReplayApp fixture={loadPublicRidgewayFixture()} />);
    expect(screen.getByText("Verified replay")).toBeVisible();
    fireEvent.click(screen.getByRole("button", { name: /Robustness board/ }));
    const table = within(screen.getByRole("table", { name: /Summed current/ }));
    for (const entry of sample.cases) {
      expect(table.getByText(`+${entry.reviewMaskChangePct.toFixed(2)}%`)).toBeVisible();
    }
    fireEvent.click(screen.getByRole("button", { name: /Evidence package/ }));
    expect(screen.getByRole("button", { name: /Download evidence/ })).toBeEnabled();
  });

  it("accepts an empty v1.1 projection and refuses any leftover result or map", () => {
    const draft = {
      ...projection, schemaVersion: "ecocorridor-replay/v1.1", evidenceState: "ENGINE_RUN_REQUIRED",
      releaseReplayEligible: false, releaseBlocker: "Recorded results are unavailable.",
      baselinePortfolioId: null, manifestSha256: null, currentRasters: [], reviewMask: null,
      portfolios: projection.portfolios.map((entry) => ({
        ...entry, id: null, costUsd: null, hypothesisRanks: null, ruleStatus: "unavailable",
        passCount: null, worstResistanceChangePct: null, worstScenarioId: null,
        roadMaskFlag: null, scenarioResults: [],
      })),
    };
    const parsed = parsePublicRidgewayFixture(draft);
    render(<PublicReplayApp fixture={parsed} />);
    expect(screen.getByText("Replay unavailable")).toBeVisible();
    expect(() => recordedRidgewayExample(draft)).toThrow(/unavailable/);
    expect(() => parsePublicRidgewayFixture({ ...draft, currentRasters: projection.currentRasters })).toThrow();
    expect(() => parsePublicRidgewayFixture({ ...draft, portfolios: projection.portfolios })).toThrow();
  });

  it.each(["eligibility", "evidence"] as const)("withholds claims and actions on failed %s", (check) => {
    const fixture = loadPublicRidgewayFixture();
    if (check === "eligibility") fixture.releaseReplayEligible = false;
    else fixture.evidenceState = "ENGINE_RUN_REQUIRED";
    const { container } = render(<PublicReplayApp fixture={fixture} />);
    expect(screen.getByText("Evidence withheld")).toBeVisible();
    expect(container.textContent).not.toMatch(/verified/i);
    fireEvent.click(screen.getByRole("button", { name: /Robustness board/ }));
    expect(screen.queryByRole("slider")).toBeNull();
    fireEvent.click(screen.getByRole("button", { name: /Evidence package/ }));
    expect(container.textContent).not.toMatch(/verified|download evidence/i);
  });

  it.each(["missing", "swapped", "cell", "mask", "change", "flag", "empty baseline", "missing cell", "role", "purpose"])("rejects inconsistent %s data", (fault) => {
    const copy = structuredClone(projection);
    const candidate = copy.portfolios.find((item) => item.role === "carry-forward")!;
    const result = candidate.scenarioResults.find((item) => item.scenarioId.includes("safeguard"))!;
    const raster = copy.currentRasters.find((item) => item.runId === result.portfolioMapRunId)!;
    if (fault === "empty baseline") copy.currentRasters.find((item) => item.runId === result.baselineMapRunId)!.cells.fill(0);
    if (fault === "missing cell") Object.assign(raster.cells, { 8: null });
    if (fault === "role") copy.portfolios[0].role = "carry-forward";
    if (fault === "purpose") copy.scenarios.find((item) => item.id === result.scenarioId)!.purpose = "target";
    if (fault === "missing") copy.currentRasters.pop();
    if (fault === "swapped") raster.scenarioId = "different";
    if (fault === "cell") raster.cells[8] += 0.001;
    if (fault === "change") result.reviewMaskChangePct += 0.01;
    if (fault === "flag") candidate.roadMaskFlag = false;
    if (fault === "mask") [copy.reviewMask.cells[7], copy.reviewMask.cells[8]] = [1, 0];
    expect(() => recordedRidgewayExample(copy)).toThrow();
  });
});
