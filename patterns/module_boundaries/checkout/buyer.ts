import { available, type Lookup } from "../inventory.ts";
import type { Shop } from "../shop.ts";

export function canStart(shop: Shop, item: string, lookup: Lookup): boolean {
  // Preflight only. Reserve inventory when placing the order.
  return available(shop, item, lookup);
}
