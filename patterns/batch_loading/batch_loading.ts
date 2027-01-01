// ############ contract.ts
// Bind one access scope. Omit absent keys and reject on failure.
export type FetchMany<K, V> = (keys: readonly K[]) => Promise<ReadonlyMap<K, V>>;

// ############ loader.ts
export async function load<K, V>(
  keys: readonly K[], limit: number, fetchMany: FetchMany<K, V>,
): Promise<(V | undefined)[]> {
  if (!Number.isSafeInteger(limit) || limit < 1) throw new RangeError("Invalid limit");

  const unique = [...new Set(keys)];
  const found = new Map<K, V>();
  for (let start = 0; start < unique.length; start += limit) {
    const batch = unique.slice(start, start + limit);
    const rows = await fetchMany(batch);
    for (const [key, value] of rows) found.set(key, value);
  }

  return keys.map(key => found.get(key));
}
