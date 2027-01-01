import type { Read } from "./contract.ts";

export function validate(read: Read, key: string, accept: (value: Uint8Array) => boolean): boolean {
  return accept(read(key));
}
