import type { Shop } from "./shop.ts";

// Supply a stock lookup keyed by shop ID and item ID.
export type Lookup = (shopId: string, item: string) => number;

export function available(shop: Shop, item: string, lookup: Lookup): boolean {
  return lookup(shop.id, item) > 0;
}
