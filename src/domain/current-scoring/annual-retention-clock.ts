import { dateOnly, instant } from "@/shared/time";

export type RetentionClock =
  | { precision: "TIMESTAMP"; value: string }
  | { precision: "DATE_ONLY"; date: string; timezone: "UTC" | "Asia/Ho_Chi_Minh" }
  | { precision: "UNKNOWN" };

function bounds(clock: RetentionClock) {
  if (clock.precision === "UNKNOWN") return null;
  if (clock.precision === "TIMESTAMP") {
    // Source clocks can retain submillisecond precision. Governance clocks use instant().
    const match = /^(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2})(?:\.(\d{1,9}))?(Z|[+-]\d{2}:\d{2})$/.exec(clock.value);
    if (!match) throw new TypeError("INVALID_SOURCE_INSTANT");
    dateOnly(match[1].slice(0, 10));
    if (+match[1].slice(11, 13) > 23) throw new TypeError("INVALID_SOURCE_INSTANT");
    const seconds = Date.parse(match[1] + match[3]);
    if (!Number.isFinite(seconds)) throw new TypeError("INVALID_SOURCE_INSTANT");
    const at = BigInt(seconds) * 1_000_000n + BigInt((match[2] ?? "").padEnd(9, "0"));
    return { first: at, last: at };
  }
  const date = dateOnly(clock.date);
  if (clock.timezone !== "UTC" && clock.timezone !== "Asia/Ho_Chi_Minh") throw new TypeError("UNKNOWN_CLOCK_ZONE");
  const first = BigInt(Date.parse(date + "T00:00:00" + (clock.timezone === "UTC" ? "Z" : "+07:00"))) * 1_000_000n;
  return { first, last: first + 86_400_000_000_000n - 1n };
}

export const governanceClock = (value: string): RetentionClock => ({ precision: "TIMESTAMP", value: instant(value) });

/** Causality is considered only for overlapping intervals and must be independently authenticated. */
export function retainedNoLater(a: RetentionClock, b: RetentionClock, causalProof?: () => boolean) {
  const left = bounds(a), right = bounds(b);
  return !!(left && right && (left.last <= right.first ||
    (left.first <= right.last && !!causalProof?.())));
}

/** Availability by the end of the Vietnam economic cutoff day. */
export function retainedPublicBy(clock: RetentionClock, cutoff: string) {
  const source = bounds(clock);
  const day = bounds({ precision: "DATE_ONLY", date: cutoff, timezone: "Asia/Ho_Chi_Minh" })!;
  return !!source && source.last <= day.last;
}

/** An implementation record must be entirely after the historical economic cutoff. */
export function retainedAfterCutoff(clock: RetentionClock, cutoff: string) {
  const source = bounds(clock);
  const day = bounds({ precision: "DATE_ONLY", date: cutoff, timezone: "Asia/Ho_Chi_Minh" })!;
  return !!source && source.first > day.last;
}
