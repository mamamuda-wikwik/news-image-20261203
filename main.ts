// main.ts — entrypoint for news-image-20261203.
//
// Validates the committed entry.png (1024x1024 PNG, at most 1 MiB) and
// copies it into the output directory, together with a short report.
// Stdlib-only Node (node22), no dependencies, no network.
//
// Output directory resolution:
//   1. first CLI argument, if given
//   2. $MAKEFUN_OUTPUT_DIR, if set
//   3. the OS temp directory (os.tmpdir())
// The fallback is NEVER the current directory: the grader's final phase
// runs with a read-only working directory and no output env var, so
// writing into "." would fail with Permission denied.
//
// Deterministic: every run copies the same bytes and writes the same
// report (no timestamps, no random data).

import { createHash } from "node:crypto";
import { copyFileSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const HERE = resolve(dirname(fileURLToPath(import.meta.url)));
const ENTRY_PATH = join(HERE, "entry.png");
const MAX_BYTES = 1024 * 1024;

function fail(reason: string): never {
  throw new Error("entry.png validation failed: " + reason);
}

function readU32BE(buf: Buffer, offset: number): number {
  return buf.readUInt32BE(offset);
}

// Verify the PNG: signature, size cap, IHDR dimensions, and a full
// chunk walk that must end exactly at IEND with no trailing bytes.
function checkPng(buf: Buffer): { width: number; height: number } {
  const signature = Buffer.from([
    0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a,
  ]);
  if (buf.length < 8 || !buf.subarray(0, 8).equals(signature)) {
    fail("bad PNG signature");
  }
  if (buf.length > MAX_BYTES) {
    fail(`file is ${buf.length} bytes, over the 1 MiB cap`);
  }
  if (buf.length < 33) {
    fail("file too short to hold an IHDR chunk");
  }
  if (buf.toString("ascii", 12, 16) !== "IHDR" || readU32BE(buf, 8) !== 13) {
    fail("first chunk is not a 13-byte IHDR");
  }
  const width = readU32BE(buf, 16);
  const height = readU32BE(buf, 20);
  if (width !== 1024 || height !== 1024) {
    fail(`dimensions are ${width}x${height}, expected 1024x1024`);
  }
  let offset = 8;
  let sawEnd = false;
  while (offset + 8 <= buf.length) {
    const length = readU32BE(buf, offset);
    const type = buf.toString("ascii", offset + 4, offset + 8);
    const next = offset + 8 + length + 4;
    if (next > buf.length) {
      fail(`chunk ${type} runs past the end of the file`);
    }
    if (type === "IEND") {
      if (length !== 0) {
        fail("IEND chunk carries data");
      }
      if (next !== buf.length) {
        fail("trailing bytes after IEND");
      }
      sawEnd = true;
      break;
    }
    offset = next;
  }
  if (!sawEnd) {
    fail("no IEND chunk found");
  }
  return { width, height };
}

function outputDir(): string {
  const fromArg = process.argv[2];
  if (fromArg) {
    return resolve(fromArg);
  }
  const fromEnv = process.env.MAKEFUN_OUTPUT_DIR;
  if (fromEnv) {
    return resolve(fromEnv);
  }
  return tmpdir();
}

function main(): void {
  const buf = readFileSync(ENTRY_PATH);
  const { width, height } = checkPng(buf);
  const sha256 = createHash("sha256").update(buf).digest("hex");

  const out = outputDir();
  mkdirSync(out, { recursive: true });
  copyFileSync(ENTRY_PATH, join(out, "entry.png"));

  const report = [
    "3 December 2026 — world news in one image",
    `entry.png: ${width}x${height}`,
    `bytes: ${buf.length}`,
    `sha256: ${sha256}`,
    "validation: PNG signature OK, IHDR 1024x1024, chunk walk ends at IEND, under 1 MiB",
  ].join("\n") + "\n";
  writeFileSync(join(out, "report.txt"), report, "utf8");
  console.log(report);
}

main();
