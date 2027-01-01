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
