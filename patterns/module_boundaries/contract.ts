// A successful read returns the complete value, including an empty one.
export type Read = (key: string) => Uint8Array;
