# busdays 1.0.0 certification report

This report describes the current release candidate. PyPI 0.2.0 is the upgrade
baseline. Earlier release preparation is not used as a substitute for this
candidate's checks.

## Scorecard

| Item | Status | Evidence |
| --- | --- | --- |
| 1 | Pending final verification | Eleven exports, parameters and defaults retained. The change log and upgrade guide describe behavior changes. |
| 2 | Pending final verification | The public export and documentation contracts pin the published names. |
| 3 | Pending final verification | Tests execute public doctests and the README and GUIDE examples. |
| 4 | Pending final verification | Strict source, test and script type checks; typed wheel. |
| 5 | Pending final verification | Error families and bounded messages are described in the guide. |
| 6 | Pending final verification | Tests cover calendars, wrappers, date and mask normalization, conventions, CLI and errors. |
| 7 | Verified | Seven live reference files fetched and hash-checked on 2026-12-10; test vectors and oracle runs are checked below. |
| 8 | Pending | Installed consumers, real CLI and live upgrade from PyPI 0.2.0. |
| 9 | Pending final verification | Deterministic parser, adversarial and calendar properties. |
| 10 | Pending | Full suite on every installed supported Windows CPython build. |
| 11 | Pending | Documentation validation and distribution rendering. |
| 12 | Pending final verification | Dated 1.0.0 change log. |
| 13 | Pending final verification | Stable classifiers, MIT license, URLs and no runtime dependencies. |
| 14 | Pending | Wheel and source archive inspection. |
| 15 | Pending | Separate zero exits for the four gates. |
| 16 | Pending | Independent review of the completed scorecard. |
| 17 | Pending | Review, merge and publication by the maintainer. |
| 18 | Pending | Exact candidate mutation replays with named detecting contracts. |
| 19 | Pending | Five independent QA lenses with rechecks for every reported finding. |

## Reference evidence

The upstream manifest contains the fetch dates, official URLs, licensing and
hashes for four NumPy manuals, two QuantLib source files and the GOV.UK holiday
dataset. The repository and archives contain no copies of that material. The
tests extract published examples, compare with installed NumPy, exercise the three
UK holiday calendars and use a separately implemented day-by-day reference for
the remaining conventions. Handwritten expected values are labelled separately.
