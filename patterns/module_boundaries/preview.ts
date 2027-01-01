import type { Read } from "./contract.ts";

export function preview(read: Read, key: string, limit: number): Uint8Array {
  return read(key).slice(0, Math.max(0, limit));
}
