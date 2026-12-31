from dataclasses import dataclass


@dataclass(frozen=True)
class Request:
    amount: int  # Integer minor units, in one currency.
    region: str
