# busdays 1.0.0 certification report

Reviewed source: `7c772e56a8f03c07962049aa554823fa184682ed`. The report is excluded from both distributions.

## Final scorecard

| Item | Verdict | Evidence |
| --- | --- | --- |
| 1 | PASS | Eleven exports and thirteen Calendar members and signatures match 0.2.0; behavior changes are documented in the changelog. |
| 2 | PASS | Exact exports verified. All examples import only public names. |
| 3 | PASS | 25 public doctests, four README/GUIDE Python blocks and nine real CLI examples ran. |
| 4 | PASS | Strict source and source/test/script typing pass; py.typed is in the wheel. |
| 5 | PASS | Typed, bounded messages preserve ValueError/OverflowError and do not echo dates or arbitrary years. |
| 6 | PASS | Contracts cover public calendar identity, eight adjustment conventions, boundaries, mask/iterable protocols, pickle, diagnostics and CLI. Full suite: 825 tests. |
| 7 | PASS | All seven official references re-fetched and hash-checked. Independent civil-date, NumPy, QuantLib and GOV.UK holiday checks passed. |
| 8 | PASS | Clean wheel and real installed 0.2.0-to-1.0.0 upgrade worked in external environments with both CLI entrypoints and a 0.2.0 pickle. |
| 9 | PASS | 17,000 seeded cases plus robust input and CLI checks; time roughly doubled at each doubling from 131,072 to 1,048,576 characters. |
| 10 | PASS | 825 tests on each of seven native Windows interpreters, 5,775 total, no skips. Every run used the installed wheel and real 0.2.0 upgrade. |
| 11 | PASS | Strict Twine exit 0 for both hash-verified artifacts; README guide links, executable examples and comparison reviewed. |
| 12 | PASS | Dated 1.0.0 changelog with documented contract changes. |
| 13 | PASS | Version 1.0.0, Production/Stable, Python 3.10 through 3.14, MIT, project URLs, keywords, zero runtime dependencies. |
| 14 | PASS | 17 wheel RECORD entries and 20 sdist files verified, including 19 exact Git blobs and generated PKG-INFO. License and typing marker present; no scratch or downloaded bodies. |
| 15 | PASS | Ruff format, Ruff lint, strict source typing and pytest exited 0 separately. Strict test/script typing also passed. All eleven Python source modules meet the 200-line limit. |
| 16 | PASS | A separate reviewer checked the API, source limits, archives, real upgrade and all seven matrix logs; ran 3,360 independent offsets, 160 pickle round trips, eight oversized month/year controls and a real redacted CLI subprocess; verified the 26 named mutation failures and approved items 1–16 and 18–19. |
| 17 | Release route | [PR #3](https://github.com/JaviLianes8/busdays/pull/3) from release/1.0.0; guard, squash merge and queue tracked by the release record. |
| 18 | PASS | All 26 author mutations triggered their named assertions; baseline and restoration passed 32 tests each. |
| 19 | PASS | A through E executed independently on this same revision. |

## Windows interpreter matrix

| CPython | Passed | Skipped |
| --- | ---: | ---: |
| 3.10.19 | 825 | 0 |
| 3.11.9 | 825 | 0 |
| 3.12.12 | 825 | 0 |
| 3.13.2 | 825 | 0 |
| 3.13.17 | 825 | 0 |
| 3.14.2 | 825 | 0 |
| 3.14.2 free-threaded | 825 | 0 |

## Independent checks

| Lens | Verdict | Evidence |
| --- | --- | --- |
| A | PASS | API stability, 25 public doctests, four documented Python blocks and nine native CLI examples; all 11 modules at or below 200 lines. |
| B | PASS | Seven live reference hashes; 11,590 civil-oracle, 1,700 NumPy, 1,518 official holiday and 1,701 dense-calendar offset comparisons. |
| C | PASS | 17,000 independent input cases, 517 offset/overflow controls, privacy and iterable regressions, CLI and pipe checks, and near-linear input scaling. |
| D | PASS | Archive integrity, real clean and upgrade installs, both launchers, prior pickle, twelve closed-pipe probes, sixteen extra offset/roll CLI checks and seven native matrix logs independently audited. |
| E | PASS | 23 of 23 blind mutations were caught by named assertions; 215 tests before and after without skips. |

## Distribution hashes

- Wheel: `3770bbb5f73f165d749717f91bb338781df266d415c42bc62066a545d44b5c58`.
- Sdist: `5f29c2864adc3177aa5fb47b38eff0958f7a677508648a0e9351bbbc82e2979e`.
- PyPI 0.2.0 wheel used for the upgrade: `f72e9aa8d46ea8d633c821e96eba1919faee6f8c7ae63ab6de7b0fb25ad05d2c`.
- The two independent builds matched all extracted members: 17 wheel files and 20 sdist files.

## Build and contract evidence

Reviewed source and artifacts: 7c772e56a8f03c07962049aa554823fa184682ed.

CPython 3.13.17 source suite: 825 passed in 31.38s, with no skips.
Format, lint, source mypy, source/test/script mypy and pytest each exited zero.
The suite includes installed consumers, both real CLI entry points and closed pipes.
The in-place upgrade fetched the PyPI 0.2.0 wheel without a cache, installed it,
exercised the public API and an old calendar pickle, upgraded to the built 1.0.0
wheel and repeated the same consumer checks.

The wheel had 17 verified RECORD entries; the source archive had 20 regular files.
The archives contained the license, typed library, CLI entry point and consumer
documentation as appropriate, with no upstream copies, tests or scratch artifacts.
Seven live official references were re-fetched on 2026-12-10 and verified against
the manifest. The test corpus includes NumPy, QuantLib and the GOV.UK holiday
dataset plus independent, labelled calendar expectations.

## Deliberate mutations (item 18)

Each change was applied and restored separately. The selected contracts passed
before and after the replay; all 26 changes triggered a failing contract.

| ID | Deliberate bug | Contract that failed |
| --- | --- | --- |
| M01 | consult subclass ordinal hook | `tests/test_input_contract.py::test_native_date_fields_are_used_in_all_calendar_roles` |
| M02 | return the date subclass for a zero offset | `tests/test_input_contract.py::test_zero_offset_returns_an_ordinary_date_without_changing_its_value` |
| M03 | iterate a text mask subclass | `tests/test_input_contract.py::test_bit_mask_uses_the_string_contents_not_its_iteration` |
| M04 | consume all weekmask flags | `tests/test_input_contract.py::test_a_flag_iterable_is_rejected_as_soon_as_an_eighth_item_exists` |
| M05 | serialize base calendar using private slots | `tests/test_input_contract.py::test_public_constructor_round_trips_every_pickle_protocol[0]` |
| M06 | allow reinitialization of hashable value | `tests/test_input_contract.py::test_initialization_cannot_change_an_existing_calendar_hash` |
| M07 | skip flushing help and version output | `tests/test_input_contract.py::test_closed_output_returns_one_for_all_success_paths[args0]` |
| M08 | read stdin using host code page | `tests/test_input_contract.py::test_stdin_holiday_records_are_utf8_even_with_legacy_text_wrapper` |
| M09 | read the entire holiday stream | `tests/test_input_contract.py::test_holiday_input_is_processed_by_record` |
| M10 | ask arbitrary input for its apparent class | `tests/test_input_contract.py::test_nominal_inputs_do_not_consult_an_unrelated_object_class` |
| M11 | discard all working-day holidays | `tests/test_busdays.py::test_is_business_day_rejects_a_holiday` |
| M12 | include right endpoint in count | `tests/test_busdays.py::test_between_counts_the_half_open_interval` |
| M13 | break nearest ties backward | `tests/test_roll.py::test_nearest_breaks_ties_forward` |
| M14 | replace a next-day search with a previous-day search | `tests/test_busdays.py::test_next_business_day_skips_the_weekend` |
| M15 | accept month in a later year | `tests/test_calendar.py::test_first_business_day_never_returns_the_same_month_in_a_later_year` |
| M16 | adjust a convention that must fail | `tests/test_roll.py::test_raise_rejects_a_non_business_day` |
| M17 | shift weekday indexing | `tests/test_input_contract.py::test_native_date_fields_are_used_in_all_calendar_roles` |
| M18 | report a successful exit on a closed day | `tests/test_cli.py::test_not_a_business_day_exits_1` |
| M19 | echo rejected civil date | `tests/test_bounded_diagnostics.py::test_rejected_nonbusiness_date_does_not_appear_in_error` |
| M20 | echo invalid year | `tests/test_bounded_diagnostics.py::test_invalid_month_year_diagnostics_do_not_repeat_input[first_business_day]` |
| M21 | echo closed request month | `tests/test_bounded_diagnostics.py::test_closed_month_errors_do_not_repeat_the_request[first_business_day]` |
| M22 | ask a weekend iterable for its class | `tests/test_bounded_diagnostics.py::test_weekend_iterables_only_need_the_iteration_protocol` |
| M23 | ask a holiday iterable for its class | `tests/test_bounded_diagnostics.py::test_holiday_iterables_only_need_the_iteration_protocol` |
| M24 | include the starting day in the forward offset | `tests/test_busdays.py::test_add_steps_over_the_weekend` |
| M25 | skip the requested initial adjustment | `tests/test_roll.py::test_offset_with_a_roll_rolls_first_then_counts` |
| M26 | misclassify oversized years and months | `tests/test_bounded_diagnostics.py::test_huge_month_components_raise_overflow_without_echo` |
