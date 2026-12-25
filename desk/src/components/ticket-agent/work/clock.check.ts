//// Neoffice — added file (no upstream equivalent)
/**
 * Self-check for the hours and durations people type in « Note time » (clock.ts). Run with:
 *   node_modules/.bin/tsx src/components/ticket-agent/work/clock.check.ts
 */
import assert from "node:assert/strict";
import { clockText, readClock, readLength } from "./clock";

for (const [typed, minutes] of [
  ["10:15", 615],
  ["10h15", 615],
  ["10 h 15", 615],
  ["10.15", 615],
  ["1015", 615],
  ["915", 555],
  ["9", 540],
  ["9h", 540],
  ["24:00", null],
  ["10:75", null],
  ["soon", null],
  ["", null],
] as const) {
  assert.equal(readClock(typed), minutes, `the hour « ${typed} »`);
}

for (const [typed, minutes] of [
  ["1 h 45", 105],
  ["1:45", 105],
  ["1h", 60],
  ["1.75", 105],
  ["1,5 h", 90],
  ["45 min", 45],
  ["90", 90],
  ["2", 120],
  ["0", 0],
  ["a while", null],
] as const) {
  assert.equal(readLength(typed), minutes, `the duration « ${typed} »`);
}

assert.equal(clockText(615), "10:15");
assert.equal(clockText(5), "00:05");
console.log("clock.check.ts: ok");
