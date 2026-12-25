# Claim index — CancelCheck

Pinned upstream commit `0085a1ff885d6a446369cf73a4430f75af22be55`. One row per harness case in `harness/model.py`, in harness order. The harness is synthetic and does not execute postfiatd.

| Claim | Citation; harness case | Expected | Status |
|---|---|---|---|
| C1 | `include/xrpl/protocol/detail/transactions.macro:282-284`; `format_required_checkid_present` | format ok | verified |
| C2 | `include/xrpl/protocol/detail/transactions.macro:282-284; src/libxrpl/protocol/STTx.cpp:90-93`; `format_missing_checkid_rejected` | format_rejected (modelling label, no TER) | verified |
| C3 | `include/xrpl/protocol/detail/transactions.macro:282-284`; `format_single_field_no_optional` | one soeREQUIRED field, no optional | verified |
| C4 | `include/xrpl/protocol/detail/transactions.macro:280; src/xrpld/app/tx/detail/Transactor.h:416-420`; `gate_checks_off_tem_disabled` | temDISABLED | verified |
| C5 | `src/xrpld/app/tx/detail/Transactor.h:416-425`; `gate_off_precedes_invalid_flag` | temDISABLED, flag not reached | verified |
| C6 | `src/xrpld/app/tx/detail/Transactor.h:416-420; src/xrpld/app/tx/detail/CancelCheck.cpp:41-46`; `gate_off_precedes_missing_entry` | temDISABLED, entry not read | verified |
| C7 | `src/xrpld/app/tx/detail/CancelCheck.h:36-43; src/xrpld/app/tx/detail/Transactor.cpp:302-306`; `flags_zero_pass_base_mask` | tesSUCCESS | verified |
| C8 | `include/xrpl/protocol/TxFlags.h:60-63`; `flags_canonical_sig_pass` | tesSUCCESS | verified |
| C9 | `src/xrpld/app/tx/detail/Transactor.cpp:234-235`; `flags_inner_batch_without_batch_feature_invalid` | temINVALID_FLAG | verified |
| C10 | `include/xrpl/protocol/TxFlags.h:60-63; src/xrpld/app/tx/detail/Transactor.cpp:234-235`; `flags_inner_batch_with_batch_feature_passes` | tesSUCCESS | verified |
| C11 | `include/xrpl/protocol/TxFlags.h:60-63`; `flags_both_universal_pass_mask` | tesSUCCESS | verified |
| C12 | `include/xrpl/protocol/TxFlags.h:60-63; src/xrpld/app/tx/detail/Transactor.cpp:87-93`; `flags_low_bit_invalid` | temINVALID_FLAG | verified |
| C13 | `include/xrpl/protocol/TxFlags.h:99; src/xrpld/app/tx/detail/Transactor.cpp:87-93`; `flags_immediate_or_cancel_invalid` | temINVALID_FLAG | verified |
| C14 | `include/xrpl/protocol/TxFlags.h:60-63; src/xrpld/app/tx/detail/Transactor.cpp:87-93`; `flags_all_bits_invalid` | temINVALID_FLAG | verified |
| C15 | `src/xrpld/app/tx/detail/CancelCheck.cpp:32-36`; `preflight_own_always_success` | tesSUCCESS unconditionally | verified |
| C16 | `src/xrpld/app/tx/detail/CancelCheck.cpp:32-36; src/xrpld/app/tx/detail/CancelCheck.cpp:62-68`; `preflight_own_ignores_existence_and_actor` | preflight passes, preclaim blocks | verified |
| C17 | `src/xrpld/app/tx/detail/CancelCheck.cpp:41-46`; `preclaim_missing_entry_tec_no_entry` | tecNO_ENTRY | verified |
| C18 | `src/xrpld/app/tx/detail/CancelCheck.cpp:41-46; src/xrpld/app/tx/detail/CancelCheck.cpp:62-68`; `preclaim_missing_precedes_permission` | tecNO_ENTRY, permission not reached | verified |
| C19 | `src/xrpld/app/tx/detail/CancelCheck.cpp:41-46; src/xrpld/app/tx/detail/CancelCheck.cpp:50-57`; `preclaim_missing_precedes_expiry_logic` | tecNO_ENTRY, expiry not read | verified |
| C20 | `src/xrpld/app/tx/detail/CancelCheck.cpp:56-63`; `preclaim_no_expiry_source_passes` | tesSUCCESS | verified |
| C21 | `src/xrpld/app/tx/detail/CancelCheck.cpp:56-63`; `preclaim_no_expiry_destination_passes` | tesSUCCESS | verified |
| C22 | `src/xrpld/app/tx/detail/CancelCheck.cpp:56-68`; `preclaim_no_expiry_third_party_no_permission` | tecNO_PERMISSION | verified |
| C23 | `src/xrpld/app/tx/detail/CancelCheck.cpp:56-63`; `preclaim_unexpired_source_passes` | tesSUCCESS | verified |
| C24 | `src/xrpld/app/tx/detail/CancelCheck.cpp:56-63`; `preclaim_unexpired_destination_passes` | tesSUCCESS | verified |
| C25 | `src/xrpld/app/tx/detail/CancelCheck.cpp:56-68`; `preclaim_unexpired_third_party_no_permission` | tecNO_PERMISSION | verified |
| C26 | `src/xrpld/app/tx/detail/CancelCheck.cpp:56-57`; `preclaim_expiry_one_second_after_close_unexpired` | tecNO_PERMISSION (strict <) | verified |
| C27 | `src/xrpld/app/tx/detail/CancelCheck.cpp:56-57`; `preclaim_expiry_equal_close_expired_third_party_passes` | tesSUCCESS (equality is expired) | verified |
| C28 | `src/xrpld/app/tx/detail/CancelCheck.cpp:56-57`; `preclaim_expiry_one_before_close_expired_third_party` | tesSUCCESS | verified |
| C29 | `src/xrpld/app/tx/detail/CancelCheck.cpp:56-70`; `preclaim_long_expired_third_party_passes` | tesSUCCESS | verified |
| C30 | `src/xrpld/app/tx/detail/CancelCheck.cpp:56-70`; `preclaim_expired_source_passes` | tesSUCCESS | verified |
| C31 | `src/xrpld/app/tx/detail/CancelCheck.cpp:56-70`; `preclaim_expired_destination_passes` | tesSUCCESS | verified |
| C32 | `src/xrpld/app/tx/detail/CancelCheck.cpp:61-63`; `preclaim_self_check_no_expiry_actor_passes` | tesSUCCESS | verified |
| C33 | `src/xrpld/app/tx/detail/CancelCheck.cpp:61-68`; `preclaim_self_check_no_expiry_third_party_blocked` | tecNO_PERMISSION | verified |
| C34 | `src/xrpld/app/tx/detail/CancelCheck.cpp:56-70`; `preclaim_self_check_expired_third_party_passes` | tesSUCCESS | verified |
| C35 | `src/xrpld/app/tx/detail/CancelCheck.cpp:50-57`; `preclaim_expiry_zero_expired_third_party_passes` | tesSUCCESS | verified |
| C36 | `src/xrpld/app/tx/detail/CancelCheck.cpp:56-57`; `preclaim_expiry_zero_close_zero_expired` | tesSUCCESS (0 < 0 false) | verified |
| C37 | `src/xrpld/app/tx/detail/CancelCheck.cpp:56-68`; `preclaim_close_zero_expiry_one_unexpired_blocked` | tecNO_PERMISSION | verified |
| C38 | `src/xrpld/app/tx/detail/CancelCheck.cpp:76-82`; `apply_missing_entry_tec_no_entry_no_effects` | tecNO_ENTRY, no effects | verified |
| C39 | `src/xrpld/app/tx/detail/CancelCheck.cpp:90-120`; `apply_distinct_src_dst_success_effects_order` | dst remove, owner remove, count -1, erase | verified |
| C40 | `src/xrpld/app/tx/detail/CancelCheck.cpp:88-90`; `apply_self_check_skips_destination_dir_remove` | no destination dir removal | verified |
| C41 | `src/xrpld/app/tx/detail/CancelCheck.cpp:92-101`; `apply_destination_dir_remove_fail_tef_bad_ledger` | tefBAD_LEDGER | verified |
| C42 | `src/xrpld/app/tx/detail/CancelCheck.cpp:92-112`; `apply_destination_fail_precedes_owner_and_erase` | no owner removal, count, or erase | verified |
| C43 | `src/xrpld/app/tx/detail/CancelCheck.cpp:102-112`; `apply_owner_dir_remove_fail_tef_bad_ledger` | tefBAD_LEDGER | verified |
| C44 | `src/xrpld/app/tx/detail/CancelCheck.cpp:90-116`; `apply_owner_fail_after_destination_no_erase_no_count` | dst removed, no count change or erase | verified |
| C45 | `src/xrpld/app/tx/detail/CancelCheck.cpp:114-116`; `apply_owner_count_decremented_by_one` | owner count 5 to 4 | verified |
| C46 | `src/xrpld/app/tx/detail/CancelCheck.cpp:114-116`; `apply_owner_count_one_to_zero` | owner count 1 to 0 | verified |
| C47 | `src/libxrpl/ledger/View.cpp:679-692`; `apply_owner_count_zero_confined_zero` | count confines to 0, tesSUCCESS | verified |
| C48 | `src/libxrpl/ledger/View.cpp:1117-1118; src/xrpld/app/tx/detail/CancelCheck.cpp:116-120`; `apply_missing_source_account_count_noop_still_erases` | count no-op, erase, tesSUCCESS | verified |
| C49 | `src/xrpld/app/tx/detail/CancelCheck.cpp:74-121`; `apply_no_transfer_effect` | no transfer effect | verified |
| C50 | `src/xrpld/app/tx/detail/CancelCheck.cpp:114-116`; `apply_no_destination_count_change` | only source count adjusted | verified |
| C51 | `src/xrpld/app/tx/detail/CancelCheck.cpp:118-120`; `apply_erases_check_entry` | check entry erased | verified |
| C52 | `src/xrpld/app/tx/detail/Transactor.h:416-420`; `flow_gate_off_no_effects` | temDISABLED, no effects | verified |
| C53 | `src/xrpld/app/tx/detail/Transactor.cpp:87-93`; `flow_invalid_flag_no_effects` | temINVALID_FLAG, no effects | verified |
| C54 | `src/xrpld/app/tx/detail/CancelCheck.cpp:62-68`; `flow_third_party_unexpired_blocked_before_apply` | tecNO_PERMISSION, no effects | verified |
| C55 | `src/xrpld/app/tx/detail/CancelCheck.cpp:56-70; src/xrpld/app/tx/detail/CancelCheck.cpp:90-120`; `flow_third_party_expired_full_success` | tesSUCCESS, full apply | verified |
| C56 | `src/xrpld/app/tx/detail/CancelCheck.cpp:61-63; src/xrpld/app/tx/detail/CancelCheck.cpp:90-120`; `flow_source_unexpired_full_success` | tesSUCCESS, full apply | verified |
| C57 | `src/xrpld/app/tx/detail/CancelCheck.cpp:56-63; src/xrpld/app/tx/detail/CancelCheck.cpp:90-120`; `flow_destination_no_expiry_full_success` | tesSUCCESS, full apply | verified |
| C58 | `src/xrpld/app/tx/detail/CancelCheck.cpp:74-121`; `never_creates_or_modifies_check_fields` | no create or field-write effect | verified |
