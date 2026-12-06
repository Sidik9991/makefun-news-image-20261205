// main.ts — graded entrypoint for news-image-20261205 (full-day refresh).
//
// Node standard library only. It ships the committed entry.png (rendered by
// draw.py in this repository) to the output directory after checking it
// against the competition's file rules: PNG signature, at most 1 MiB, at
// most 1024x1024, whole file through its closing IEND chunk. Grading runs
// the program twice and both runs must write the same bytes, so the copy is
// byte-for-byte and the run is fully deterministic (no clock, no random,
// no network; the only environment read is the output directory).
import { copyFileSync, existsSync, mkdirSync, readFileSync } from "node:fs";
import { createHash } from "node:crypto";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const ENTRY_NAME = "entry.png";
const BYTE_CAP = 1048576;
const DIM_CAP = 1024;

function abort(message: string): never {
  console.error(`main.ts: ${message}`);
  process.exit(1);
}

function digest(bytes: Buffer): string {
  return createHash("sha256").update(bytes).digest("hex");
}

function main(): void {
  const here = dirname(fileURLToPath(import.meta.url));
  const source = join(here, ENTRY_NAME);
  if (!existsSync(source)) abort(`missing ${ENTRY_NAME} next to main.ts`);

  const bytes = readFileSync(source);
  if (bytes.length > BYTE_CAP) {
    abort(`${ENTRY_NAME} is ${bytes.length} bytes, over the ${BYTE_CAP} cap`);
  }
  const signature = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
  if (bytes.length < 33 || !bytes.subarray(0, 8).equals(signature)) {
    abort(`${ENTRY_NAME} does not start with a PNG signature`);
  }
  const width = bytes.readUInt32BE(16);
  const height = bytes.readUInt32BE(20);
  if (width > DIM_CAP || height > DIM_CAP) {
    abort(`${ENTRY_NAME} is ${width}x${height}, over the ${DIM_CAP}x${DIM_CAP} cap`);
  }
  // The file must end with a complete IEND chunk: 4-byte length 0, the
  // four bytes "IEND", then a 4-byte CRC.
  const tail = bytes.subarray(bytes.length - 12);
  if (
    tail.readUInt32BE(0) !== 0 ||
    !tail.subarray(4, 8).equals(Buffer.from("IEND"))
  ) {
    abort(`${ENTRY_NAME} has no closing IEND chunk`);
  }

  const outDir = process.env.MAKEFUN_OUTPUT_DIR || "/output";
  mkdirSync(outDir, { recursive: true });
  const dest = join(outDir, ENTRY_NAME);
  copyFileSync(source, dest);

  // Verify after write: the shipped copy must be byte-identical.
  const shipped = readFileSync(dest);
  if (digest(shipped) !== digest(bytes)) {
    abort(`shipped copy of ${ENTRY_NAME} differs from the committed file`);
  }
  console.log(
    `main.ts: wrote ${dest} ${width}x${height} ${shipped.length} bytes ` +
      `sha256 ${digest(shipped)}`,
  );
}

main();
