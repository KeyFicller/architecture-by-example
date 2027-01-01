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
    let queued = false;
    start(() => {
      if (!pending || queued) return;
      queued = true;
      this.post(() => {
        const task = pending;
        pending = undefined;
        task?.();
      });
    });
    return () => { pending = undefined; };
  }

  runOne(): boolean {
    const task = this.ready.shift();
    if (!task) return false;
    task();
    return true;
  }
}

// ############ parent.ts
export function cancelGroup(children: Task[]) {
  for (const cancel of children) cancel();
}
