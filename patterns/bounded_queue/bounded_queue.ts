type Result<T> = { found: true; item: T } | { found: false };

// All producers and consumers call this queue on one event loop.
export class BoundedQueue<T> {
  private readonly slots: (T | undefined)[] = [];
  private head = 0;
  private count = 0;

  constructor(private readonly limit: number) {
    if (!Number.isSafeInteger(limit) || limit < 1) {
      throw new RangeError("Expected positive integer capacity");
    }
  }

  offer(item: T): boolean {
    if (this.count >= this.limit) return false;
    const tail = (this.head + this.count) % this.limit;
    this.slots[tail] = item;
    this.count++;
    return true;
  }

  take(): Result<T> {
    if (!this.count) return { found: false };
    const item = this.slots[this.head] as T;
    this.slots[this.head] = undefined;
    this.head = (this.head + 1) % this.limit;
    this.count--;
    return { found: true, item };
  }
}

// TODO: Choose a task type, capacity and overload policy.
// const queue = new BoundedQueue<Task>(capacity);
// Producer: if (!queue.offer(task)) reject(task);
// Worker: const next = queue.take();
// if (next.found) process(next.item);
