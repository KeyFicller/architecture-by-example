import type { Request } from "../core/value.ts";
import type { Quote } from "../pricing/api.ts";

export function total(request: Request, delivery: Quote, tax: Quote): bigint {
  // Only values cross the boundary. Neither quote calls Checkout.
  const shipping = delivery(request);
  const taxes = tax(request);
  return request.amount + shipping + taxes;
}
