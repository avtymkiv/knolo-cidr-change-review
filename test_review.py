import json
import unittest
from pathlib import Path
from review import review

def item(id, domain, prefix):
    return {"id":id, "domain":domain, "prefix":prefix}

class ReviewTests(unittest.TestCase):
    def test_fixture(self):
        r=review(json.loads(Path(__file__).with_name("sample.json").read_text()))
        by_id={a["id"]:a for a in r["allocations"]}
        self.assertEqual(by_id["proposal"]["canonical"],"192.0.2.32/27")
        self.assertEqual(by_id["v6a"]["total_addresses"],"18446744073709551616")
        self.assertEqual(by_id["point-link"]["total_addresses"],"2")
        self.assertTrue(any(f["kind"] == "HOST_BITS" and f["id"] == "proposal" for f in r["findings"]))
        pairs={(f["kind"], tuple(f["ids"])) for f in r["findings"] if "ids" in f}
        self.assertEqual(pairs,{("OVERLAP",("office","proposal")),
                                ("CROSS_DOMAIN",("isolated","office")),
                                ("CROSS_DOMAIN",("isolated","proposal")),
                                ("DUPLICATE",("v6a","v6b"))})
    def test_adjacent(self):
        self.assertEqual(review([item("a","s","192.0.2.0/26"),item("b","s","192.0.2.64/26")])["findings"], [])
    def test_cross_family(self):
        self.assertEqual(review([item("a","s","0.0.0.0/0"),item("b","s","::/0")])["findings"], [])
    def test_ipv6_single_address(self):
        self.assertEqual(review([item("a","s","2001:db8::1/128")])["allocations"][0]["total_addresses"],"1")
    def test_duplicate_ids(self):
        with self.assertRaises(ValueError):
            review([item("a","s","192.0.2.0/26"),item("a","s","192.0.2.64/26")])
    def test_invalid(self):
        for row in [item("a","s","192.0.2.2"),item("a","s","192.0.2.2/40"),item("a","","192.0.2.0/26")]:
            with self.subTest(row=row), self.assertRaises(ValueError):
                review([row])
if __name__=="__main__":
    unittest.main()
