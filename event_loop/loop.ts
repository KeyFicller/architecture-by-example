type Task = () => void;
type Start = (wake: Task) => void;

// Deliver all callbacks on the loop thread.
export class Loop {
  private readonly ready: Task[] = [];

  post(task: Task): void {
    this.ready.push(task);
  }

  waitFor(start: Start, resume: Task): void {
    let pending: Task | undefined = resume;

    const wake = () => {
      if (!pending) return;
      const task = pending;
      pending = undefined;
      this.post(task);
    };

    start(wake);
  }

  runOne(): boolean {
    const task = this.ready.shift();
    if (!task) return false;
    task();
    return true;
  }
}

// TODO: Supply a nonblocking start(wake) and the remaining work.
// const loop = new Loop();
// loop.post(() => loop.waitFor(start, resume));
// loop.post(other);
// On each host turn, deliver events and call loop.runOne().
// If it returns false, wait for an event before trying again.
