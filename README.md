# sha256-release-verifier

[![CI](https://github.com/iamumarmushtaq/sha256-release-verifier/actions/workflows/ci.yml/badge.svg)](https://github.com/iamumarmushtaq/sha256-release-verifier/actions/workflows/ci.yml) [![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/iamumarmushtaq/sha256-release-verifier/badge)](https://scorecard.dev/viewer/?uri=github.com/iamumarmushtaq/sha256-release-verifier) ![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white) ![Dependencies: none](https://img.shields.io/badge/dependencies-none-brightgreen) [![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

**Verify local files against SHA-256 digests and checksum files.**

A tiny, dependency-free integrity checker. Point it at a `SHA256SUMS` file (GNU or BSD format) or a single expected digest and it tells you which files are OK, tampered or missing. Uses constant-time comparison and exits non-zero on any problem, so it drops straight into CI or a release script.

## Run

No install and no third-party packages. Python 3.10 or newer:

```bash
python3 sha256_release_verifier.py check examples/SHA256SUMS
```

More ways to use it:

```bash
python3 sha256_release_verifier.py hash dist/*.tar.gz            # print digests in sha256sum format
python3 sha256_release_verifier.py verify app.bin --sha256 <hex>  # check one file
python3 sha256_release_verifier.py check SHA256SUMS --json        # check every entry, JSON output
```

Or install it as a command with `pip install git+https://github.com/iamumarmushtaq/sha256-release-verifier` and run `sha256-release-verifier`.

## Sample output

```console
$ python3 sha256_release_verifier.py check examples/SHA256SUMS
OK        notes.txt
MISMATCH  app.bin

1/2 files verified
```

## Exit codes

| Code | Meaning |
| :--- | :--- |
| `0` | Nothing to report |
| `1` | Findings were reported |
| `2` | Bad input or usage error |

## Tests

```bash
python3 -m unittest discover -s tests -v
```

CI runs the tests on Python 3.10 to 3.13, and an OpenSSF Scorecard workflow checks the repo's supply-chain hygiene every week.

## How this was made

The initial scaffold was written with AI assistance. I reviewed the code, ran the tests and checked the sample output above by hand before publishing.

## License

[MIT](LICENSE) © 2026 Umar Mushtaq
