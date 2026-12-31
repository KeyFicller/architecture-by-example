import type { Shop } from "./shop.ts";

export function heading(shop: Shop): string {
  // Return plain text for the admin form.
  return shop.name;
}
