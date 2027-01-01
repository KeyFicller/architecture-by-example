// ############ store.ts
export class Store<T> {
  #value: T;
  #version = 0;

  constructor(initial: T) { this.#value = initial; }

  read() {
    return { value: this.#value, version: this.#version };
  }

  commit(expected: number, next: T) {
    if (this.#version !== expected) return false;
    this.#value = next;
    this.#version++;
    return true;
  }
}

// ############ client.ts
// @to_implement Supply a pure transformation of the snapshot value.
export async function attempt<T>(store: Store<T>, change: (value: T) => Promise<T>) {
  const snap = store.read();
  return store.commit(snap.version, await change(snap.value));
}
