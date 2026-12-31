export type Shop = Readonly<{ id: string; name: string }>;

export function rename(shop: Shop, name: string, notify: (shop: Shop) => void): Shop {
  const updated = { id: shop.id, name };
  notify(updated);
  return updated;
}
