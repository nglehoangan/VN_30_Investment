export const WP5_V3 = "wp5-analyst-forecast-v3.0-bank-isolated";

type Parameter = {
  selected: number;
  conservative: number;
  adverse: number;
  population: string;
  normalization: string;
  rationale: string;
  confidence: "HIGH" | "MEDIUM" | "LOW";
  trigger: string;
  kind: "ESTIMATE" | "FORECAST" | "CONDITIONAL";
  anchors: {ref: string; availableOn: string}[];
};

export type ForecastBasis = {
  version: typeof WP5_V3;
  parameters: Record<string, Parameter>;
  decision: string;
  upside: string;
  downside: string;
};

export function forecastGaps(basis: ForecastBasis, keys: string[], cutoff: string, usable: (ref: string, cutoff: string) => boolean) {
  const text = (value: unknown) => typeof value === "string" && !!value.trim();
  if (basis.version !== WP5_V3 || ![basis.decision,basis.upside,basis.downside].every(text))
    return ["V3_FORECAST_DECISION_REQUIRED"];
  return keys.flatMap(key => {
    const row = basis.parameters?.[key];
    return row && [row.selected,row.conservative,row.adverse].every(Number.isFinite) &&
      [row.population,row.normalization,row.rationale,row.trigger].every(text) &&
      ["HIGH","MEDIUM","LOW"].includes(row.confidence) &&
      ["ESTIMATE","FORECAST","CONDITIONAL"].includes(row.kind) &&
      Array.isArray(row.anchors) && row.anchors.length > 0 && row.anchors.every(anchor => {
        const day = Date.parse(anchor.availableOn);
        return Number.isFinite(day) && new Date(day).toISOString().slice(0,10) === anchor.availableOn &&
          anchor.availableOn <= cutoff && usable(anchor.ref,cutoff);
      }) ? [] : ["V3_UNSUPPORTED_FORECAST:" + key];
  });
}

export const bankRelative = ["HISTORICAL_NORMALIZED_PB", "COMPARABLE_BANK_PB"] as const;

export function primaryPoints(value: number, price: number) {
  return [.70,.80,.90,.97,1.03,1.15].filter(limit => value / price >= limit).length;
}

export function mosPoints(value: number, price: number, contained: boolean) {
  if (price >= value) return 0;
  if (price * 10 > value * 9) return 1;
  return contained && price * 4 <= value * 3 ? 3 : 2;
}

export type RelativeReference = {
  type: "OWN" | "PEERS";
  issuerRisk?: {market: string; business: string; roe: number; npl: number; car: number};
  anchors: {id: string; observed: string; available: string; multiple: number; basisVerified: boolean; ref: string;
    market?: string; business?: string; roe?: number; npl?: number; car?: number}[];
};

export function qualifiedRelativeMultiple(reference: RelativeReference | undefined, cutoff: string, conservative: boolean,
  usable: (ref: string, cutoff: string) => boolean): number | null {
  if (!reference || !["OWN","PEERS"].includes(reference.type) || !Array.isArray(reference.anchors)) return null;
  const time = (day: string) => {
    const ms = Date.parse(day);
    return Number.isFinite(ms) && new Date(ms).toISOString().slice(0,10) === day ? ms : NaN;
  };
  const day = 86_400_000;
  const current = time(cutoff);
  const values = new Map<string, number>();
  for (const row of reference.anchors) {
    const observed = time(row.observed), available = time(row.available);
    const age = (current-observed)/day;
    if (!row.id.trim() || row.basisVerified !== true || !usable(row.ref,cutoff) || !Number.isFinite(row.multiple) ||
        row.multiple <= 0 || !Number.isFinite(age) || age <= 0 || !Number.isFinite(available)) continue;
    if (reference.type === "OWN") {
      const delay = (observed-available)/day;
      if (age > 1827 || delay < 0 || delay > 7) continue;
    } else {
      const issuer = reference.issuerRisk;
      if (!issuer || !issuer.market || !issuer.business || row.market !== issuer.market || row.business !== issuer.business ||
          age > 90 || available < observed || available > current ||
          ![row.roe,row.npl,row.car,issuer.roe,issuer.npl,issuer.car].every(Number.isFinite) ||
          Math.abs(row.roe!-issuer.roe) > .05 || Math.abs(row.npl!-issuer.npl) > .01 ||
          Math.abs(row.car!-issuer.car) > .02) continue;
    }
    if (values.has(row.id)) return null;
    values.set(row.id,row.multiple);
  }
  const sorted = [...values.values()].sort((a,b) => a-b);
  if (sorted.length < 3) return null;
  const mid = Math.floor(sorted.length/2);
  return conservative ? sorted[0] : (sorted[mid] + sorted[Math.floor((sorted.length-1)/2)])/2;
}
