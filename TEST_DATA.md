# Axima-CORE · 核心技术与计算机基础 — 测试数据说明 / Test Data

> **诚实声明**：以下全部数字来自本大仓各模块 `test_*.py` 实际运行采集，统计口径为「逐条 `[PASS]` 断言数」，非估算、非编造。
> 每个模块列出：测试文件与测试函数（测什么）、实测数字（代表什么）、能用来做什么、不能用来做什么。

## 总览（真实实测）

| 指标 | 实测值 | 含义 |
|---|---:|---|
| 模块数 | 51 | 本大仓合并的原独立仓库数 |
| 测试文件数 | 99 | `test_*.py` 文件总数 |
| 逐条 PASS | 603 | 运行通过的逐条 `[PASS]` 断言数（不含文件末尾汇总行） |

**这些数字能用来做**：
- 判断本大仓合并后各模块测试是否仍全部通过（回归基线）；
- 作为 CI 的通过/失败门槛（全部 `test_*.py` 退出码 0）；
- 量化各模块测试覆盖的断言密度，定位测试薄弱模块。

**这些数字不能用来做（诚实边界）**：
- 不等于代码覆盖率、不等于无 bug、不等于生产可用性；
- `[PASS]` 计数只反映测试脚本自报的断言，不代表第三方审计；
- 随机/数值/性能类数字受 seed、样本量、运行环境（CPU/浏览器）影响，不可跨环境当作绝对基准；
- RT 大仓为 JS/WGSL，无 Python `test_*.py`，数字为 0 不代表「没测试」，而是测试形态不同（见下）。

---

**2026-12-25 全仓重测**：含上游新增 `axima-receipt` 与本次新增 3 个模块（`axima-rate-distortion`、`axima-surprisal-prune`、`axima-cmp-bench`），全部 51 个模块、99 个测试文件实际运行，0 个失败文件，逐条 `[PASS]` 计数（不含 all tests passed 汇总行）为 603。

---

## 逐模块明细

### `axima-agent`

- 测试文件：1 ｜ 逐条 PASS：1

**测什么（测试文件 → 测试函数）**：
- `test_all.py`：（无 test_ 函数，使用脚本断言）

### `axima-audit`

- 测试文件：2 ｜ 逐条 PASS：12

**测什么（测试文件 → 测试函数）**：
- `test_audit.py`：`test_real_log_append_and_verify`, `test_append_only_chain`, `test_query`, `test_snapshot_verified`, `test_reverse_tamper_detail`, `test_reverse_delete_event`, `test_reverse_tamper_result`, `test_empty_log_fails`, `test_deterministic`
- `test_integration.py`：`test_cli_registered_and_discoverable`, `test_cli_snapshot_and_verify`, `test_mcp_tools_callable`

**实测数字（真实输出，代表什么）**：
- `test_audit.py`: 5 events -> head ca83afccd16e

### `axima-automata`

- 测试文件：2 ｜ 逐条 PASS：13

**测什么（测试文件 → 测试函数）**：
- `test_automata.py`：`test_nfa_exact_match`, `test_nfa_to_dfa_equivalence`, `test_minimization_preserves_language`, `test_epsilon_nfa`, `test_epsilon_closure_transitive`, `test_symbol_not_in_alphabet`, `test_reverse_wrong_word`, `test_dfa_direct_construction`, `test_serialization`
- `test_integration.py`：`test_cli_registered_and_discoverable`, `test_cli_match_output`, `test_mcp_tool_callable`, `test_supports_compiler_lexer`

**实测数字（真实输出，代表什么）**：
- `test_automata.py`: NFA exact match OK
- `test_automata.py`: NFA==DFA on 9 strings, DFA states=5
- `test_automata.py`: minimized states=5 (original 5)
- `test_automata.py`: epsilon-NFA and subset construction OK
- `test_integration.py`: automata verifies compiler lexer keywords (def/class/return)

### `axima-benchmark`

- 测试文件：2 ｜ 逐条 PASS：12

**测什么（测试文件 → 测试函数）**：
- `test_benchmark.py`：`test_information_units_on_real_text`, `test_unit_recall_partial`, `test_fidelity_partial`, `test_full_retention_is_lossless`, `test_empty_retention_loses_all`, `test_no_self_reported_parameters`, `test_nondeterministic_detected`, `test_measure_on_real_corpus`, `test_result_serialization`
- `test_integration.py`：`test_cli_registered_and_discoverable`, `test_cli_measure_output`, `test_mcp_tools_callable`

**实测数字（真实输出，代表什么）**：
- `test_benchmark.py`: real corpus: 11 -> 5 units, fidelity=0.641, unit_recall=0.613

### `axima-bpe`

- 测试文件：2 ｜ 逐条 PASS：12

**测什么（测试文件 → 测试函数）**：
- `test_bpe.py`：`test_learns_merges`, `test_roundtrip_real_corpus`, `test_roundtrip_english`, `test_classic_merges`, `test_token_count`, `test_deterministic`, `test_invalid_merges`, `test_empty_corpus`, `test_to_dict`
- `test_integration.py`：`test_cli_registered_and_discoverable`, `test_cli_encode_output`, `test_mcp_tools_callable`

**实测数字（真实输出，代表什么）**：
- `test_bpe.py`: learned 16 merges, vocab 47
- `test_bpe.py`: 7 real sentences roundtrip OK

### `axima-cjk`

- 测试文件：1 ｜ 逐条 PASS：10

**测什么（测试文件 → 测试函数）**：
- `test_cjk.py`：`test_is_cjk`, `test_cjk_ratio`, `test_segment_uses_dictionary`, `test_segment_custom_dictionary`, `test_segment_groups_latin`, `test_ngrams`, `test_ngrams_cjk_only`, `test_frequencies`, `test_cjk_chunks`, `test_cjk_chunks_invalid_max`

### `axima-cli`

- 测试文件：1 ｜ 逐条 PASS：9

**测什么（测试文件 → 测试函数）**：
- `test_cli.py`：`test_builtin_commands`, `test_register_and_run`, `test_decorator_registration`, `test_unknown_command_returns_2`, `test_no_args_prints_help`, `test_help_text_contains_commands`, `test_discover_loads_plugin`, `test_discover_skips_broken_plugin`, `test_version`

### `axima-cmp-bench`

- 测试文件：2 ｜ 逐条 PASS：10

**测什么（测试文件 → 测试函数）**：
- `test_cmp_bench.py`：`test_estimate_tokens_counts_words_and_cjk`, `test_full_strategy_solves_all_tasks`, `test_report_structure_and_gained_lost_sets`, `test_tight_budget_causes_information_loss_vs_full`, `test_determinism_with_random_strategy`, `test_greedy_coverage_respects_budget_when_nonempty`, `test_unknown_strategy_and_invalid_input_raise`
- `test_integration.py`：`test_cli_registered_and_discoverable`, `test_cli_benchmark_output`, `test_mcp_tool_callable`

**实测数字（真实输出，代表什么）**：
- `test_cmp_bench.py`: keep_last_n lost_vs_full=['api-schema-migrate', 'deploy-check', 'fix-auth-timeout', 'log-filter-bug', 'trace-db-lock']

### `axima-compiler`

- 测试文件：2 ｜ 逐条 PASS：12

**测什么（测试文件 → 测试函数）**：
- `test_compiler.py`：`test_lexer`, `test_ast_structure`, `test_triple_verification`, `test_ast_interpreter`, `test_bytecode_vm`, `test_precedence`, `test_unknown_name`, `test_syntax_error`, `test_deterministic`
- `test_integration.py`：`test_cli_registered_and_discoverable`, `test_cli_run_output`, `test_mcp_tools_callable`

**实测数字（真实输出，代表什么）**：
- `test_compiler.py`: lexer: 6 tokens
- `test_compiler.py`: 16 expressions: AST == VM == Python eval
- `test_compiler.py`: bytecode [('PUSH', 1), ('PUSH', 2), ('PUSH', 3), ('MUL', None), ('ADD', None)]

### `axima-compress`

- 测试文件：2 ｜ 逐条 PASS：15

**测什么（测试文件 → 测试函数）**：
- `test_compress.py`：`test_real_code_weights`, `test_real_code_compression`, `test_real_document_compression`, `test_real_config_compression`, `test_real_bilingual_dedup`, `test_real_revocation_detection`, `test_dual_channel_keeps_critical`, `test_fidelity_and_verify`, `test_verify_rejects_tampering`, `test_end_to_end_on_real_readme`, `test_deterministic_and_budget`, `test_serialization_with_trace`
- `test_integration.py`：`test_cli_registered_and_discoverable`, `test_cli_compress_output`, `test_mcp_tools_callable`

**实测数字（真实输出，代表什么）**：
- `test_compress.py`: real README: 52 -> 8 units, fidelity=0.268

### `axima-compress-code`

- 测试文件：2 ｜ 逐条 PASS：11

**测什么（测试文件 → 测试函数）**：
- `test_code.py`：`test_real_sample_symbols_preserved`, `test_real_sample_imports_preserved`, `test_signatures_with_type_annotations_intact`, `test_bodies_replaced`, `test_reduction_is_real`, `test_verify_rejects_missing_symbol`, `test_deterministic`
- `test_integration.py`：`test_cli_registered_and_dispatchable`, `test_cli_discover_finds_plugin`, `test_cli_skeleton_output`, `test_mcp_tools_callable`

**实测数字（真实输出，代表什么）**：
- `test_code.py`: 25 -> 11 lines, 5 symbols

### `axima-compress-data`

- 测试文件：2 ｜ 逐条 PASS：10

**测什么（测试文件 → 测试函数）**：
- `test_data.py`：`test_real_config_all_fields`, `test_type_fidelity_full`, `test_list_not_dict_key`, `test_key_fields_boosted`, `test_budget_invalid`, `test_verify_rejects_tampered_value`, `test_deterministic`
- `test_integration.py`：`test_cli_registered_and_discoverable`, `test_cli_compress_output`, `test_mcp_tool_callable`

**实测数字（真实输出，代表什么）**：
- `test_data.py`: 10 fields flattened, typed paths like d|meta:d|tags:l|0

### `axima-compress-doc`

- 测试文件：2 ｜ 逐条 PASS：10

**测什么（测试文件 → 测试函数）**：
- `test_doc.py`：`test_real_sample_headings_preserved`, `test_bullets_preserved`, `test_prose_dropped`, `test_code_fence_language_kept`, `test_reduction_real`, `test_verify_rejects_missing_heading`, `test_deterministic`
- `test_integration.py`：`test_cli_registered_and_discoverable`, `test_cli_outline_output`, `test_mcp_tool_callable`

**实测数字（真实输出，代表什么）**：
- `test_doc.py`: 26 -> 9 lines, 5 headings

### `axima-compress-quality`

- 测试文件：2 ｜ 逐条 PASS：11

**测什么（测试文件 → 测试函数）**：
- `test_integration.py`：`test_cli_registered_and_discoverable`, `test_cli_compare_output`, `test_mcp_tool_callable`
- `test_quality.py`：`test_semantic_fingerprint_order_independent`, `test_semantic_dedup`, `test_real_corpus_improvement`, `test_greedy_budget_respected`, `test_greedy_stops_when_no_new_info`, `test_reverse_semantic_dedup_disabled`, `test_fidelity_full_is_one`, `test_deterministic`

**实测数字（真实输出，代表什么）**：
- `test_quality.py`: budget=2: top-k=0.394 greedy=0.544 improvement=+0.151
- `test_quality.py`: budget=3: top-k=0.572 greedy=0.659 improvement=+0.087
- `test_quality.py`: budget=4: top-k=0.646 greedy=0.784 improvement=+0.138

### `axima-conc`

- 测试文件：2 ｜ 逐条 PASS：7

**测什么（测试文件 → 测试函数）**：
- `test_conc.py`：`test_event_loop_round_robin`, `test_mutex_exclusion`, `test_semaphore`, `test_actor`, `test_mutex_double_release`
- `test_integration.py`：`test_cli_plugin`, `test_mcp_plugin`

### `axima-consensus`

- 测试文件：2 ｜ 逐条 PASS：7

**测什么（测试文件 → 测试函数）**：
- `test_consensus.py`：`test_majority_election`, `test_majority_five_nodes`, `test_replicate_commit`, `test_replicate_without_leader`, `test_term_advances`
- `test_integration.py`：`test_cli_plugin`, `test_mcp_plugin`

### `axima-corpus`

- 测试文件：2 ｜ 逐条 PASS：12

**测什么（测试文件 → 测试函数）**：
- `test_corpus.py`：`test_real_corpus_load`, `test_case_fingerprint_order_independent`, `test_unknown_case`, `test_fidelity_same_definition`, `test_cross_module_evaluation`, `test_compare_sorted_by_fidelity`, `test_budget_respected`, `test_deterministic`, `test_reverse_changed_corpus_changes_fingerprint`
- `test_integration.py`：`test_cli_registered_and_discoverable`, `test_cli_info_and_eval`, `test_mcp_tools_callable`

**实测数字（真实输出，代表什么）**：
- `test_corpus.py`: 4 cases, fingerprint 4f3ac0330a2a

### `axima-crdt`

- 测试文件：2 ｜ 逐条 PASS：10

**测什么（测试文件 → 测试函数）**：
- `test_crdt.py`：`test_gcounter_convergence`, `test_pncounter`, `test_lww_register_tiebreak`, `test_orset_concurrent_add`, `test_orset_remove_wins`, `test_rga_convergence`, `test_sync_replicas_order_independent`, `test_serialization_roundtrip`
- `test_integration.py`：`test_cli_plugin`, `test_mcp_plugin`

### `axima-cron`

- 测试文件：2 ｜ 逐条 PASS：9

**测什么（测试文件 → 测试函数）**：
- `test_cron.py`：`test_timestamp_verify`, `test_utc_offset`, `test_cron_every_minute`, `test_cron_specific`, `test_cron_step_and_list`, `test_cr_next`, `test_cr_match_helper`
- `test_integration.py`：`test_cli_plugin`, `test_mcp_plugin`

### `axima-crypto`

- 测试文件：2 ｜ 逐条 PASS：9

**测什么（测试文件 → 测试函数）**：
- `test_crypto.py`：`test_sha256_deterministic`, `test_hmac_and_sign`, `test_commitment`, `test_merkle_proof`, `test_merkle_tamper_detected`, `test_shamir_secret_sharing`, `test_shamir_invalid`
- `test_integration.py`：`test_cli_plugin`, `test_mcp_plugin`

### `axima-db`

- 测试文件：2 ｜ 逐条 PASS：14

**测什么（测试文件 → 测试函数）**：
- `test_db.py`：`test_bptree_lookup_vs_oracle`, `test_bptree_range_vs_oracle`, `test_bptree_update`, `test_bptree_invalid_order`, `test_table_query_vs_bruteforce`, `test_range_query_via_bptree`, `test_transaction_rollback`, `test_transaction_commit`, `test_persistence_roundtrip`, `test_duplicate_table`, `test_missing_pk`
- `test_integration.py`：`test_cli_registered_and_discoverable`, `test_cli_bptree_output`, `test_mcp_tools_callable`

**实测数字（真实输出，代表什么）**：
- `test_db.py`: B+tree 200 keys lookup == dict
- `test_db.py`: B+tree range == sorted dict (3 ranges)
- `test_db.py`: table query == brute-force scan
- `test_db.py`: save/load roundtrip OK

### `axima-diff`

- 测试文件：2 ｜ 逐条 PASS：13

**测什么（测试文件 → 测试函数）**：
- `test_diff.py`：`test_real_diff_roundtrip`, `test_minimal_edit_script`, `test_identical_text`, `test_empty_to_content`, `test_content_to_empty`, `test_reorder`, `test_patch_verification`, `test_reverse_tamper_patch_op`, `test_reverse_wrong_base`, `test_deterministic`
- `test_integration.py`：`test_cli_registered_and_discoverable`, `test_cli_diff_output`, `test_mcp_tool_callable`

**实测数字（真实输出，代表什么）**：
- `test_diff.py`: real diff: 4 ops, roundtrip OK

### `axima-ds`

- 测试文件：2 ｜ 逐条 PASS：13

**测什么（测试文件 → 测试函数）**：
- `test_ds.py`：`test_merkle_inclusion`, `test_merkle_detects_tamper`, `test_merkle_detects_wrong_root`, `test_bloom_no_false_negative`, `test_bloom_false_positive_rate`, `test_consistent_hash_minimal_migration`, `test_consistent_hash_remove`, `test_hll_estimate`, `test_hll_deterministic`, `test_invalid_config`
- `test_integration.py`：`test_cli_registered_and_discoverable`, `test_cli_merkle_output`, `test_mcp_tools_callable`

**实测数字（真实输出，代表什么）**：
- `test_ds.py`: merkle root=8a6915cd11fc 5/5 proofs OK
- `test_ds.py`: bloom {'capacity': 100, 'size_bits': 958, 'num_hashes': 6, 'set_bits': 29}
- `test_ds.py`: bloom false positives 15/1000
- `test_ds.py`: consistent hash moved 149/1000 (14%)
- `test_ds.py`: HLL estimate=998 actual=1000 error=0.2%

### `axima-encode`

- 测试文件：2 ｜ 逐条 PASS：7

**测什么（测试文件 → 测试函数）**：
- `test_encode.py`：`test_varint`, `test_base32`, `test_rle`, `test_bit_pack`, `test_varint_negative`
- `test_integration.py`：`test_cli_plugin`, `test_mcp_plugin`

### `axima-fs`

- 测试文件：2 ｜ 逐条 PASS：7

**测什么（测试文件 → 测试函数）**：
- `test_fs.py`：`test_write_read`, `test_ls_and_remove`, `test_pack_unpack_roundtrip`, `test_tamper_detected`, `test_root_hash_deterministic`
- `test_integration.py`：`test_cli_plugin`, `test_mcp_plugin`

### `axima-graph`

- 测试文件：2 ｜ 逐条 PASS：7

**测什么（测试文件 → 测试函数）**：
- `test_graph.py`：`test_bfs_dfs`, `test_dijkstra`, `test_kruskal`, `test_toposort`, `test_components`
- `test_integration.py`：`test_cli_plugin`, `test_mcp_plugin`

### `axima-hierarchical`

- 测试文件：2 ｜ 逐条 PASS：11

**测什么（测试文件 → 测试函数）**：
- `test_hierarchical.py`：`test_real_corpus_levels`, `test_skeleton_first`, `test_budget_expands_levels`, `test_monotonic_inclusion`, `test_original_order_preserved`, `test_reverse_breaks_inclusion`, `test_invalid_budget`, `test_deterministic`
- `test_integration.py`：`test_cli_registered_and_discoverable`, `test_cli_view_output`, `test_mcp_tools_callable`

**实测数字（真实输出，代表什么）**：
- `test_hierarchical.py`: 12 units, levels [0, 1, 2]
- `test_hierarchical.py`: 5 views, monotonic inclusion OK

### `axima-image`

- 测试文件：2 ｜ 逐条 PASS：7

**测什么（测试文件 → 测试函数）**：
- `test_image.py`：`test_ppm_roundtrip`, `test_grayscale`, `test_invert`, `test_box_blur`, `test_invalid`
- `test_integration.py`：`test_cli_plugin`, `test_mcp_plugin`

### `axima-info`

- 测试文件：2 ｜ 逐条 PASS：14

**测什么（测试文件 → 测试函数）**：
- `test_info.py`：`test_entropy_real_corpus`, `test_entropy_uniform_maximal`, `test_mutual_information_symmetric`, `test_mutual_information_independent`, `test_conditional_entropy_chain_rule`, `test_kl_nonnegative_and_zero`, `test_cross_entropy_ge_entropy`, `test_pmi`, `test_compression_gain`, `test_to_dict`, `test_empty`
- `test_integration.py`：`test_cli_registered_and_discoverable`, `test_cli_entropy_output`, `test_mcp_tools_callable`

**实测数字（真实输出，代表什么）**：
- `test_info.py`: H(X)=2.7500 H(Y)=0.9544

### `axima-kb`

- 测试文件：2 ｜ 逐条 PASS：13

**测什么（测试文件 → 测试函数）**：
- `test_integration.py`：`test_cli_registered_and_discoverable`, `test_cli_build_and_query`, `test_mcp_tools_callable`
- `test_kb.py`：`test_real_corpus_ingest`, `test_entity_recognition`, `test_entity_denoise`, `test_relation_extraction`, `test_query_by_subject`, `test_query_by_predicate_and_object`, `test_path_query`, `test_verify_source`, `test_reverse_tampered_source`, `test_deterministic`

**实测数字（真实输出，代表什么）**：
- `test_kb.py`: 7 sentences -> 7 triples

### `axima-linalg`

- 测试文件：2 ｜ 逐条 PASS：12

**测什么（测试文件 → 测试函数）**：
- `test_integration.py`：`test_cli_registered_and_discoverable`, `test_cli_cosine_output`, `test_mcp_tools_callable`
- `test_linalg.py`：`test_dot_and_norm`, `test_cosine_properties`, `test_vector_ops`, `test_matrix_ops`, `test_dimension_mismatch`, `test_tfidf_real_corpus`, `test_similarity_matrix_symmetric`, `test_empty`, `test_deterministic`

**实测数字（真实输出，代表什么）**：
- `test_linalg.py`: dot=32 norm=5.0
- `test_linalg.py`: tfidf sim(similar)=0.465 sim(unrelated)=0.000

### `axima-mcp`

- 测试文件：1 ｜ 逐条 PASS：9

**测什么（测试文件 → 测试函数）**：
- `test_mcp.py`：`test_initialize`, `test_tools_list_empty`, `test_register_and_list`, `test_tools_call`, `test_tools_call_error`, `test_unknown_tool`, `test_unknown_method`, `test_notification_no_response`, `test_stdio_serve`

### `axima-net`

- 测试文件：2 ｜ 逐条 PASS：8

**测什么（测试文件 → 测试函数）**：
- `test_integration.py`：`test_cli_plugin`, `test_mcp_plugin`
- `test_net.py`：`test_crc32_and_frame`, `test_frame_roundtrip`, `test_fragmented_stream`, `test_corrupted_frame_detected`, `test_sliding_window`, `test_bad_magic`

### `axima-opt`

- 测试文件：2 ｜ 逐条 PASS：14

**测什么（测试文件 → 测试函数）**：
- `test_integration.py`：`test_cli_registered_and_discoverable`, `test_cli_gd_output`, `test_mcp_tools_callable`
- `test_opt.py`：`test_gradient_descent_analytic`, `test_gradient_descent_multidim`, `test_knapsack_known_optimum`, `test_knapsack_edge`, `test_greedy_activity_selection`, `test_genetic_algorithm_optimum`, `test_genetic_algorithm_deterministic`, `test_simulated_annealing_optimum`, `test_simulated_annealing_deterministic`, `test_reverse_invalid_gd`, `test_reverse_invalid_knapsack`

**实测数字（真实输出，代表什么）**：
- `test_opt.py`: GD x=3.0000 f=0.000000
- `test_opt.py`: knapsack=220 (optimum 220)
- `test_opt.py`: greedy selected [0, 1, 3, 4]
- `test_opt.py`: GA best=[1, 1, 1, 1, 1, 1, 1, 1, 1, 1] value=10.0
- `test_opt.py`: SA cost=0 state=[2, 2, 2, 2]

### `axima-os`

- 测试文件：4 ｜ 逐条 PASS：29

**测什么（测试文件 → 测试函数）**：
- `test_integration.py`：`test_cli_registered_and_discoverable`, `test_cli_schedule_output`, `test_mcp_tools_callable`
- `test_os.py`：`test_fcfs_order`, `test_sjf_differs_from_fcfs`, `test_priority_order`, `test_round_robin_all_complete`, `test_round_robin_invalid_quantum`, `test_waiting_nonnegative`, `test_memory_invariants_all_strategies`, `test_memory_no_overlap`, `test_memory_allocation_failure`, `test_memory_coalesce`, `test_invalid_config`
- `test_real_workflow.py`：`test_real_dag_size`, `test_all_strategies_schedule_real_dag`, `test_dependency_chain_ordering`, `test_final_tasks_last`
- `test_scheduler.py`：`test_three_strategies_differ`, `test_dependency_constraint`, `test_ready_snapshots`, `test_from_dict`, `test_reverse_cycle_detected`, `test_reverse_missing_dependency`, `test_verify_rejects_wrong_order`, `test_invalid_strategy`, `test_context_budget`, `test_context_budget_rejects_overrun`, `test_context_budget_invalid`

**实测数字（真实输出，代表什么）**：
- `test_os.py`: FCFS order=['P1', 'P2', 'P3'] avg_wait=2.33
- `test_os.py`: SJF order=['P1', 'P3', 'P2'] avg_wait=2.00
- `test_os.py`: PRIO order=['P1', 'P2', 'P3']
- `test_os.py`: RR avg_wait=3.00
- `test_os.py`: 3 strategies invariants OK
- `test_real_workflow.py`: real DAG: 51 tasks from 16 modules

### `axima-parse`

- 测试文件：2 ｜ 逐条 PASS：8

**测什么（测试文件 → 测试函数）**：
- `test_integration.py`：`test_cli_plugin`, `test_mcp_plugin`
- `test_parse.py`：`test_literal`, `test_digits`, `test_seq_and_alt`, `test_many`, `test_between`, `test_operators`

### `axima-proof`

- 测试文件：2 ｜ 逐条 PASS：17

**测什么（测试文件 → 测试函数）**：
- `test_integration.py`：`test_cli_plugin_registered_and_dispatchable`, `test_cli_discover_finds_proof`, `test_cli_issue_then_verify_roundtrip`, `test_mcp_tools_registered_and_callable`, `test_mcp_verify_rejects_tampered_evidence`
- `test_proof.py`：`test_corpus_fingerprint_deterministic`, `test_algorithm_fingerprint`, `test_no_self_reported_parameter`, `test_measure_and_verify_ok`, `test_fake_measure_fn_detected`, `test_tampered_metric_detected`, `test_tampered_corpus_detected`, `test_tampered_chain_hash_detected`, `test_chain_links_and_verify`, `test_chain_tamper_detected`, `test_empty_chain_fails`, `test_commitment_binding`

**实测数字（真实输出，代表什么）**：
- `test_proof.py`: corpus_fp=4c93552240ec... fidelity=0.56895

### `axima-rag`

- 测试文件：1 ｜ 逐条 PASS：10

**测什么（测试文件 → 测试函数）**：
- `test_rag.py`：`test_tokenize_english`, `test_tokenize_chinese`, `test_chunk_text`, `test_chunk_invalid`, `test_index_and_search`, `test_search_relevance_order`, `test_add_documents`, `test_duplicate_chunk_raises`, `test_empty_text_chunk_no_crash`, `test_hit_to_dict`

### `axima-rate-distortion`

- 测试文件：2 ｜ 逐条 PASS：10

**测什么（测试文件 → 测试函数）**：
- `test_integration.py`：`test_cli_registered_and_discoverable`, `test_cli_verify_and_curve_output`, `test_mcp_tools_callable`
- `test_rd.py`：`test_binary_entropy_and_inverse`, `test_binary_rd_bound_equals_classic_formula`, `test_invalid_inputs_raise`, `test_exhaustive_codebooks_binary_and_ternary`, `test_truncation_is_reported_honestly`, `test_empirical_distortion_bounds`, `test_empirical_curve_real_zlib_monotonic`

**实测数字（真实输出，代表什么）**：
- `test_rd.py`: K=2 n=2 m=2: checked=6 codebooks, min_slack=0.311278, max_distortion=0.25
- `test_rd.py`: K=2 n=3 m=2: checked=28 codebooks, min_slack=0.144611, max_distortion=0.333333
- `test_rd.py`: K=2 n=3 m=3: checked=56 codebooks, min_slack=0.266606, max_distortion=0.25
- `test_rd.py`: K=3 n=2 m=3: checked=84 codebooks, min_slack=0.459148, max_distortion=0.388889
- `test_rd.py`: K=3 n=2 m=4: checked=126 codebooks, min_slack=0.54522, max_distortion=0.333333
- `test_rd.py`: K=3 n=2 m=6: checked=84 codebooks, min_slack=0.524208, max_distortion=0.166667

### `axima-receipt`

- 测试文件：2 ｜ 逐条 PASS：56

**测什么（测试文件 → 测试函数）**：
- `test_integration.py`：`test_json_roundtrip`, `test_standalone_cli`, `test_cli_plugin_and_mcp_handlers`
- `test_receipt.py`：`test_canonical_and_grades`, `test_build_compression`, `test_build_and_verify`, `test_tamper_detection`, `test_inconsistent_numbers`, `test_missing_sections`, `test_rounding`

### `axima-reversible`

- 测试文件：2 ｜ 逐条 PASS：12

**测什么（测试文件 → 测试函数）**：
- `test_integration.py`：`test_cli_registered_and_discoverable`, `test_cli_encode_output`, `test_mcp_tools_callable`
- `test_reversible.py`：`test_real_corpus_lossless`, `test_repeated_text_compresses`, `test_unicode_and_whitespace_preserved`, `test_empty_text`, `test_dictionary_frequency_order`, `test_deterministic`, `test_reverse_tampered_delta`, `test_reverse_tampered_dictionary`, `test_verify_roundtrip_on_any_text`

**实测数字（真实输出，代表什么）**：
- `test_reversible.py`: 165 chars -> 213 bytes, ratio=1.291
- `test_reversible.py`: repeated x20: ratio=0.375

### `axima-search`

- 测试文件：2 ｜ 逐条 PASS：8

**测什么（测试文件 → 测试函数）**：
- `test_integration.py`：`test_cli_plugin`, `test_mcp_plugin`
- `test_search.py`：`test_trie`, `test_levenshtein`, `test_fuzzy_search`, `test_inverted_index_and_or_not`, `test_boolean_query_parens`, `test_cjk_tokens`

### `axima-standard`

- 测试文件：2 ｜ 逐条 PASS：16

**测什么（测试文件 → 测试函数）**：
- `test_integration.py`：`test_cli_registered_and_discoverable`, `test_cli_grade_output`, `test_mcp_tools_callable`
- `test_standard.py`：`test_compute_coverage`, `test_grade_boundaries`, `test_custom_grades`, `test_contract_default`, `test_check_result_pass`, `test_check_result_missing_field`, `test_check_result_bad_coverage`, `test_check_result_bad_passed_flag`, `test_check_result_threshold_inconsistent`, `test_compatibility_report_empty_fails`, `test_check_determinism`, `test_issue_certificate`, `test_certificate_to_dict`

### `axima-stats`

- 测试文件：2 ｜ 逐条 PASS：7

**测什么（测试文件 → 测试函数）**：
- `test_integration.py`：`test_cli_plugin`, `test_mcp_plugin`
- `test_stats.py`：`test_mean_var`, `test_percentile`, `test_normal_pdf`, `test_shuffle_deterministic`, `test_montecarlo_pi`

### `axima-stream`

- 测试文件：2 ｜ 逐条 PASS：11

**测什么（测试文件 → 测试函数）**：
- `test_integration.py`：`test_cli_registered_and_discoverable`, `test_cli_stream_output`, `test_mcp_tool_callable`
- `test_stream.py`：`test_real_stream_incremental`, `test_chain_links`, `test_verify_ok`, `test_tamper_history_detected`, `test_tamper_state_detected`, `test_buffer_not_compressed_until_limit`, `test_invalid_config`, `test_deterministic`

**实测数字（真实输出，代表什么）**：
- `test_stream.py`: 8 feeds -> retained 4, chain head 095f36fe16a0

### `axima-suite`

- 测试文件：2 ｜ 逐条 PASS：13

**测什么（测试文件 → 测试函数）**：
- `test_integration.py`：`test_cli_registered_and_discoverable`, `test_cli_run_output`, `test_mcp_tools_callable`, `test_real_modules_loaded`
- `test_suite.py`：`test_fidelity_definition`, `test_corpus_fingerprint_order_independent`, `test_runs_all_modules_deterministic`, `test_structure_tracks_verified`, `test_tamper_score_detected`, `test_tamper_corpus_fp_detected`, `test_reproducible`, `test_changed_corpus_changes_commitment`, `test_score_kinds_explicit`

**实测数字（真实输出，代表什么）**：
- `test_integration.py`: discover() found suite-run among 4 commands
- `test_integration.py`: suite-run commitment=c0e45d8f21d7e00e
- `test_integration.py`: MCP suite_run/verify/reproduce all callable
- `test_integration.py`: 7 real sibling modules loaded and executed via importlib
- `test_suite.py`: fidelity single-kept = 0.217485
- `test_suite.py`: corpus_fp = 45fbd1275192b57c

### `axima-surprisal-prune`

- 测试文件：2 ｜ 逐条 PASS：11

**测什么（测试文件 → 测试函数）**：
- `test_integration.py`：`test_cli_registered_and_discoverable`, `test_cli_prune_output`, `test_mcp_tool_callable`
- `test_surprisal.py`：`test_tokenize_handles_paths_numbers_cjk`, `test_protected_token_rules`, `test_protection_keeps_critical_tokens_at_low_ratio`, `test_budget_exceeded_reported_when_protection_exceeds_budget`, `test_query_awareness_retains_query_terms`, `test_deterministic_and_order_preserved`, `test_keep_ratio_validation_and_empty`, `test_keep_all_equals_near_original`

**实测数字（真实输出，代表什么）**：
- `test_surprisal.py`: keep_ratio=0.2: tokens 17 -> 3, text='src/engine/compress.py and set timeout_ms 4000'

### `axima-verify`

- 测试文件：2 ｜ 逐条 PASS：11

**测什么（测试文件 → 测试函数）**：
- `test_integration.py`：`test_cli_registered_and_discoverable`, `test_cli_diff_output`, `test_mcp_tools_callable`, `test_standalone_no_sibling_dependency`
- `test_verify.py`：`test_generic_equal`, `test_generic_distinguishes_punctuation`, `test_generic_mismatch`, `test_flux_real_divergence`, `test_tamper_detected`, `test_tamper_output_detected`, `test_live_double_implementation`

**实测数字（真实输出，代表什么）**：
- `test_integration.py`: discover() found verify-diff
- `test_integration.py`: verify-diff commitment=b8f2a3b159e5589f, mismatch=4
- `test_integration.py`: MCP verify_diff/verify_check/verify_generic all callable
- `test_integration.py`: standalone: self-contained snapshot, zero sibling imports
- `test_verify.py`: identical outputs -> equivalent=True, agreement=1.0
- `test_verify.py`: punctuation_only=1, mismatch=0

### `axima-viz`

- 测试文件：2 ｜ 逐条 PASS：10

**测什么（测试文件 → 测试函数）**：
- `test_integration.py`：`test_cli_plugin`, `test_mcp_plugin`
- `test_viz.py`：`test_svg_document`, `test_deterministic_svg`, `test_bar_chart`, `test_line_chart`, `test_pie_chart`, `test_tree_chart`, `test_empty_charts`, `test_html_escape`

### `axima-vm`

- 测试文件：2 ｜ 逐条 PASS：9

**测什么（测试文件 → 测试函数）**：
- `test_integration.py`：`test_cli_plugin`, `test_mcp_plugin`
- `test_vm.py`：`test_assemble_and_arithmetic`, `test_store_load`, `test_loop_sum`, `test_division_by_zero`, `test_gas_limit`, `test_trace_hash_deterministic`, `test_semicolon_separated`

### `axima-workflow`

- 测试文件：2 ｜ 逐条 PASS：14

**测什么（测试文件 → 测试函数）**：
- `test_integration.py`：`test_cli_registered_and_discoverable`, `test_cli_run_and_fail`, `test_mcp_tools_callable`, `test_distinct_from_flow_and_plan`
- `test_workflow.py`：`test_success_chain`, `test_fail_rollback_atomic`, `test_tamper_status_detected`, `test_tamper_payload_detected`, `test_tamper_prev_hash_detected`, `test_delete_receipt_detected`, `test_duplicate_id_and_unknown_fail`, `test_no_compensation_and_failed_compensation`, `test_replay_and_serialization`, `test_commitment_binds_context`

**实测数字（真实输出，代表什么）**：
- `test_integration.py`: discover() found wf-run
- `test_integration.py`: wf-run ok, wf-fail rollback ok, commitment=91996e4b3f97757a
- `test_integration.py`: MCP wf_run/wf_fail/wf_verify all callable
- `test_integration.py`: receipts + rollback present (distinct from flow/plan)
- `test_workflow.py`: success chain commitment=91996e4b3f97757a
- `test_workflow.py`: fail@publish -> 2 rollbacks, context restored to {}
