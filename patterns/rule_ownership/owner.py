############ owner.py
def owner(valid, write):
    def submit(item):
        if not valid(item):
            return False
        write(item)
        return True

    return submit


############ entry.py
def handle(item, submit):
    return submit(item)


############ assembly.py
# @to_implement Supply the rule and a private database writer.
def assemble(valid, write):
    submit = owner(valid, write)
    return lambda item: handle(item, submit)
