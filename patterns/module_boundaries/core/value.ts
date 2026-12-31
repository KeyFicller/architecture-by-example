export type Request = Readonly<{
  amount: bigint; // Integer minor units, in one currency.
  region: string;
}>;
