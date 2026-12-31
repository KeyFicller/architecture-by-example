// Wire once inside the owning module. Export only the returned query.
export function makeQuery<Key, State>(
  load: (key: Key) => State,
  policy: (state: State) => boolean,
): (key: Key) => boolean {
  return key => policy(load(key));
}

// Build-time check. Resolve ownership and visibility from package metadata.
export type SymbolRef = {
  readonly owner: string;
  readonly public: boolean;
};

export function allowed(
  source: string,
  target: SymbolRef,
  dependencies: ReadonlySet<string>,
): boolean {
  if (source === target.owner) return true;
  return target.public && dependencies.has(target.owner);
}

// TODO: Bind load and policy in the owner; pass the same query to each caller.
// const query = makeQuery(load, policy);
// TODO: In CI, check every resolved import against the source's manifest.
// if (!allowed(source, symbol, manifest[source])) report(symbol);
