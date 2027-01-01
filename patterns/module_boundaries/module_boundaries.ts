// ############ core.ts
export type Read = (key: string) => Uint8Array;

export function preview(read: Read, key: string, limit: number) {
  return read(key).slice(0, Math.max(0, limit));
}

// ############ adapter.ts
// @to_implement Fetch yields the chunks for one key in order.
type Fetch = (key: string) => Iterable<Uint8Array>;

export function adapt(fetch: Fetch): Read {
  function* bytes(key: string) {
    for (const chunk of fetch(key)) yield* chunk;
  }
  return key => Uint8Array.from(bytes(key));
}

// ############ app.ts
export function run(fetch: Fetch, key: string, limit: number) {
  return preview(adapt(fetch), key, limit);
}
