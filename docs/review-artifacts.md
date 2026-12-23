# Review artifacts

Per the organic-architecture-verification method, these are the pieces to review before trusting the tracker.

## Hard constraints and security invariants

| # | Invariant | Enforced by |
|---|---|---|
| 1 | The tools never touch the network, never buy, register or book anything. | `test_no_network_or_process_imports` scans every source file. |
| 2 | A milestone cannot become `scheduled` without a date and a quoted approval from Ymairis. | `apply_update`, `test_scheduled_requires_quote_and_date` |
| 3 | No illegal status jump (for example `not-started -> passed`). | `can_transition`, `test_every_illegal_transition_is_rejected` |
| 4 | Hard prerequisites (AAISM, SC-100) block `scheduled` and `passed`. | `prereqs_met`, `test_aaism_blocked_until_full_cissp` |
| 5 | Associate or exam-only results never count as a full credential, so they cannot unlock AAISM. | `test_associate_cissp_does_not_unlock_aaism` |
| 6 | Repeating an update is idempotent (no duplicate history). | `test_repeat_update_is_idempotent` |
| 7 | State file writes are atomic (temp file then rename), so a crash cannot leave half a file. | `save_state` |
| 8 | Every price in the catalog has a source with a read date; unknowns are `null`, never guessed. | `tests/test_catalog.py` |
| 9 | `data/roadmap.md` and the Mermaid diagram cannot drift from their sources. | `test_roadmap_file_is_current`, `test_mermaid_doc_matches_table` |
| 10 | No secrets, account numbers, SSNs or client data in the repo. The tracker stores only cert ids, dates, CPE counts and notes. | `.gitignore`, review before commit |

## Not done

A TLA+ model was not written or checked. The state machine has five states and seven edges, and the
executable tests above check every pair of states, so TLC was judged poor value for this size. `java` is not installed on the box either.
