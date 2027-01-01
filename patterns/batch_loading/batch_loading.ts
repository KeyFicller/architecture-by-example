// ############ source.ts
// @to_implement Fetch distinct keys. Omit missing keys.
export type FetchMany<K, V> = (keys: readonly K[]) => Promise<ReadonlyMap<K, V>>;

// ############ loader.ts
export class Loader<K, V> {
  private pending = new Map<K, PromiseWithResolvers<V | undefined>>();

  read(key: K) {
    if (!this.pending.has(key))
      this.pending.set(key, Promise.withResolvers<V | undefined>());
    return this.pending.get(key)!.promise;
  }

  async flush(fetchMany: FetchMany<K, V>) {
    if (!this.pending.size) return;
    const batch = this.pending;
    this.pending = new Map();
    try {
      const rows = await fetchMany([...batch.keys()]);
      for (const [key, ticket] of batch) ticket.resolve(rows.get(key));
    } catch (error) {
      for (const ticket of batch.values()) ticket.reject(error);
    }
  }
}
