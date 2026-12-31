# Rubric self-review

Date: 2026-12-31. Local review only. This is not an acceptance decision.

| Criterion | Status | Notes |
| --- | --- | --- |
| industrial_relevance | pass | Gearbox bearing alarm with incomplete telemetry is a real operations decision. |
| scope_and_provenance | pass | Kelmarsh v4, CC BY 4.0, slice and modifications documented. |
| task_contract | pass | Asset, window, MCP, output path, schema, and enums are in `instruction.md`. |
| instruction_verifier_alignment | pass | Verifier checks the declared JSON fields and enums. |
| reference_correctness | pass | Truth comes from the frozen Kelmarsh slice; oracle answer matched it. |
| functional_verification | pass | Verifier grades `answer.json`, not tool names. |
| verifier_controls | pass | Reference, alternative, and negative controls scored as expected locally. |
| solvable_and_reproducible | partial | Oracle agent solved through MCP. Full Harbor oracle/nop needs a Linux Docker kernel with `CONFIG_NFT_FIB_INET`. |
| meaningful_difficulty | unknown | No model trials yet. |
| reference_isolation | pass | Truth stays in `tests/`. |
| submitted_code_isolation | not_applicable | Verifier does not execute agent code. |
| mcp_and_database_isolation | pass | Agent network has IoT MCP only; CouchDB is on the internal database network. |
| write_state_integrity | not_applicable | Read-only diagnosis. |
| data_transfer_integrity | not_applicable | No required file transfer. |
| coding_execution | not_applicable | Deliverable is a JSON answer. |
| evidence_and_response_control | pass | Confidence must drop when telemetry cannot support mechanical overheat. |
| capability_progress_measurement | pass | README maps the four scoring dimensions. |
| resources_and_dependencies | pass | CPU-only, pinned Harbor/MCP versions, offline verifier. |
| result_comparability | unknown | Baseline trials not run. |
| release_hygiene | pass | No secrets, no full yearly archives, no ground truth in `environment/`. |
