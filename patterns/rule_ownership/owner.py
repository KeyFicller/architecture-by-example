from collections.abc import Callable

############ owner.py
Submit = Callable[[int], bool]

# @to_implement Supply the private write operation at assembly time.
def owner(limit: int, write: Callable[[int], None]) -> Submit:
    def submit(amount: int) -> bool:
        if amount > limit:
            return False
        write(amount)
        return True

    return submit


############ entry.py
def handle(amount: int, submit: Submit) -> bool:
    return submit(amount)
