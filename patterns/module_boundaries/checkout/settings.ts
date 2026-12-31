import { heading } from "../forms.ts";
import type { Shop } from "../shop.ts";

export function settings(shop: Shop): string {
  return heading(shop) + " / Checkout";
}
