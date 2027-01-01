import type { Read } from "./contract.ts";
import type { Fetch } from "./source.ts";

export function adapt(fetch: Fetch): Read {
  return (key) => {
    const chunks = Array.from(fetch(key), chunk => chunk.slice());
    const size = chunks.reduce((n, chunk) => n + chunk.length, 0);
    const value = new Uint8Array(size);
    let offset = 0;
    for (const chunk of chunks) {
      value.set(chunk, offset);
      offset += chunk.length;
    }
    return value;
  };
}
