type Read<T> = (key: string) => T;

class Entry<T> {
  version = 1;
  seen = new Map<string, number>();
  users = new Set<string>();
  dirty = false;
  constructor(public value: T) {}
}

// Single-threaded. Use disjoint input and rule keys and immutable values.
export class Evaluator<T> {
  private graph = new Map<string, Entry<T>>();
  private active = new Set<string>();

  constructor(
    private compute: (key: string, get: Read<T>) => T,
    private equal: (a: T, b: T) => boolean = Object.is,
  ) {}

  set(key: string, value: T): void {
    if (this.active.size) throw new Error("update inputs between evaluations");
    const node = this.graph.get(key);
    if (!node) {
      this.graph.set(key, new Entry(value));
    } else if (!this.equal(node.value, value)) {
      node.value = value;
      node.version++;
      const pending = [...node.users];
      while (pending.length) {
        const user = this.graph.get(pending.pop()!)!;
        if (!user.dirty) {
          user.dirty = true;
          for (const k of user.users) pending.push(k);
        }
      }
    }
  }

  read(key: string): T {
    let node = this.graph.get(key);
    if (node && !node.dirty) return node.value;
    if (this.active.has(key)) throw new Error("cycle at " + key);
    this.active.add(key);
    try {
      if (node) {
        let valid = true;
        for (const [dep, version] of node.seen) {
          this.read(dep);
          if (this.graph.get(dep)!.version !== version) {
            valid = false;
            break;
          }
        }
        if (valid) {
          node.dirty = false;
          return node.value;
        }
      }

      const seen = new Map<string, number>();
      const get = (dep: string) => {
        const result = this.read(dep);
        seen.set(dep, this.graph.get(dep)!.version);
        return result;
      };
      const value = this.compute(key, get);
      if (!node) {
        node = new Entry(value);
        this.graph.set(key, node);
      } else if (!this.equal(node.value, value)) {
        node.value = value;
        node.version++;
      }

      // Even equal results may now depend on different inputs.
      for (const dep of node.seen.keys()) this.graph.get(dep)!.users.delete(key);
      for (const dep of seen.keys()) this.graph.get(dep)!.users.add(key);
      node.seen = seen;
      node.dirty = false;
      return node.value;
    } finally {
      this.active.delete(key);
    }
  }
}

// TODO: Dispatch compute(key, get) to your rules. Read all inputs via get.
// const graph = new Evaluator(compute);
// graph.set(inputKey, initial);
// graph.read(target);
// graph.set(inputKey, updated);
// graph.read(target);
