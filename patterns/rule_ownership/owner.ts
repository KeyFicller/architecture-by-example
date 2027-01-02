// ############ owner.ts
type Submit<T> = (item: T) => boolean;

export function owner<T>(valid: (item: T) => boolean, write: (item: T) => void): Submit<T> {
  return item => {
    if (!valid(item)) return false;
    write(item);
    return true;
  };
}

// ############ entry.ts
export function handle<T>(item: T, submit: Submit<T>) {
  return submit(item);
}

// ############ assembly.ts
// @to_implement Supply the rule and a private database writer.
export function assemble<T>(valid: (item: T) => boolean, write: (item: T) => void): Submit<T> {
  const submit = owner(valid, write);
  return item => handle(item, submit);
}
