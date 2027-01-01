// Supply the native driver here. Chunks arrive in order.
export type Fetch = (key: string) => Iterable<Uint8Array>;
