# TDD Evidence: 001-declared-change-risk

<!-- Written by tdd_check.py. Do not edit by hand: use the script's subcommands. -->

## Summary

_Generated from the tables below on 2026-11-28T05:31:14Z._

| Obligation | Requirements | Status | Tests | Latest result |
|------------|--------------|--------|-------|---------------|
| VO-001 | FR-001 | verified | tests.integration.test_manifest | pass (#57) |
| VO-002 | FR-002, EC-10 | verified | tests.integration.test_modes | pass (#45) |
| VO-003 | FR-002, US2-AS5 | verified | tests.unit.test_align | pass (#41) |
| VO-004 | FR-004 | verified | tests.unit.test_validate | pass (#7) |
| VO-005 | FR-005 | verified | tests.unit.test_below_recommendation | pass (#22) |
| VO-006 | FR-007, US1-AS3, SC-002 | verified | tests.unit.test_confirmation | pass (#16) |
| VO-007 | FR-008, EC-03 | verified | tests.unit.test_confirmation | pass (#18) |
| VO-008 | FR-009, US1-AS4, SC-001, EC-01, EC-02 | verified | tests.integration.test_initial_assessment | pass (#30) |
| VO-009 | FR-011, US1-AS5 | verified | tests.unit.test_confirmation | pass (#20) |
| VO-010 | FR-010, US1-AS6, SC-010, EC-05 | verified | tests.unit.test_write | pass (#28) |
| VO-011 | FR-011, US1-AS7, EC-04 | verified | tests.unit.test_critical_review | pass (#26) |
| VO-012 | FR-011, US1-AS8, US5-AS3 | verified | tests.unit.test_below_recommendation | pass (#22) |
| VO-013 | FR-012, US2-AS9, US1-AS1 | verified | tests.integration.test_initial_assessment | pass (#32) |
| VO-014 | FR-012, US2-AS8 | verified | tests.unit.test_obligations | pass (#37) |
| VO-015 | FR-013, US2-AS1, US2-AS2, SC-003 | verified | tests.unit.test_obligations | pass (#35) |
| VO-016 | FR-014, FR-019, US2-AS3, SC-011 | verified | tests.unit.test_align | pass (#39) |
| VO-017 | FR-014, EC-08 | verified | tests.unit.test_align | pass (#39) |
| VO-018 | FR-014, FR-015, US2-AS4, SC-004 | verified | tests.integration.test_preservation | pass (#47) |
| VO-019 | FR-014, US2-AS6 | verified | tests.unit.test_write | pass (#43) |
| VO-020 | FR-014, US2-AS7 | verified | tests.unit.test_write | pass (#43) |
| VO-021 | FR-016, US3-AS2, SC-005, EC-06, EC-12 | verified | tests.unit.test_extract | pass (#4) |
| VO-022 | FR-016, US3-AS3 | verified | tests.unit.test_validate | pass (#7) |
| VO-023 | FR-017, US3-AS1 | verified | tests.contract.test_minimal_reader | pass (#51) |
| VO-024 | FR-016, EC-07 | verified | tests.unit.test_validate | pass (#9) |
| VO-025 | FR-022, EC-09 | verified | tests.unit.test_safety | pass (#11) |
| VO-026 | FR-018, US3-AS4, SC-006 | verified | tests.contract.test_consumer_examples | pass (#53) |
| VO-027 | FR-031, US6-AS4, SC-016 | verified | tests.contract.test_routing.Floors | pass (#87) |
| VO-028 | FR-033, US6-AS6, SC-015 | verified | tests.contract.test_routing.Routing | pass (#88) |
| VO-029 | FR-032, US6-AS5 | verified | tests.contract.test_routing, tests.contract.test_routing.Stale | pass (#89) |
| VO-030 | FR-028, US6-AS1 | verified | tests.unit.test_align | pass (#78) |
| VO-031 | FR-028, EC-13 | verified | tests.unit.test_pr_ref | pass (#76) |
| VO-032 | FR-029, FR-013, US6-AS2, SC-014, EC-15 | verified | tests.unit.test_review | pass (#80) |
| VO-033 | FR-030, US6-AS3, SC-014, EC-14 | verified | tests.unit.test_align | pass (#82) |
| VO-034 | FR-019, US4-AS2 | verified | tests.integration.test_integrated_tdd | pass (#61) |
| VO-035 | FR-020, US4-AS1, SC-007 | verified | tests.integration.test_standalone | pass (#90) |
| VO-036 | FR-034, US4-AS3 | verified | tests.unit.test_components | pass (#59) |
| VO-037 | FR-023, US5-AS2 | verified | tests.unit.test_criteria | pass (#13) |
| VO-038 | FR-024, US5-AS1 | verified | tests.integration.test_criteria_init | pass (#65) |
| VO-039 | FR-024, US5-AS5, SC-012 | verified | tests.integration.test_install_update | pass (#74) |
| VO-040 | FR-025, FR-027, US5-AS6, SC-013 | verified | tests.unit.test_criteria | pass (#70) |
| VO-041 | FR-026, US5-AS4, SC-012 | verified | tests.unit.test_validate | pass (#72) |
| VO-042 | FR-035 | verified | tests.contract.test_contract_example | pass (#94) |
| VO-043 | FR-002, EC-11 | verified | tests.unit.test_align | pass (#41) |
| VO-044 | FR-002, EC-16 | verified | tests.integration.test_modes | pass (#45) |

| Behaviour item | Scenario | Obligations | Status | Tests |
|----------------|----------|-------------|--------|-------|
| BI-001 | US1-AS1 | VO-013, MV-001 | verified | tests.integration.test_initial_assessment |
| BI-002 | US1-AS2 | exemption US1-AS2, MV-002 | manual (open) | - |
| BI-003 | US1-AS3 | VO-006 | verified | tests.unit.test_confirmation |
| BI-004 | US1-AS4 | VO-008 | verified | tests.integration.test_initial_assessment |
| BI-005 | US1-AS5 | VO-009 | verified | tests.unit.test_confirmation |
| BI-006 | US1-AS6 | VO-010, MV-007 | verified | tests.unit.test_write |
| BI-007 | US1-AS7 | VO-011, MV-005 | verified | tests.unit.test_critical_review |
| BI-008 | US1-AS8 | VO-012 | verified | tests.unit.test_below_recommendation |
| BI-009 | US2-AS1 | VO-015 | verified | tests.unit.test_obligations |
| BI-010 | US2-AS2 | VO-015 | verified | tests.unit.test_obligations |
| BI-011 | US2-AS3 | VO-016 | verified | tests.unit.test_align |
| BI-012 | US2-AS4 | VO-018 | verified | tests.integration.test_preservation |
| BI-013 | US2-AS5 | VO-003 | verified | tests.unit.test_align |
| BI-014 | US2-AS6 | VO-019, MV-003 | verified | tests.unit.test_write |
| BI-015 | US2-AS7 | VO-020 | verified | tests.unit.test_write |
| BI-016 | US2-AS8 | VO-014 | verified | tests.unit.test_obligations |
| BI-017 | US2-AS9 | VO-013 | verified | tests.integration.test_initial_assessment |
| BI-018 | US3-AS1 | VO-023 | verified | tests.contract.test_minimal_reader |
| BI-019 | US3-AS2 | VO-021 | verified | tests.unit.test_extract |
| BI-020 | US3-AS3 | VO-022 | verified | tests.unit.test_validate |
| BI-021 | US3-AS4 | VO-026 | verified | tests.contract.test_consumer_examples |
| BI-022 | US4-AS1 | VO-035 | verified | tests.integration.test_standalone |
| BI-023 | US4-AS2 | VO-034 | verified | tests.integration.test_integrated_tdd |
| BI-024 | US4-AS3 | VO-036 | verified | tests.unit.test_components |
| BI-025 | US4-AS4 | exemption US4-AS4 | exempt | - |
| BI-026 | US5-AS1 | VO-038 | verified | tests.integration.test_criteria_init |
| BI-027 | US5-AS2 | VO-037 | verified | tests.unit.test_criteria |
| BI-028 | US5-AS3 | VO-012 | verified | tests.unit.test_below_recommendation |
| BI-029 | US5-AS4 | VO-041 | verified | tests.unit.test_validate |
| BI-030 | US5-AS5 | VO-039 | verified | tests.integration.test_install_update |
| BI-031 | US5-AS6 | VO-040 | verified | tests.unit.test_criteria |
| BI-032 | US6-AS1 | VO-030 | verified | tests.unit.test_align |
| BI-033 | US6-AS2 | VO-032 | verified | tests.unit.test_review |
| BI-034 | US6-AS3 | VO-033 | verified | tests.unit.test_align |
| BI-035 | US6-AS4 | VO-027 | verified | tests.contract.test_routing.Floors |
| BI-036 | US6-AS5 | VO-029 | verified | tests.contract.test_routing, tests.contract.test_routing.Stale |
| BI-037 | US6-AS6 | VO-028 | verified | tests.contract.test_routing.Routing |
| BI-038 | - | VO-001, MV-006 | verified | tests.integration.test_manifest |
| BI-039 | - | VO-002 | verified | tests.integration.test_modes |
| BI-040 | - | VO-043 | verified | tests.unit.test_align |
| BI-041 | - | VO-044 | verified | tests.integration.test_modes |
| BI-042 | - | exemption FR-003, MV-001 | manual (open) | - |
| BI-043 | - | VO-004 | verified | tests.unit.test_validate |
| BI-044 | - | VO-005 | verified | tests.unit.test_below_recommendation |
| BI-045 | - | exemption FR-006, MV-002 | manual (open) | - |
| BI-046 | - | VO-007 | verified | tests.unit.test_confirmation |
| BI-047 | - | VO-017 | verified | tests.unit.test_align |
| BI-048 | - | VO-024 | verified | tests.unit.test_validate |
| BI-049 | - | exemption FR-021, MV-004 | manual (open) | - |
| BI-050 | - | VO-025 | verified | tests.unit.test_safety |
| BI-051 | - | VO-031 | verified | tests.unit.test_pr_ref |
| BI-052 | - | VO-042 | verified | tests.contract.test_contract_example |

Not verified by tests

- MV-001 manual: open
- MV-002 manual: open
- MV-003 manual: open
- MV-004 manual: open
- MV-005 manual: open
- MV-006 manual: open
- MV-007 manual: open

Counts: verified 44, deferred 0, manual checks 7 open

**Not verified**: FR-003 (exempt: see plan), FR-006 (exempt: see plan), US1-AS2 (exempt: see plan), FR-021 (exempt: see plan), US4-AS4 (exempt: see plan), BI-002 (manual (open)), BI-042 (manual (open)), BI-045 (manual (open)), BI-049 (manual (open)).

**Open decisions**: none. **Exceptions**: EX-01 no-meaningful-red on T045 for VO-018; EX-02 no-meaningful-red on T047 for VO-023; EX-03 no-meaningful-red on T055 for VO-034; EX-04 no-meaningful-red on T066 for VO-039; EX-05 no-meaningful-red on T078 for VO-042. **Expectation changes**: XC-01 on T048 for FR-017; XC-02 on T052 for FR-001; XC-03 on T063 for FR-025; XC-04 on T078 for FR-035.

**Item changes**: none.

**Pre-existing failures**: #1 all: no tests exist before this feature; Python 3.14 unittest exits 5 when it runs none; no tests exist yet, so unittest exits 5; no pre-existing failing tests.

## Baseline

| Seq | Command | Result | Pre-existing failures |
|-----|---------|--------|-----------------------|
| 1 | all | fail | no tests exist before this feature; Python 3.14 unittest exits 5 when it runs none; no tests exist yet, so unittest exits 5; no pre-existing failing tests |

## Test execution records

| Seq | Time | Task | Obligations | Phase | Command | Selector | Result | Valid | Classification | Files | Fingerprint | Note | Check |
|-----|------|------|-------------|-------|---------|----------|--------|-------|----------------|-------|-------------|------|-------|
| 1 | 2026-11-28T03:44:35Z | - | - | baseline | all | - | fail | yes | environment | - | - | no tests exist before this feature; Python 3.14 unittest exits 5 when it runs none; no tests exist yet, so unittest exits 5; no pre-existing failing tests | e72503 |
| 2 | 2026-11-28T03:50:44Z | - | - | checkpoint | all | - | fail | no | environment | - | - | phase 1 delivers no tests, so unittest exits 5 with none to run | d71916 |
| 3 | 2026-11-28T03:51:19Z | T007 | VO-021 | red | one | tests.unit.test_extract | fail | yes | assertion | tests/unit/test_extract.py | 910ec9 | expected: not_implemented | 23d016 |
| 4 | 2026-11-28T03:51:37Z | T008 | VO-021 | green | one | tests.unit.test_extract | pass | yes | - | tests/unit/test_extract.py | 910ec9 | - | 83bead |
| 5 | 2026-11-28T03:51:51Z | T009 | VO-004, VO-022 | red | one | tests.unit.test_validate | fail | yes | assertion | tests/unit/test_validate.py | 7c07e4 | expected: not_implemented | 2e3bdb |
| 6 | 2026-11-28T03:52:15Z | T010 | VO-004, VO-022 | green | one | tests.unit.test_validate | pass | yes | - | tests/unit/test_validate.py | 7c07e4 | - | be5e38 |
| 7 | 2026-11-28T03:52:18Z | T010 | VO-004, VO-022 | refactor | all | - | pass | yes | - | tests/unit/test_validate.py | 7c07e4 | - | 1945ce |
| 8 | 2026-11-28T03:52:36Z | T011 | VO-024 | red | one | tests.unit.test_validate | fail | yes | assertion | tests/unit/test_validate.py | 2a3158 | expected: summary_mismatch | 0f67b4 |
| 9 | 2026-11-28T03:52:38Z | T012 | VO-024 | green | one | tests.unit.test_validate | pass | yes | - | tests/unit/test_validate.py | 2a3158 | - | 9563c5 |
| 10 | 2026-11-28T03:53:00Z | T013 | VO-025 | red | one | tests.unit.test_safety | fail | yes | assertion | tests/unit/test_safety.py | cc5724 | expected: not_implemented | 4c4110 |
| 11 | 2026-11-28T03:53:01Z | T014 | VO-025 | green | one | tests.unit.test_safety | pass | yes | - | tests/unit/test_safety.py | cc5724 | - | fe608f |
| 12 | 2026-11-28T03:53:17Z | T015 | VO-037 | red | one | tests.unit.test_criteria | fail | yes | assertion | tests/unit/test_criteria.py | 07319f | expected: FAILED | b42b53 |
| 13 | 2026-11-28T03:53:30Z | T016 | VO-037 | green | one | tests.unit.test_criteria | pass | yes | - | tests/unit/test_criteria.py | 07319f | - | be9703 |
| 14 | 2026-11-28T03:53:35Z | - | - | checkpoint | all | - | pass | yes | - | - | - | - | 5f8391 |
| 15 | 2026-11-28T03:53:53Z | T017 | VO-006 | red | one | tests.unit.test_confirmation | fail | yes | assertion | tests/unit/test_confirmation.py | 39eb95 | expected: AssertionError | 4614e0 |
| 16 | 2026-11-28T03:53:55Z | T018 | VO-006 | green | one | tests.unit.test_confirmation | pass | yes | - | tests/unit/test_confirmation.py | 39eb95 | - | 40d89d |
| 17 | 2026-11-28T03:54:20Z | T019 | VO-007 | red | one | tests.unit.test_confirmation | fail | yes | assertion | tests/unit/test_confirmation.py | 3d667c | expected: agent_confirmer | af7379 |
| 18 | 2026-11-28T03:54:22Z | T020 | VO-007 | green | one | tests.unit.test_confirmation | pass | yes | - | tests/unit/test_confirmation.py | 3d667c | - | a55c1f |
| 19 | 2026-11-28T03:54:50Z | T021 | VO-009 | red | one | tests.unit.test_confirmation | fail | yes | assertion | tests/unit/test_confirmation.py | 3be092 | expected: accept_rationale | 3ba187 |
| 20 | 2026-11-28T03:54:53Z | T022 | VO-009 | green | one | tests.unit.test_confirmation | pass | yes | - | tests/unit/test_confirmation.py | 3be092 | - | 2289d9 |
| 21 | 2026-11-28T03:55:51Z | T023 | VO-005, VO-012 | red | one | tests.unit.test_below_recommendation | fail | yes | assertion | tests/unit/test_below_recommendation.py | 21dffc | expected: not_implemented | 278700 |
| 22 | 2026-11-28T03:55:53Z | T024 | VO-005, VO-012 | green | one | tests.unit.test_below_recommendation | pass | yes | - | tests/unit/test_below_recommendation.py | 21dffc | - | f61b0a |
| 23 | 2026-11-28T03:56:18Z | T025 | VO-011 | red | one | tests.unit.test_critical_review | fail | no | assertion | tests/unit/test_critical_review.py | 3bca35 | failed for a different reason; expected text was wrong: the first failing assertion is the exit code, so the diagnostic name was not in the output; behaviour was absent as intended | 8a64a9 |
| 24 | 2026-11-28T03:56:18Z | T026 | VO-011 | green | one | tests.unit.test_critical_review | pass | yes | - | - | - | - | 21eb40 |
| 25 | 2026-11-28T03:56:26Z | T025 | VO-011 | red | one | tests.unit.test_critical_review | fail | yes | assertion | tests/unit/test_critical_review.py | 3bca35 | expected: AssertionError: 1 != 0 | d2e685 |
| 26 | 2026-11-28T03:56:27Z | T026 | VO-011 | green | one | tests.unit.test_critical_review | pass | yes | - | tests/unit/test_critical_review.py | 3bca35 | - | 94d564 |
| 27 | 2026-11-28T03:57:07Z | T027 | VO-010 | red | one | tests.unit.test_write | fail | yes | assertion | tests/unit/test_write.py | 593bf2 | expected: AssertionError: 1 != 0 | e25fd0 |
| 28 | 2026-11-28T03:57:28Z | T028 | VO-010 | green | one | tests.unit.test_write | pass | yes | - | tests/unit/test_write.py | 593bf2 | - | 947306 |
| 29 | 2026-11-28T03:57:44Z | T029 | VO-008 | red | one | tests.integration.test_initial_assessment | fail | yes | assertion | tests/integration/test_initial_assessment.py | 4fcc3a | expected: AssertionError | 32b581 |
| 30 | 2026-11-28T03:57:46Z | T030 | VO-008 | green | one | tests.integration.test_initial_assessment | pass | yes | - | tests/integration/test_initial_assessment.py | 4fcc3a | - | 34ab77 |
| 31 | 2026-11-28T03:58:17Z | T031 | VO-013 | red | one | tests.integration.test_initial_assessment | fail | yes | assertion | tests/integration/test_initial_assessment.py | c12a90 | expected: AI recommendation (not a decision) | 3d784b |
| 32 | 2026-11-28T03:58:40Z | T032 | VO-013 | green | one | tests.integration.test_initial_assessment | pass | yes | - | tests/integration/test_initial_assessment.py | c12a90 | - | f8f6eb |
| 33 | 2026-11-28T03:59:41Z | - | - | checkpoint | all | - | pass | yes | - | - | - | - | 273db3 |
| 34 | 2026-11-28T03:59:58Z | T033 | VO-015 | red | one | tests.unit.test_obligations | fail | yes | assertion | tests/unit/test_obligations.py | e8f937 | expected: AssertionError: 1 != 0 | ffc5b0 |
| 35 | 2026-11-28T04:00:00Z | T034 | VO-015 | green | one | tests.unit.test_obligations | pass | yes | - | tests/unit/test_obligations.py | e8f937 | - | 141cea |
| 36 | 2026-11-28T04:00:24Z | T035 | VO-014 | red | one | tests.unit.test_obligations | fail | yes | assertion | tests/unit/test_obligations.py | e7c7bd | expected: AssertionError: 1 != 0 | a712a5 |
| 37 | 2026-11-28T04:00:26Z | T036 | VO-014 | green | one | tests.unit.test_obligations | pass | yes | - | tests/unit/test_obligations.py | e7c7bd | - | c2294a |
| 38 | 2026-11-28T04:00:52Z | T037 | VO-016, VO-017 | red | one | tests.unit.test_align | fail | yes | assertion | tests/unit/test_align.py | d95706 | expected: not_implemented | 1f7b40 |
| 39 | 2026-11-28T04:00:52Z | T038 | VO-016, VO-017 | green | one | tests.unit.test_align | pass | yes | - | tests/unit/test_align.py | d95706 | - | 8cd86e |
| 40 | 2026-11-28T04:01:11Z | T039 | VO-003, VO-043 | red | one | tests.unit.test_align | fail | yes | assertion | tests/unit/test_align.py | fc8d00 | expected: unavailable | 72a993 |
| 41 | 2026-11-28T04:01:12Z | T040 | VO-003, VO-043 | green | one | tests.unit.test_align | pass | yes | - | tests/unit/test_align.py | fc8d00 | - | 114059 |
| 42 | 2026-11-28T04:01:41Z | T041 | VO-019, VO-020 | red | one | tests.unit.test_write | fail | yes | assertion | tests/unit/test_write.py | 79851b | expected: AssertionError: 1 != 0 | b61d49 |
| 43 | 2026-11-28T04:01:46Z | T042 | VO-019, VO-020 | green | one | tests.unit.test_write | pass | yes | - | tests/unit/test_write.py | 79851b | - | 1bd601 |
| 44 | 2026-11-28T04:02:05Z | T043 | VO-002, VO-044 | red | one | tests.integration.test_modes | fail | yes | assertion | tests/integration/test_modes.py | 7998f1 | expected: not_applicable | e230f2 |
| 45 | 2026-11-28T04:02:07Z | T044 | VO-002, VO-044 | green | one | tests.integration.test_modes | pass | yes | - | tests/integration/test_modes.py | 7998f1 | - | 5f09cb |
| 46 | 2026-11-28T04:02:51Z | T045 | VO-018 | red | one | tests.integration.test_preservation | pass | no | - | tests/integration/test_preservation.py | 8fb0b6 | passed on first run: investigate | f22261 |
| 47 | 2026-11-28T04:03:07Z | T046 | VO-018 | green | one | tests.integration.test_preservation | pass | yes | - | - | - | - | a89e7c |
| 48 | 2026-11-28T04:03:28Z | - | - | checkpoint | all | - | pass | yes | - | - | - | - | 30105c |
| 49 | 2026-11-28T04:03:43Z | T047 | VO-023 | red | one | tests.contract.test_minimal_reader | fail | yes | assertion | tests/contract/test_minimal_reader.py | f03e42 | expected: AssertionError | 4ccda2 |
| 50 | 2026-11-28T04:03:56Z | T047 | VO-023 | red | one | tests.contract.test_minimal_reader | pass | no | - | tests/contract/test_minimal_reader.py | dfee89 | passed on first run: investigate | e35fcc |
| 51 | 2026-11-28T04:04:04Z | T048 | VO-023 | green | one | tests.contract.test_minimal_reader | pass | yes | - | tests/contract/test_minimal_reader.py | dfee89 | - | 8bde06 |
| 52 | 2026-11-28T04:04:24Z | T049 | VO-026 | red | one | tests.contract.test_consumer_examples | fail | yes | assertion | tests/contract/test_consumer_examples.py | fca2fc | expected: not_implemented | 875fe1 |
| 53 | 2026-11-28T04:04:26Z | T050 | VO-026 | green | one | tests.contract.test_consumer_examples | pass | yes | - | tests/contract/test_consumer_examples.py | fca2fc | - | 81f770 |
| 54 | 2026-11-28T04:04:51Z | - | - | checkpoint | all | - | pass | yes | - | - | - | - | cd5d7a |
| 55 | 2026-11-28T04:05:07Z | T051 | VO-001 | red | one | tests.integration.test_manifest | fail | yes | assertion | tests/integration/test_manifest.py | 98021d | expected: extension.yml | 010a74 |
| 56 | 2026-11-28T04:05:16Z | T052 | VO-001 | green | one | tests.integration.test_manifest | fail | no | assertion | tests/integration/test_manifest.py | 98021d | Spec Kit adds its own .specify-dev cache to a --dev install; the test's allowed list was wrong | 6776cf |
| 57 | 2026-11-28T04:05:28Z | T052 | VO-001 | green | one | tests.integration.test_manifest | pass | yes | - | tests/integration/test_manifest.py | af1100 | - | 06277a |
| 58 | 2026-11-28T04:05:41Z | T053 | VO-036 | red | one | tests.unit.test_components | fail | yes | assertion | tests/unit/test_components.py | 39211f | expected: AssertionError: 1 != 0 | 8a2c1b |
| 59 | 2026-11-28T04:05:42Z | T054 | VO-036 | green | one | tests.unit.test_components | pass | yes | - | tests/unit/test_components.py | 39211f | - | 030677 |
| 60 | 2026-11-28T04:05:55Z | T055 | VO-034 | red | one | tests.integration.test_integrated_tdd | pass | no | - | tests/integration/test_integrated_tdd.py | bf8d04 | passed on first run: investigate | c1a299 |
| 61 | 2026-11-28T04:05:58Z | T056 | VO-034 | green | one | tests.integration.test_integrated_tdd | pass | yes | - | tests/integration/test_integrated_tdd.py | bf8d04 | - | 78ca05 |
| 62 | 2026-11-28T04:06:14Z | T057 | VO-035 | red | one | tests.integration.test_standalone | fail | yes | assertion | tests/integration/test_standalone.py | 57cdef | expected: not_implemented | 481286 |
| 63 | 2026-11-28T04:06:39Z | T060 | VO-038 | red | one | tests.integration.test_criteria_init | fail | yes | assertion | tests/integration/test_criteria_init.py | e64b67 | expected: not_implemented | 6ecd29 |
| 64 | 2026-11-28T04:06:40Z | T061 | VO-038 | green | one | tests.integration.test_criteria_init | pass | yes | - | tests/integration/test_criteria_init.py | e64b67 | - | b89c3e |
| 65 | 2026-11-28T04:07:19Z | T061 | VO-038 | green | one | tests.integration.test_criteria_init | pass | yes | - | tests/integration/test_criteria_init.py | e64b67 | - | 49d577 |
| 66 | 2026-11-28T04:08:15Z | T062 | VO-040 | red | one | tests.unit.test_criteria | fail | yes | assertion | tests/unit/test_criteria.py | 959cea | expected: criteria_invalid_part | 35a5f1 |
| 67 | 2026-11-28T04:08:43Z | T063 | VO-040 | green | one | tests.unit.test_criteria | fail | no | defect | tests/unit/test_criteria.py | 959cea | old find_criteria and cmd_criteria_read definitions remained after the new ones and overrode them | 470924 |
| 68 | 2026-11-28T04:09:24Z | T063 | VO-040 | green | one | tests.unit.test_criteria | fail | no | defect | tests/unit/test_criteria.py | 959cea | a second stale cmd_criteria_read definition remained and overrode the new one | 28535b |
| 69 | 2026-11-28T04:10:01Z | T063 | VO-040 | green | one | tests.unit.test_criteria | fail | no | assertion | tests/unit/test_criteria.py | 959cea | test mistake: the hostile criteria set a minimum of Elevated for the draft's factor, but the draft recorded none, which write correctly refuses | 9d9ed0 |
| 70 | 2026-11-28T04:10:41Z | T063 | VO-040 | green | one | tests.unit.test_criteria | pass | yes | - | tests/unit/test_criteria.py | 4f8e30 | - | c46d31 |
| 71 | 2026-11-28T04:11:05Z | T064 | VO-041 | red | one | tests.unit.test_validate | fail | yes | assertion | tests/unit/test_validate.py | 6e5091 | expected: criteria_version | 84a686 |
| 72 | 2026-11-28T04:11:08Z | T065 | VO-041 | green | one | tests.unit.test_validate | pass | yes | - | tests/unit/test_validate.py | 6e5091 | - | 67558f |
| 73 | 2026-11-28T04:11:45Z | T066 | VO-039 | red | one | tests.integration.test_install_update | pass | no | - | tests/integration/test_install_update.py | c58dd7 | passed on first run: investigate | f4f611 |
| 74 | 2026-11-28T04:11:53Z | T067 | VO-039 | green | one | tests.integration.test_install_update | pass | yes | - | tests/integration/test_install_update.py | c58dd7 | - | 455aa6 |
| 75 | 2026-11-28T04:12:14Z | T068 | VO-031 | red | one | tests.unit.test_pr_ref | fail | yes | assertion | tests/unit/test_pr_ref.py | 0736b8 | expected: not_implemented | 370da6 |
| 76 | 2026-11-28T04:12:16Z | T069 | VO-031 | green | one | tests.unit.test_pr_ref | pass | yes | - | tests/unit/test_pr_ref.py | 0736b8 | - | 92b8e7 |
| 77 | 2026-11-28T04:12:35Z | T070 | VO-030 | red | one | tests.unit.test_align | fail | yes | assertion | tests/unit/test_align.py | 60a535 | expected: pr_references | d70c24 |
| 78 | 2026-11-28T04:12:36Z | T071 | VO-030 | green | one | tests.unit.test_align | pass | yes | - | tests/unit/test_align.py | 60a535 | - | b7db7d |
| 79 | 2026-11-28T04:12:55Z | T072 | VO-032 | red | one | tests.unit.test_review | fail | yes | assertion | tests/unit/test_review.py | 7c778a | expected: unknown_role | 8e0b7c |
| 80 | 2026-11-28T04:12:56Z | T073 | VO-032 | green | one | tests.unit.test_review | pass | yes | - | tests/unit/test_review.py | 7c778a | - | 66c619 |
| 81 | 2026-11-28T04:13:28Z | T074 | VO-033 | red | one | tests.unit.test_align | fail | yes | assertion | tests/unit/test_align.py | 14768f | expected: obligation_scope | b57817 |
| 82 | 2026-11-28T04:13:30Z | T075 | VO-033 | green | one | tests.unit.test_align | pass | yes | - | tests/unit/test_align.py | 14768f | - | 7750da |
| 83 | 2026-11-28T04:14:43Z | T076 | VO-029 | red | one | tests.contract.test_routing | fail | no | assertion | tests/contract/test_routing.py | 10e4c5 | failed for a different reason; the expected failure text given did not match any assertion message; rerun per obligation with the text each one produces | b36dea |
| 84 | 2026-11-28T04:14:55Z | T076 | VO-027 | red | one | tests.contract.test_routing.Floors | fail | yes | assertion | tests/contract/test_routing.py | 10e4c5 | expected: ('Critical', 'Normal', 'Normal') != ('Critical', 'Critical', 'Critical') | e65e5e |
| 85 | 2026-11-28T04:14:56Z | T076 | VO-028 | red | one | tests.contract.test_routing.Routing | fail | yes | assertion | tests/contract/test_routing.py | 10e4c5 | expected: 'triage' != None | 7c9a72 |
| 86 | 2026-11-28T04:14:57Z | T076 | VO-029 | red | one | tests.contract.test_routing.Stale | fail | yes | assertion | tests/contract/test_routing.py | 10e4c5 | expected: KeyError: 'possibly_stale' | dae048 |
| 87 | 2026-11-28T04:15:38Z | T077 | VO-027 | green | one | tests.contract.test_routing.Floors | pass | yes | - | tests/contract/test_routing.py | 10e4c5 | - | f305fc |
| 88 | 2026-11-28T04:15:39Z | T077 | VO-028 | green | one | tests.contract.test_routing.Routing | pass | yes | - | tests/contract/test_routing.py | 10e4c5 | - | bb8d50 |
| 89 | 2026-11-28T04:15:40Z | T077 | VO-029 | green | one | tests.contract.test_routing.Stale | pass | yes | - | tests/contract/test_routing.py | 10e4c5 | - | c1c758 |
| 90 | 2026-11-28T04:16:26Z | T058 | VO-035 | green | one | tests.integration.test_standalone | pass | yes | - | tests/integration/test_standalone.py | 57cdef | - | b4f8b6 |
| 91 | 2026-11-28T04:16:42Z | T078 | VO-042 | red | one | tests.contract.test_contract_example | pass | no | - | tests/contract/test_contract_example.py | 89ed92 | passed on first run: investigate | 8bf185 |
| 92 | 2026-11-28T04:16:46Z | T079 | VO-042 | green | one | tests.contract.test_contract_example | pass | yes | - | tests/contract/test_contract_example.py | 89ed92 | - | f6f69f |
| 93 | 2026-11-28T04:17:58Z | - | - | checkpoint | all | - | pass | yes | - | - | - | - | 83f3c6 |
| 94 | 2026-11-28T04:18:36Z | T079 | VO-042 | green | one | tests.contract.test_contract_example | pass | yes | - | tests/contract/test_contract_example.py | 9e96b2 | - | 087946 |
| 95 | 2026-11-28T04:20:31Z | - | - | checkpoint | all | - | pass | yes | - | - | - | - | 4e944b |
| 96 | 2026-11-28T04:37:05Z | - | - | checkpoint | all | - | pass | yes | - | - | - | - | 149638 |
| 97 | 2026-11-28T04:46:37Z | - | - | checkpoint | all | - | pass | yes | - | - | - | - | 43ac7a |
| 98 | 2026-11-28T05:15:44Z | - | - | checkpoint | one | tests.unit.test_performance | fail | no | defect | - | - | command scope is not broad; failing-first run for SonarQube S8786 follow-up: five large-input cases exceed 10 s because of quadratic regular expressions and list lookups | f57bd2 |
| 99 | 2026-11-28T05:16:58Z | - | - | checkpoint | one | tests.unit.test_performance | pass | no | - | - | - | command scope is not broad | 33eb27 |
| 100 | 2026-11-28T05:17:41Z | - | - | checkpoint | all | - | pass | yes | - | - | - | - | 4fd348 |
| 101 | 2026-11-28T05:31:14Z | - | - | checkpoint | all | - | pass | yes | - | - | - | behaviour-preserving lint fixes and lint/git hook configuration | cd1ee7 |

## Exceptions

| ID | Time | Task | Obligations | Kind | Rationale | Alternative verification | Needs approval | Approved by |
|----|------|------|-------------|------|-----------|--------------------------|----------------|-------------|
| EX-01 | 2026-11-28T04:02:55Z | T045 | VO-018 | no-meaningful-red | The test passed on its first run (record 46): write already replaces only the risk section, which was needed to make the earlier VO-005, VO-010 and VO-012 tests pass, so no failing run can be shown without breaking working code | The test compares every project file byte for byte after each of write, validate, align and a re-check write, and records its passing run on the behaviour task | no | - |
| EX-02 | 2026-11-28T04:04:03Z | T047 | VO-023 | no-meaningful-red | The corrected test passes on first run (record 50): saving and reading the documented block already behaves as the contract says. Record 49 failed only because of a mistake in the test, so it does not show the behaviour was ever absent | A contract test with its own reader built from the contract compares status and class with validate on each saved assessment, and records a passing run on T048 | no | - |
| EX-03 | 2026-11-28T04:05:58Z | T055 | VO-034 | no-meaningful-red | The test passes on first run (record 60): align already scans the whole text of plan.md and tasks.md for whole identifiers (built for VO-016), which covers Verification Plan rows and task labels, and nothing writes any file but spec.md | The test places obligation IDs in a Verification Plan row, a task line and Integrated TDD's own files, checks which are recognised, and compares every file byte for byte; its passing run is recorded on T056 | no | - |
| EX-04 | 2026-11-28T04:11:51Z | T066 | VO-039 | no-meaningful-red | The test passes on first run (record 73): the manifest installs nothing under .specify/memory and only criteria init (VO-038) creates the file, exclusively, so reinstall, update and removal already leave it alone | An end-to-end test with the real Spec Kit CLI installs, edits the file, force-reinstalls, removes and reinstalls, comparing bytes each time; its passing run is recorded on T067 | no | - |
| EX-05 | 2026-11-28T04:16:45Z | T078 | VO-042 | no-meaningful-red | The test passes on first run (record 91): every field of the contract's example was already implemented and validated by the earlier obligations (obligation scope by VO-033, required review by VO-032, components by VO-036, criteria version by VO-041) | The test reads the example from the contract file itself, validates it with no errors, checks each field the requirement names and evaluates a pull request against it; its passing run is recorded on T079 | no | - |

## Expectation changes

| ID | Time | Task | Files | Requirements | Justification | Alters behaviour | Approved by | New fingerprint |
|----|------|------|-------|--------------|---------------|------------------|-------------|-----------------|
| XC-01 | 2026-11-28T04:04:03Z | T048 | tests/contract/test_minimal_reader.py | FR-017 | Record 49 is not a genuine Red step: the test's minimal reader had doubled backslashes in its patterns and found no block. Only those escapes were corrected; no assertion changed. The corrected test passes (record 50) | no | - | dfee89 |
| XC-02 | 2026-11-28T04:05:27Z | T052 | tests/integration/test_manifest.py | FR-001 | The leak check did not allow .specify-dev, which the Spec Kit CLI itself creates for --dev installs. The check on this repository's own files is unchanged | no | - | af1100 |
| XC-03 | 2026-11-28T04:10:40Z | T063 | tests/unit/test_criteria.py | FR-025 | The drafts in the safety-rules test now record the factor minimum that its own criteria file sets, as FR-011a and the contract require. No assertion changed | no | - | 4f8e30 |
| XC-04 | 2026-11-28T04:18:36Z | T078 | tests/contract/test_contract_example.py | FR-035 | The earlier assertion filtered out a criteria_unreadable warning that validate does not emit for a project with no criteria file, and its comment said otherwise. It now asserts that there are no diagnostics at all, which is stricter | no | - | 9e96b2 |

## Decisions

| ID | Opened | Question | Tasks | Status | Answer | Decided by | Resolved |
|----|--------|----------|-------|--------|--------|------------|----------|

## Behaviour items at baseline

| Item | Verified by | Fingerprint | Seq |
|------|-------------|-------------|-----|
| BI-001 | VO-013, MV-001 | 35fbb3 | 1 |
| BI-002 | exemption US1-AS2, MV-002 | 64e2f7 | 1 |
| BI-003 | VO-006 | 607ac4 | 1 |
| BI-004 | VO-008 | 3904c3 | 1 |
| BI-005 | VO-009 | 7cf7b4 | 1 |
| BI-006 | VO-010, MV-007 | 788d7b | 1 |
| BI-007 | VO-011, MV-005 | 781a0d | 1 |
| BI-008 | VO-012 | d4ae19 | 1 |
| BI-009 | VO-015 | b19e29 | 1 |
| BI-010 | VO-015 | 41856b | 1 |
| BI-011 | VO-016 | 6e180c | 1 |
| BI-012 | VO-018 | c436c1 | 1 |
| BI-013 | VO-003 | 6a4602 | 1 |
| BI-014 | VO-019, MV-003 | 4cbdbc | 1 |
| BI-015 | VO-020 | 21d1cf | 1 |
| BI-016 | VO-014 | f67039 | 1 |
| BI-017 | VO-013 | 0466b4 | 1 |
| BI-018 | VO-023 | d0a975 | 1 |
| BI-019 | VO-021 | e40347 | 1 |
| BI-020 | VO-022 | b88bdd | 1 |
| BI-021 | VO-026 | 7934fe | 1 |
| BI-022 | VO-035 | 4a3506 | 1 |
| BI-023 | VO-034 | 7ba1fa | 1 |
| BI-024 | VO-036 | 65aba3 | 1 |
| BI-025 | exemption US4-AS4 | e1db07 | 1 |
| BI-026 | VO-038 | 09277e | 1 |
| BI-027 | VO-037 | ee2bf9 | 1 |
| BI-028 | VO-012 | 43d573 | 1 |
| BI-029 | VO-041 | 60944e | 1 |
| BI-030 | VO-039 | e668c2 | 1 |
| BI-031 | VO-040 | 4eda1a | 1 |
| BI-032 | VO-030 | c784e8 | 1 |
| BI-033 | VO-032 | 8c830a | 1 |
| BI-034 | VO-033 | c39e57 | 1 |
| BI-035 | VO-027 | a61207 | 1 |
| BI-036 | VO-029 | 90e7d4 | 1 |
| BI-037 | VO-028 | 3c4fe2 | 1 |
| BI-038 | VO-001, MV-006 | aae765 | 1 |
| BI-039 | VO-002 | f404bc | 1 |
| BI-040 | VO-043 | a27317 | 1 |
| BI-041 | VO-044 | b9582a | 1 |
| BI-042 | exemption FR-003, MV-001 | 48bcba | 1 |
| BI-043 | VO-004 | 6644a4 | 1 |
| BI-044 | VO-005 | a9fea9 | 1 |
| BI-045 | exemption FR-006, MV-002 | de99d9 | 1 |
| BI-046 | VO-007 | 4f1bd2 | 1 |
| BI-047 | VO-017 | bc0b7c | 1 |
| BI-048 | VO-024 | 181e35 | 1 |
| BI-049 | exemption FR-021, MV-004 | 7f5346 | 1 |
| BI-050 | VO-025 | f71c84 | 1 |
| BI-051 | VO-031 | c75819 | 1 |
| BI-052 | VO-042 | 6c94da | 1 |

## Behaviour item changes

| ID | Time | Item | Requirements | Justification | Alters behaviour | Approved by | New fingerprint |
|----|------|------|--------------|---------------|------------------|-------------|-----------------|
