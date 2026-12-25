# Claim index — CreateCheck

Pinned upstream commit `0085a1ff885d6a446369cf73a4430f75af22be55`. One row per harness case in `harness/model.py`, in harness order. The harness is synthetic and does not execute postfiatd.

| Claim | Citation; harness case | Expected | Status |
|---|---|---|---|
| C1 | `include/xrpl/protocol/detail/transactions.macro:253-257`; `format_required_fields_present` | format ok | verified |
| C2 | `include/xrpl/protocol/detail/transactions.macro:253-257; src/libxrpl/protocol/STTx.cpp:90-93`; `format_missing_destination_rejected` | format_rejected (modelling label, no TER) | verified |
| C3 | `include/xrpl/protocol/detail/transactions.macro:250; src/xrpld/app/tx/detail/Transactor.h:416-420`; `gate_checks_off_tem_disabled` | temDISABLED | verified |
| C4 | `src/xrpld/app/tx/detail/Transactor.h:416-434`; `gate_off_precedes_invalid_flag_and_self` | temDISABLED, flag and preflight not reached | verified |
| C5 | `src/xrpld/app/tx/detail/CreateCheck.h:36-43; src/xrpld/app/tx/detail/Transactor.cpp:302-306`; `flags_zero_pass_base_mask` | tesSUCCESS | verified |
| C6 | `include/xrpl/protocol/TxFlags.h:60-63`; `flags_canonical_sig_pass` | tesSUCCESS | verified |
| C7 | `src/xrpld/app/tx/detail/Transactor.cpp:234-235`; `flags_inner_batch_without_batch_feature_invalid` | temINVALID_FLAG | verified |
| C8 | `include/xrpl/protocol/TxFlags.h:60-63; src/xrpld/app/tx/detail/Transactor.cpp:234-235`; `flags_inner_batch_with_batch_feature_pass` | tesSUCCESS (flag stage) | verified |
| C9 | `include/xrpl/protocol/TxFlags.h:60-63; src/xrpld/app/tx/detail/Transactor.cpp:87-93`; `flags_low_bit_invalid` | temINVALID_FLAG | verified |
| C10 | `src/xrpld/app/tx/detail/CreateCheck.cpp:34-39`; `preflight_self_destination_tem_redundant` | temREDUNDANT | verified |
| C11 | `src/xrpld/app/tx/detail/CreateCheck.cpp:34-48`; `preflight_self_precedes_bad_amount` | temREDUNDANT before amount check | verified |
| C12 | `src/xrpld/app/tx/detail/CreateCheck.cpp:42-48`; `preflight_zero_send_max_tem_bad_amount` | temBAD_AMOUNT | verified |
| C13 | `src/xrpld/app/tx/detail/CreateCheck.cpp:42-48`; `preflight_negative_send_max_tem_bad_amount` | temBAD_AMOUNT | verified |
| C14 | `src/xrpld/app/tx/detail/CreateCheck.cpp:42-48; include/xrpl/protocol/STAmount.h:76; include/xrpl/protocol/STAmount.h:632-636`; `preflight_native_above_max_tem_bad_amount` | temBAD_AMOUNT | verified |
| C15 | `include/xrpl/protocol/STAmount.h:632-636; src/xrpld/app/tx/detail/CreateCheck.cpp:42-48`; `preflight_native_at_max_passes` | tesSUCCESS (boundary inclusive) | verified |
| C16 | `include/xrpl/protocol/STAmount.h:632-636`; `preflight_non_native_large_passes_amount_stage` | tesSUCCESS | verified |
| C17 | `src/xrpld/app/tx/detail/CreateCheck.cpp:50-54; include/xrpl/protocol/UintTypes.h:77-80`; `preflight_bad_currency_tem_bad_currency` | temBAD_CURRENCY | verified |
| C18 | `src/xrpld/app/tx/detail/CreateCheck.cpp:42-54`; `preflight_bad_amount_precedes_bad_currency` | temBAD_AMOUNT first | verified |
| C19 | `src/xrpld/app/tx/detail/CreateCheck.cpp:57-64`; `preflight_expiration_zero_tem_bad_expiration` | temBAD_EXPIRATION | verified |
| C20 | `src/xrpld/app/tx/detail/CreateCheck.cpp:57-66`; `preflight_expiration_absent_passes` | tesSUCCESS | verified |
| C21 | `src/xrpld/app/tx/detail/CreateCheck.cpp:57-66`; `preflight_expiration_one_passes` | tesSUCCESS (preflight only) | verified |
| C22 | `src/xrpld/app/tx/detail/CreateCheck.cpp:50-64`; `preflight_bad_currency_precedes_expiration_zero` | temBAD_CURRENCY first | verified |
| C23 | `src/xrpld/app/tx/detail/CreateCheck.cpp:72-78`; `preclaim_no_dst_tec_no_dst` | tecNO_DST | verified |
| C24 | `src/xrpld/app/tx/detail/CreateCheck.cpp:72-85`; `preclaim_no_dst_precedes_disallow` | tecNO_DST (no_dst branch) | verified |
| C25 | `src/xrpld/app/tx/detail/CreateCheck.cpp:80-85; include/xrpl/protocol/LedgerFormats.h:142-143`; `preclaim_disallow_incoming_tec_no_permission` | tecNO_PERMISSION | verified |
| C26 | `src/xrpld/app/tx/detail/CreateCheck.cpp:83-85`; `preclaim_disallow_flag_without_feature_passes` | tesSUCCESS | verified |
| C27 | `src/xrpld/app/tx/detail/CreateCheck.cpp:87-92; src/libxrpl/ledger/View.cpp:1200-1218`; `preclaim_pseudo_destination_tec_no_permission` | tecNO_PERMISSION | verified |
| C28 | `src/xrpld/app/tx/detail/CreateCheck.cpp:83-92`; `preclaim_disallow_precedes_pseudo` | tecNO_PERMISSION (disallow branch) | verified |
| C29 | `src/xrpld/app/tx/detail/CreateCheck.cpp:94-100; include/xrpl/protocol/LedgerFormats.h:126-127`; `preclaim_require_dest_tag_missing` | tecDST_TAG_NEEDED | verified |
| C30 | `src/xrpld/app/tx/detail/CreateCheck.cpp:94-100`; `preclaim_require_dest_tag_present_passes` | tesSUCCESS | verified |
| C31 | `src/xrpld/app/tx/detail/CreateCheck.cpp:91-100`; `preclaim_pseudo_precedes_tag_needed` | tecNO_PERMISSION first | verified |
| C32 | `src/xrpld/app/tx/detail/CreateCheck.cpp:102-104`; `preclaim_native_send_max_skips_freeze` | tesSUCCESS | verified |
| C33 | `src/xrpld/app/tx/detail/CreateCheck.cpp:106-112; src/libxrpl/ledger/View.cpp:183-191`; `preclaim_global_frozen_iou_tec_frozen` | tecFROZEN | verified |
| C34 | `src/xrpld/app/tx/detail/CreateCheck.cpp:106-132`; `preclaim_global_frozen_precedes_src_line` | tecFROZEN (global branch) | verified |
| C35 | `src/xrpld/app/tx/detail/CreateCheck.cpp:118-132; include/xrpl/protocol/LedgerFormats.h:165-166`; `preclaim_src_line_frozen_issuer_high_side` | tecFROZEN | verified |
| C36 | `src/xrpld/app/tx/detail/CreateCheck.cpp:118-132`; `preclaim_src_line_frozen_issuer_low_side` | tecFROZEN | verified |
| C37 | `src/xrpld/app/tx/detail/CreateCheck.cpp:122-131`; `preclaim_src_line_wrong_side_flag_passes` | tesSUCCESS | verified |
| C38 | `src/xrpld/app/tx/detail/CreateCheck.cpp:113-117; src/xrpld/app/tx/detail/CreateCheck.cpp:122-131`; `preclaim_src_line_absent_passes` | tesSUCCESS | verified |
| C39 | `src/xrpld/app/tx/detail/CreateCheck.cpp:118-132`; `preclaim_src_is_issuer_skips_src_line` | tesSUCCESS | verified |
| C40 | `src/xrpld/app/tx/detail/CreateCheck.cpp:133-146; include/xrpl/protocol/LedgerFormats.h:165-166`; `preclaim_dst_line_frozen_dst_high_side` | tecFROZEN | verified |
| C41 | `src/xrpld/app/tx/detail/CreateCheck.cpp:133-146`; `preclaim_dst_line_frozen_dst_low_side` | tecFROZEN | verified |
| C42 | `src/xrpld/app/tx/detail/CreateCheck.cpp:133-146`; `preclaim_dst_is_issuer_skips_dst_line` | tesSUCCESS | verified |
| C43 | `src/xrpld/app/tx/detail/CreateCheck.cpp:118-146`; `preclaim_src_frozen_precedes_dst_frozen` | tecFROZEN (source branch) | verified |
| C44 | `src/xrpld/app/tx/detail/CreateCheck.cpp:94-112`; `preclaim_tag_needed_precedes_frozen` | tecDST_TAG_NEEDED first | verified |
| C45 | `src/xrpld/app/tx/detail/CreateCheck.cpp:149-153; src/libxrpl/ledger/View.cpp:174-181`; `preclaim_expired_at_parent_close` | tecEXPIRED (boundary inclusive) | verified |
| C46 | `src/libxrpl/ledger/View.cpp:174-181`; `preclaim_expiration_after_close_passes` | tesSUCCESS | verified |
| C47 | `src/libxrpl/ledger/View.cpp:174-181`; `preclaim_no_expiration_never_expired` | tesSUCCESS | verified |
| C48 | `src/xrpld/app/tx/detail/CreateCheck.cpp:106-153`; `preclaim_frozen_precedes_expired` | tecFROZEN first | verified |
| C49 | `src/xrpld/app/tx/detail/CreateCheck.cpp:160-162`; `apply_no_account_tef_internal` | tefINTERNAL, no effects | verified |
| C50 | `src/xrpld/app/tx/detail/CreateCheck.cpp:167-173; include/xrpl/protocol/Fees.h:48-52`; `apply_insufficient_reserve` | tecINSUFFICIENT_RESERVE | verified |
| C51 | `src/xrpld/app/tx/detail/CreateCheck.cpp:167-173`; `apply_reserve_exact_equal_passes` | tesSUCCESS (edge inclusive) | verified |
| C52 | `src/xrpld/app/tx/detail/CreateCheck.cpp:168-169; include/xrpl/protocol/Fees.h:48-52`; `apply_reserve_scales_with_owner_count` | reserve 26000000 compared | verified |
| C53 | `src/xrpld/app/tx/detail/CreateCheck.cpp:175-234`; `apply_success_effects_in_source_order` | tesSUCCESS, effects in source order | verified |
| C54 | `src/xrpld/app/tx/detail/CreateCheck.cpp:186-193`; `apply_optional_fields_only_when_present` | tesSUCCESS, no optional writes | verified |
| C55 | `src/xrpld/app/tx/detail/CreateCheck.cpp:195-215`; `apply_dst_dir_full_tec_dir_full` | tecDIR_FULL after insert | verified |
| C56 | `src/xrpld/app/tx/detail/CreateCheck.cpp:202-231`; `apply_owner_dir_full_tec_dir_full` | tecDIR_FULL after destination node | verified |
| C57 | `src/xrpld/app/tx/detail/CreateCheck.cpp:198-215; src/xrpld/app/tx/detail/CreateCheck.cpp:34-39`; `apply_self_destination_skips_dst_directory` | tesSUCCESS, destination directory skipped (branch as written) | verified |
| C58 | `src/xrpld/app/tx/detail/Transactor.h:416-434; src/xrpld/app/tx/detail/CreateCheck.cpp:154; src/xrpld/app/tx/detail/CreateCheck.cpp:232-234`; `flow_success_end_to_end` | tesSUCCESS with insert effect | verified |
| C59 | `src/xrpld/app/tx/detail/CreateCheck.cpp:34-39`; `flow_preflight_failure_no_effects` | temREDUNDANT, no effects | verified |
| C60 | `src/xrpld/app/tx/detail/CreateCheck.cpp:181-234`; `never_debits_send_max_or_transfers` | no debit, transfer, or delete effect | verified |
