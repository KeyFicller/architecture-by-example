// Serialize access. The caller owns the fixed-size backing frames.
export class PagePool<Key> {
  private readonly free: number[];
  private readonly tables = new Map<Key, number[]>();

  constructor(capacity: number) {
    if (!Number.isSafeInteger(capacity) || capacity < 1) {
      throw new RangeError("Expected a positive frame count");
    }
    this.free = Array.from({ length: capacity }, (_, i) => capacity - 1 - i);
  }

  allocate(key: Key, count: number): boolean {
    if (!Number.isSafeInteger(count) || count < 1) {
      throw new RangeError("Expected a positive page count");
    }
    if (this.tables.has(key) || count > this.free.length) return false;

    const table = new Array<number>(count);
    this.tables.set(key, table);
    for (let page = 0; page < count; page++) {
      table[page] = this.free.pop()!;
    }
    return true;
  }

  frame(key: Key, page: number): number {
    const table = this.tables.get(key);
    if (!table || !Number.isInteger(page) || page < 0 || page >= table.length) {
      throw new RangeError("Unknown allocation or page");
    }
    return table[page];
  }

  release(key: Key): boolean {
    const table = this.tables.get(key);
    if (!table) return false;
    this.tables.delete(key);
    for (const frame of table) this.free.push(frame);
    return true;
  }
}

// TODO: Supply fixed-size storage and a unique key per live object.
// const pool = new PagePool<Key>(storage.length);
// if (pool.allocate(key, pagesNeeded)) {
//   try {
//     use(storage[pool.frame(key, page)]);
//   } finally {
//     pool.release(key);
//   }
// }
