// ############ contract.ts
// @to_implement FetchMany reads one batch. Omit missing keys.
export type FetchMany<K, V> = (keys: readonly K[]) => Promise<ReadonlyMap<K, V>>;

// ############ loader.ts
export async function load<K, V>(keys: readonly K[], limit: number, fetchMany: FetchMany<K, V>) {
  if (!Number.isSafeInteger(limit) || limit < 1) throw new RangeError("Invalid limit");
  const unique = [...new Set(keys)];
  const found = new Map<K, V>();
  for (let i = 0; i < unique.length; i += limit) {
    const batch = unique.slice(i, i + limit);
    for (const [k, v] of await fetchMany(batch)) found.set(k, v);
  }
  return keys.map(key => found.get(key));
}
