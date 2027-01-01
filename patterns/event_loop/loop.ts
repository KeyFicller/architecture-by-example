// ############ io.ts
type Task = () => void;
// @to_implement Start I/O without blocking. Deliver wake on the loop thread.
type Start = (wake: Task) => void;

// ############ loop.ts
export class Loop {
  private readonly ready: Task[] = [];

  post(task: Task) {
    this.ready.push(task);
  }

  waitFor(start: Start, resume: Task) {
    let pending: Task | undefined = resume;
    start(() => {
      if (!pending) return;
      const task = pending;
      pending = undefined;
      this.post(task);
    });
  }

  runOne(): boolean {
    const task = this.ready.shift();
    if (!task) return false;
    task();
    return true;
  }
}
