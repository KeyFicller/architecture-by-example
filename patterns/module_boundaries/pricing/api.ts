import type { Request } from "../core/value.ts";

export type Rule = (amount: bigint) => bigint;
export type Quote = (request: Request) => bigint;

export function makeQuote(rules: ReadonlyMap<string, Rule>): Quote {
  // Keep the lookup private. Replace it here to change storage.
  const byRegion = new Map(rules);
  return request => {
    const rule = byRegion.get(request.region);
    if (!rule) throw new RangeError("Unknown region");
    return rule(request.amount);
  };
}
