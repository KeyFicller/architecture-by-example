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

// ############ collector.ts
export function rebuild(spans: Span[]) {
  const traces = new Map<string, Map<string, Span[]>>();
  for (const span of spans) {
    const { trace } = span.current;
    if (!traces.has(trace)) traces.set(trace, new Map());
    const children = traces.get(trace)!;
    if (!children.has(span.parent)) children.set(span.parent, []);
    children.get(span.parent)!.push(span);
  }
  return traces;
}
