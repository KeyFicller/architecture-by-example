import { total } from "./checkout/total.ts";
import { makeQuote, type Quote, type Rule } from "./pricing/api.ts";

export function assemble(
  delivery: Quote, rules: ReadonlyMap<string, Rule>,
): Quote {
  // Bind adapters at startup, outside the shared foundation.
  const tax = makeQuote(rules);
  return request => total(request, delivery, tax);
}

// Supply your delivery adapter and region-specific rules here.
// const checkout = assemble(delivery, rules);
