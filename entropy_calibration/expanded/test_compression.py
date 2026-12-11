"""Regression tests for the standard-library compression controls."""
import gzip
import json
import lzma
from pathlib import Path
import tempfile
import unittest

from run_compression import HERE, compress, encode, evaluate, summarize


class CompressionTest(unittest.TestCase):
    def test_packing_and_round_trip(self):
        text = "aaaaaaaaababababbbbbbbbb"
        self.assertEqual(encode(text, "packed"), bytes([0, 85, 255]))
        self.assertEqual(encode(text, "ascii"), text.encode())
        with self.assertRaises(ValueError):
            encode("ab", "packed")
        for rep in ("packed", "ascii"):
            data = encode(text, rep)
            for name, decoder in (("gzip", gzip.decompress), ("xz", lzma.decompress)):
                self.assertEqual(decoder(compress(data, name)), data)

    def test_frozen_block_and_cache(self):
        protocol = json.loads((HERE/"runs/synthetic/protocol.json").read_text())
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            job = ("iid_fair", 1, protocol, out)
            rows = evaluate(job)
            self.assertEqual(rows, evaluate(job))
            self.assertEqual(len(rows), 20)
            # The original checkpoint hashes the ASCII text with its final newline.
            for row in rows[:4]:
                self.assertEqual(row["block_sha256"],
                    "d993be7fafc7226d4214a15211f964c71cefe3968e98aa47033f106c82ad655a")
                self.assertEqual(row["fixed_a_support"], 24819)
                self.assertEqual(row["estimate"], 8*row["compressed_bytes"]/50000)
            self.assertGreater(rows[0]["estimate"], 1)
            with self.assertRaisesRegex(ValueError, "grid"):
                summarize(rows[:-1], [job], out, out)
            cp = out/"checkpoints/iid_fair-001-50000.json"
            cp.parent.mkdir()
            cp.write_text(json.dumps({"block_sha256": ["", "", "bad"]}))
            with self.assertRaisesRegex(ValueError, "hash mismatch"):
                summarize(rows, [job], out, out)


if __name__ == "__main__":
    unittest.main()
