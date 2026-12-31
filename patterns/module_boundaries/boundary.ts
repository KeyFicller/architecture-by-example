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
