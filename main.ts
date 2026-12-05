// main.ts — graded entrypoint for news-image-20261205 (full-day refresh).
//
// Node standard library only. It ships the committed entry.png (drawn by
// draw.py in this repo) to the output directory after checking it against
// the competition's file rules: PNG signature, at most 1 MiB, at most
// 1024x1024, whole file through its closing IEND chunk. The program runs
// twice in grading and both runs must write the same bytes, so the copy is
// byte-for-byte and the run is fully deterministic (no clock, no random,
// no network, no environment reads beyond the output directory).
import { copyFileSync, existsSync, mkdirSync, readFileSync } from "node:fs";
import { createHash } from "node:crypto";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const SRC_NAME = "entry.png";
const MAX_BYTES = 1048576;
const MAX_DIM = 1024;

function fail(message: string): never {
  console.error(`main.ts: ${message}`);
  process.exit(1);
}

function sha256(bytes: Buffer): string {
  return createHash("sha256").update(bytes).digest("hex");
}

function main(): void {
  const here = dirname(fileURLToPath(import.meta.url));
  const src = join(here, SRC_NAME);
  if (!existsSync(src)) fail(`missing ${SRC_NAME} next to main.ts`);

  const bytes = readFileSync(src);
  if (bytes.length > MAX_BYTES) {
    fail(`${SRC_NAME} is ${bytes.length} bytes, over the ${MAX_BYTES} cap`);
  }
  const pngSig = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
  if (bytes.length < 33 || !bytes.subarray(0, 8).equals(pngSig)) {
    fail(`${SRC_NAME} does not start with a PNG signature`);
  }
  const width = bytes.readUInt32BE(16);
  const height = bytes.readUInt32BE(20);
  if (width > MAX_DIM || height > MAX_DIM) {
    fail(`${SRC_NAME} is ${width}x${height}, over the ${MAX_DIM}x${MAX_DIM} cap`);
  }
  // The file must end with a complete IEND chunk: 4-byte length 0, the
  // four bytes "IEND", then a 4-byte CRC.
  const tail = bytes.subarray(bytes.length - 12);
  if (
    tail.readUInt32BE(0) !== 0 ||
    !tail.subarray(4, 8).equals(Buffer.from("IEND"))
  ) {
    fail(`${SRC_NAME} has no closing IEND chunk`);
  }

  const outDir = process.env.MAKEFUN_OUTPUT_DIR || "/output";
  mkdirSync(outDir, { recursive: true });
  const dest = join(outDir, SRC_NAME);
  copyFileSync(src, dest);

  // Verify after write: the shipped copy must be byte-identical.
  const shipped = readFileSync(dest);
  if (sha256(shipped) !== sha256(bytes)) {
    fail(`shipped copy of ${SRC_NAME} differs from the committed file`);
  }
  console.log(
    `main.ts: wrote ${dest} ${width}x${height} ${shipped.length} bytes ` +
      `sha256 ${sha256(shipped)}`,
  );
}

main();
