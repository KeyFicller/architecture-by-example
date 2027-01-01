// ############ context.ts
type Context = Readonly<{ trace: string; id: string }>;
type Span = {
  current: Context; parent: string; name: string;
  elapsedMs: number; failed: boolean;
};

// ############ scope.ts
// @to_implement Export completed spans without throwing.
type Emit = (span: Span) => void;

export async function observe(
  caller: Context, id: string, name: string, emit: Emit,
  work: (current: Context) => Promise<void>,
) {
  const current = { trace: caller.trace, id };
  const start = performance.now();
  let failed = true;
  try {
    await work(current);
    failed = false;
  } finally {
    emit({ current, parent: caller.id, name, elapsedMs: performance.now() - start, failed });
  }
}
