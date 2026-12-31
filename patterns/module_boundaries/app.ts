import { canStart } from "./checkout/buyer.ts";
import { settings } from "./checkout/settings.ts";
import type { Lookup } from "./inventory.ts";
import { rename, type Shop } from "./shop.ts";

export function assemble(lookup: Lookup, refresh: (title: string) => void) {
  const notify = (shop: Shop) => refresh(settings(shop));
  return {
    changeName: (shop: Shop, name: string) => rename(shop, name, notify),
    checkout: (shop: Shop, item: string) => canStart(shop, item, lookup),
  };
}
