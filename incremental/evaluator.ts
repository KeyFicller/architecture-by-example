type Equal<T> = (previous: T, next: T) => boolean;

abstract class Node<T> {
  private value!: T;
  private revision = 0;

  constructor(private readonly equal: Equal<T> = Object.is) {}

  get version(): number {
    return this.revision;
  }

  protected commit(result: T): void {
    if (!this.version || !this.equal(this.value, result)) {
      this.value = result;
      this.revision++;
    }
  }

  protected refresh(_visited: Set<object>): void {}

  resolve(visited: Set<object>): T {
    if (!visited.has(this)) {
      this.refresh(visited);
      visited.add(this);
    }
    return this.value;
  }

  read(): T {
    return this.resolve(new Set());
  }
}

export class Input<T> extends Node<T> {
  constructor(initial: T, equal?: Equal<T>) {
    super(equal);
    this.set(initial);
  }

  set(value: T): void {
    this.commit(value);
  }
}

type Inputs<A extends unknown[]> = { [K in keyof A]: Node<A[K]> };

export class Derived<A extends unknown[], T> extends Node<T> {
  private readonly inputs: Inputs<A>;
  private seen?: number[];

  constructor(
    private readonly compute: (...args: A) => T,
    inputs: Inputs<A>,
    equal?: Equal<T>,
  ) {
    super(equal);
    this.inputs = [...inputs];
  }

  protected override refresh(visited: Set<object>): void {
    const values = this.inputs.map(node => node.resolve(visited)) as A;
    const versions = this.inputs.map(node => node.version);
    const seen = this.seen;
    if (seen && versions.every((v, i) => v === seen[i])) return;

    this.commit(this.compute(...values));
    this.seen = versions;
  }
}

// TODO: Supply immutable inputs and pure functions for your graph.
// const source = new Input(initial);
// const left = new Derived(computeLeft, [source]);
// const right = new Derived(computeRight, [source]);
// const merged = new Derived(merge, [left, right]);
// const output = new Derived(finish, [merged]);
// output.read();
// source.set(updated);
// output.read();
