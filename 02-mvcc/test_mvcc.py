import unittest
from mvcc import Store, experiments


class TestStore(unittest.TestCase):
    def test_snapshot_and_own_writes(self):
        db = Store()
        a, b = db.begin(), db.begin()
        a.writes["A"] = False
        self.assertFalse(db.read(a, "A"))
        self.assertTrue(db.read(b, "A"))
        self.assertEqual(db.commit(a), [])
        self.assertTrue(db.read(b, "A"))
        self.assertFalse(db.read(db.begin(), "A"))

    def test_write_conflict_is_atomic(self):
        db = Store()
        a, b = db.begin(), db.begin()
        a.writes["A"] = False
        b.writes.update(A=False, B=False)
        db.commit(a)
        self.assertEqual(db.commit(b), ["A"])
        self.assertTrue(db.read(db.begin(), "B"))
        self.assertEqual(db.clock, 1)

    def test_write_skew_and_validation(self):
        logs = experiments()
        self.assertEqual([logs[k][-1]["on"] for k in ("serial","snapshot","validate")],
                         [1,0,1])
        self.assertEqual(logs["snapshot"][4]["views"]["B"], {"A": True, "B": True})
        self.assertEqual(logs["snapshot"][:5], logs["validate"][:5])
        self.assertEqual(logs["validate"][-1]["conflicts"], ["A"])
        self.assertEqual(logs["serial"][-1]["action"], "stay")


if __name__ == "__main__":
    unittest.main()
