import { adapt } from "./adapter.ts";
import type { Read } from "./contract.ts";
import type { Fetch } from "./source.ts";

export function assemble(fetch: Fetch): Read {
  // Bind at startup. Pass the resulting function to each consumer.
  return adapt(fetch);
}
