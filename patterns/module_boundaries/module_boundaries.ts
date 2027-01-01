// ############ contract.ts
// A successful read returns the complete value, including an empty one.
export type Read = (key: string) => Uint8Array;

// ############ preview.ts
export function preview(read: Read, key: string, limit: number): Uint8Array {
  return read(key).slice(0, Math.max(0, limit));
}

// ############ validate.ts
export function validate(read: Read, key: string, accept: (value: Uint8Array) => boolean): boolean {
  return accept(read(key));
}

// ############ write.ts
export function write(read: Read, key: string, sink: (value: Uint8Array) => void): void {
  sink(read(key));
}

// ############ source.ts
// Supply the native driver here. Chunks arrive in order.
export type Fetch = (key: string) => Iterable<Uint8Array>;

// ############ adapter.ts
export function adapt(fetch: Fetch): Read {
  return (key) => {
    const chunks = Array.from(fetch(key), chunk => chunk.slice());
    const size = chunks.reduce((n, chunk) => n + chunk.length, 0);
    const value = new Uint8Array(size);
    let offset = 0;
    for (const chunk of chunks) {
      value.set(chunk, offset);
      offset += chunk.length;
    }
    return value;
  };
}

// ############ app.ts
export function assemble(fetch: Fetch): Read {
  // Bind at startup. Pass the resulting function to each consumer.
  return adapt(fetch);
}

// ############ packages.ts
export function packages(): Map<string, Set<string>> {
  return new Map([
    ["preview", new Set(["contract"])],
    ["validate", new Set(["contract"])],
    ["write", new Set(["contract"])],
    ["contract", new Set<string>()],
    ["adapter", new Set(["contract", "source"])],
    ["source", new Set<string>()],
  ]);
}

// ############ impact.ts
export function impact(deps: ReadonlyMap<string, Iterable<string>>, changed: string): Set<string> {
  const callers = new Map<string, Set<string>>();
  for (const name of deps.keys()) callers.set(name, new Set());
  for (const [caller, targets] of deps) {
    for (const target of targets) {
      const users = callers.get(target);
      if (!users) throw new Error("Unknown target " + target);
      users.add(caller);
    }
  }

  if (!callers.has(changed)) throw new Error("Unknown module " + changed);
  const affected = new Set([changed]);
  const pending = [changed];
  while (pending.length) {
    const current = pending.pop()!;
    for (const caller of callers.get(current)!) {
      if (affected.has(caller)) continue;
      affected.add(caller);
      pending.push(caller);
    }
  }
  return affected;
}

// ############ boundary.ts
// Run after validating the package manifests form a DAG.
export type Reference = {
  source: string;
  target: string;
  exported: boolean; // Visibility of the symbol in the target package.
};

export function verify(
  root: string,
  deps: ReadonlyMap<string, ReadonlySet<string>>,
  refs: Iterable<Reference>,
  bootAndTest: (root: string, loaded: ReadonlySet<string>) => boolean,
): "undeclared" | "private" | "isolation" | "pass" {
  const loaded = new Set<string>();
  const pending = [root];
  while (pending.length) {
    const pkg = pending.pop()!;
    if (loaded.has(pkg)) continue;
    const direct = deps.get(pkg);
    if (!direct) throw new Error("Missing manifest for " + pkg);
    loaded.add(pkg);
    for (const target of direct) pending.push(target);
  }

  for (const ref of refs) {
    if (!loaded.has(ref.source) || ref.source === ref.target) continue;
    if (!deps.get(ref.source)!.has(ref.target)) return "undeclared";
    if (!ref.exported) return "private";
  }

  return bootAndTest(root, loaded) ? "pass" : "isolation";
}

// Supply resolved references from your build tools. Run the callback in
// a fresh process with only the listed packages and external libraries.
