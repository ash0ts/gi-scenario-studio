import { mkdir, writeFile } from "node:fs/promises";
import fixture from "./src/data/guidedFixture.json" with { type: "json" };
import { teachingSample } from "./src/data/teachingSample.ts";
import { samplePage } from "./src/data/samplePage.ts";

const sample = teachingSample(fixture);
const output = new URL("../../dist/cedar-trace/", import.meta.url);
await mkdir(output, { recursive: true });
await writeFile(new URL("sample.json", output), JSON.stringify(sample, null, 2));
await writeFile(new URL("index.html", output), samplePage(sample));
