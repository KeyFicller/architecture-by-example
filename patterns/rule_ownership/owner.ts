// ############ owner.ts
type Submit = (amount: number) => boolean;

// @to_implement Supply the private write operation at assembly time.
export function owner(limit: number, write: (amount: number) => void): Submit {
  return (amount) => {
    if (amount > limit) return false;
    write(amount);
    return true;
  };
}

// ############ entry.ts
export function handle(amount: number, submit: Submit) {
  return submit(amount);
}

// ############ assembly.ts
export function assemble(limit: number, write: (amount: number) => void): Submit {
  const submit = owner(limit, write);
  return amount => handle(amount, submit);
}
