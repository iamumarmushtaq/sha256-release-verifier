import hashlib
import os
import tempfile
import unittest

import sha256_release_verifier


class HashveilTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = self.tmp.name
        self.path = os.path.join(self.dir, "a.txt")
        with open(self.path, "wb") as fh:
            fh.write(b"hello\n")
        self.digest = hashlib.sha256(b"hello\n").hexdigest()

    def tearDown(self):
        self.tmp.cleanup()

    def test_sha256_file(self):
        self.assertEqual(sha256_release_verifier.sha256_file(self.path), self.digest)

    def test_parse_gnu_and_bsd(self):
        text = f"{self.digest}  a.txt\nSHA256 (b.bin) = {'0' * 64}\n# comment\n"
        self.assertEqual(sha256_release_verifier.parse_checksums(text), [("a.txt", self.digest), ("b.bin", "0" * 64)])

    def test_parse_rejects_garbage(self):
        with self.assertRaises(ValueError):
            sha256_release_verifier.parse_checksums("not a checksum line")

    def test_check_sumsfile_statuses(self):
        sums = os.path.join(self.dir, "SHA256SUMS")
        with open(sums, "w") as fh:
            fh.write(f"{self.digest}  a.txt\n{'f' * 64}  a.txt\n{'0' * 64}  gone.txt\n")
        statuses = [r["status"] for r in sha256_release_verifier.check_sumsfile(sums)]
        self.assertEqual(statuses, ["OK", "MISMATCH", "MISSING"])

    def test_main_exit_codes(self):
        self.assertEqual(sha256_release_verifier.main(["verify", self.path, "--sha256", self.digest]), 0)
        self.assertEqual(sha256_release_verifier.main(["verify", self.path, "--sha256", "a" * 64]), 1)


if __name__ == "__main__":
    unittest.main()
