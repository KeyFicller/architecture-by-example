export type Reply = "confirmed" | "unknown" | "rejected";
export type Progress = Readonly<{
  run: string;
  cursor: number;
  blocked: boolean;
}>;

// Each command is a public operation on one state owner.
// The owner must deduplicate (run, cursor) atomically with its own change.
export type Command = (run: string, cursor: number) => Reply;

// Only the coordinator knows which owner runs next.
export function advance(
  p: Progress,
  plan: readonly Command[],
  save: (state: Progress) => void,
): Progress {
  if (!Number.isSafeInteger(p.cursor) || p.cursor < 0 || p.cursor > plan.length) {
    throw new RangeError("invalid cursor");
  }
  if (p.blocked || p.cursor === plan.length) return p;

  const command = plan[p.cursor];
  const reply = command(p.run, p.cursor);
  if (reply === "unknown") return p; // Reuse the same operation key.

  const next = reply === "confirmed"
    ? { ...p, cursor: p.cursor + 1 }
    : { ...p, blocked: true };
  save(next);
  return next;
}

// TODO: Persist initial progress and pin the plan and inputs per run.
// Under one writer per run, reload before each call, including after errors.
// advance(store.load(run), planFor(run), store.save.bind(store));
