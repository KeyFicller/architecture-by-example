type Claim<T> = { found: true; task: T } | { found: false };

class Deque<T> {
  private entries = new Map<number, T>();
  private front = 0;
  private back = 0;

  push(task: T): void {
    this.entries.set(this.back++, task);
  }

  claim(end: "front" | "back"): Claim<T> {
    if (this.front === this.back) return { found: false };
    const key = end === "back" ? --this.back : this.front++;
    const task = this.entries.get(key)!;
    this.entries.delete(key);
    if (this.entries.size === 0) this.front = this.back = 0;
    return { found: true, task };
  }
}

// Keep all queues on one coordinator. Workers request tasks by message.
export class ReadyQueues<T> {
  private readonly queues: Deque<T>[];

  constructor(workers: number) {
    if (!Number.isInteger(workers) || workers < 1) {
      throw new RangeError("Invalid worker count");
    }
    this.queues = Array.from({ length: workers }, () => new Deque<T>());
  }

  private queue(id: number): Deque<T> {
    if (!Number.isInteger(id) || id < 0 || id >= this.queues.length) {
      throw new RangeError("Invalid worker ID");
    }
    return this.queues[id];
  }

  push(owner: number, task: T): void {
    this.queue(owner).push(task);
  }

  take(worker: number): Claim<T> {
    const local = this.queue(worker).claim("back");
    if (local.found) return local;

    const count = this.queues.length;
    for (let offset = 1; offset < count; offset++) {
      const peer = this.queues[(worker + offset) % count];
      const stolen = peer.claim("front");
      if (stolen.found) return stolen;
    }
    return { found: false };
  }
}

// TODO: Supply the task type and worker messaging policy.
// const queues = new ReadyQueues<Job>(workerCount);
// queues.push(owner, readyTask());
// const claim = queues.take(worker);
// if (claim.found) dispatch(worker, claim.task);
// else waitOrRetry(worker);
