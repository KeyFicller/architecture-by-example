import type { Read } from "./contract.ts";

export function write(read: Read, key: string, sink: (value: Uint8Array) => void): void {
  sink(read(key));
}
