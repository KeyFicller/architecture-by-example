# MVCC · How can two valid decisions leave a shift uncovered?

Doctors A and B are both on duty. At least one must stay. Each transaction reads both rows and changes its own row only if both doctors are present. In serial order, the second doctor sees that the first has left.

## Run

From this directory, run the simulation and tests.

```sh
python3 mvcc.py
python3 -m unittest -v
```

Open the [interactive lab](https://keyficller.github.io/architecture-by-example/labs.html?lang=en#mvcc), select Snapshot isolation and stop at step 5. Compare the committed versions with B’s view. Switch to Serial and check when B took its snapshot.

## Version visibility

In [mvcc.py](mvcc.py), `Store.rows` holds a version chain for each key, starting at version 0. A transaction takes a snapshot of the current clock when it starts. Reads prefer local pending writes, then the newest committed version no later than the snapshot. All writes in one commit share a version number.

| Step | A | B | On duty after the step |
| --- | --- | --- | --- |
| 1 | Take snapshot v0 | | Both |
| 2 | | Take snapshot v0 | Both |
| 3 | See both and request leave | | Both |
| 4 | Commit A at v1 | | B |
| 5 | | Read v0, see both and request leave | B |
| 6 | | Commit B at v2 | Neither |

B reads after A commits, but its snapshot predates that commit. Since the transactions write different rows, checking only for write conflicts permits **write skew**.

## Change the commit check

| Policy | B’s snapshot | Count B reads | Outcome |
| --- | --- | --- | --- |
| Serial | v1 | 1 | B stays |
| Snapshot isolation | v0 | 2 | B commits and nobody stays |
| Validate reads | v0 | 2 | B detects A’s update and aborts |

The [tests](test_mvcc.py) check that the last two traces agree through step 5. In `Store.commit()`, validation expands from written keys to all keys read or written. This can increase aborts and require retries.

## Change the interleaving

In `experiments()`, replace both occurrences of `ABAABB` with `ABABAB`. Each letter advances that transaction through begin, read and commit. Now B reads before A commits. Run `python3 mvcc.py` again and compare step 4 and the final count. Validation still detects A’s update at step 6.

This deterministic model uses two fixed keys and atomic commit checks. It omits threads, range queries, phantom detection, persistence and version reclamation. See [PostgreSQL transaction isolation](https://www.postgresql.org/docs/current/transaction-iso.html) for a production implementation’s snapshot and retry semantics.
