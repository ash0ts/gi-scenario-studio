import { mkdir, writeFile } from "node:fs/promises";
import { checkedReplay, recordedRidgewayExample } from "./src/replayData.ts";

const sample = recordedRidgewayExample(await checkedReplay());
const output = new URL("../../dist/ridgeway/", import.meta.url);
await mkdir(output, { recursive: true });
await writeFile(new URL("sample.json", output), JSON.stringify(sample));
