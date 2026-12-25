#!/usr/bin/env python3
"""Synthetic branch model of CancelCheck (CheckCancel) at a pinned commit.

This harness is synthetic: it does NOT execute postfiatd, does not build or
link any upstream code, and observes no ledger. It mirrors, in pure Python
(standard library only), the branch order read from the pinned source:
feature gate and base flag mask in generic preflight, the transactor's own
preflight (which unconditionally succeeds), the transactor's preclaim
(entry existence, then expiry/permission), and doApply directory removal,
owner-count adjustment, and entry erasure. Result strings are the TER names
used by that source; one label ("format_rejected") is a modelling label for
a path where the source produces no TER at all, and is marked as such in
the report.
"""

import hashlib
import json
import sys

PIN = "0085a1ff885d6a446369cf73a4430f75af22be55"

TF_FULLY_CANONICAL_SIG = 0x80000000
TF_INNER_BATCH_TXN = 0x40000000
TF_IMMEDIATE_OR_CANCEL = 0x00020000
TF_UNIVERSAL = TF_FULLY_CANONICAL_SIG | TF_INNER_BATCH_TXN
# No getFlagsMask override: base returns tfUniversalMask = ~tfUniversal.
UNIVERSAL_MASK = (~TF_UNIVERSAL) & 0xFFFFFFFF

SRC = "source"
DST = "destination"
THIRD = "third_party"
CLOSE = 800_000_000  # model parent-ledger close time, NetClock seconds

# (field, style) in macro order: the single listed field.
TX_FIELDS = (("sfCheckID", "soeREQUIRED"),)


def format_check(present_fields):
    for name, style in TX_FIELDS:
        if style == "soeREQUIRED" and name not in present_fields:
            return "format_rejected"
    return "format_ok"


def gate(feature_checks):
    if not feature_checks:
        return "temDISABLED"
    return "tesSUCCESS"


def flag_check(flags, feature_batch=True):
    if flags & UNIVERSAL_MASK:
        return "temINVALID_FLAG"
    if flags & TF_INNER_BATCH_TXN and not feature_batch:
        return "temINVALID_FLAG"
    return "tesSUCCESS"


def own_preflight():
    """CancelCheck::preflight: unconditional tesSUCCESS, reads nothing."""
    return "tesSUCCESS"


def preclaim(exists=True, expiry=None, parent_close=CLOSE,
             actor=SRC, src=SRC, dst=DST):
    """CancelCheck::preclaim in source order.

    expiry None means sfExpiration absent. Returns (result, branch).
    The permission branch runs only when there is no expiry or
    parent_close < expiry (strict); at parent_close == expiry the check
    counts as expired and anyone may cancel.
    """
    if not exists:
        return ("tecNO_ENTRY", "no_entry")
    if expiry is None or parent_close < expiry:
        if actor != src and actor != dst:
            return ("tecNO_PERMISSION", "not_expired_third_party")
        return ("tesSUCCESS", "not_expired_party")
    return ("tesSUCCESS", "expired_anyone")


def confine_owner_count(current, adjustment):
    """confineOwnerCount: underflow on a negative adjustment clamps to 0."""
    adjusted = (current + adjustment) & 0xFFFFFFFF
    if adjustment < 0 and adjusted > current:
        return 0
    return adjusted


def do_apply(exists=True, src=SRC, dst=DST, dst_dir_ok=True,
             owner_dir_ok=True, src_account_present=True, owner_count=5):
    """CancelCheck::doApply in source order.

    Returns (result, effects, owner_count_after). Effects name each ledger
    mutation step in order; the destination directory removal is skipped
    for a self-written check (src == dst). adjustOwnerCount is a no-op
    when the source account entry cannot be peeked, and doApply still
    erases the check and succeeds. No value transfer step exists.
    """
    if not exists:
        return ("tecNO_ENTRY", (), owner_count)
    effects = []
    if src != dst:
        if not dst_dir_ok:
            return ("tefBAD_LEDGER",
                    tuple(effects + ["dir_remove_destination_failed"]),
                    owner_count)
        effects.append("dir_remove_destination")
    if not owner_dir_ok:
        return ("tefBAD_LEDGER",
                tuple(effects + ["dir_remove_owner_failed"]), owner_count)
    effects.append("dir_remove_owner")
    if src_account_present:
        owner_count = confine_owner_count(owner_count, -1)
        effects.append("owner_count_minus_1")
    else:
        effects.append("owner_count_noop_missing_account")
    effects.append("erase_check")
    return ("tesSUCCESS", tuple(effects), owner_count)


def flow(feature=True, flags=0, feature_batch=True, **kw):
    """Gate, flag mask, own preflight, preclaim, then doApply."""
    result = gate(feature)
    if result != "tesSUCCESS":
        return (result, ())
    result = flag_check(flags, feature_batch)
    if result != "tesSUCCESS":
        return (result, ())
    result = own_preflight()
    if result != "tesSUCCESS":
        return (result, ())
    apply_kw = {}
    for key in ("dst_dir_ok", "owner_dir_ok", "src_account_present",
                "owner_count"):
        if key in kw:
            apply_kw[key] = kw.pop(key)
    result, _branch = preclaim(**kw)
    if result != "tesSUCCESS":
        return (result, ())
    result, effects, _count = do_apply(
        exists=kw.get("exists", True), src=kw.get("src", SRC),
        dst=kw.get("dst", DST), **apply_kw)
    return (result, effects)


def check(case, detail, condition):
    return {"case": case, "detail": detail, "pass": bool(condition)}


def run_cases():
    cases = []
    add = cases.append

    # Format, feature gate, flags.
    add(check("format_required_checkid_present",
              "sfCheckID present: format ok",
              format_check({"sfCheckID"}) == "format_ok"))
    add(check("format_missing_checkid_rejected",
              "sfCheckID absent: construction rejects, no TER",
              format_check(set()) == "format_rejected"))
    add(check("format_single_field_no_optional",
              "macro lists exactly one field, soeREQUIRED, no optional",
              TX_FIELDS == (("sfCheckID", "soeREQUIRED"),)))
    add(check("gate_checks_off_tem_disabled",
              "featureChecks off -> temDISABLED",
              gate(False) == "temDISABLED"))
    add(check("gate_off_precedes_invalid_flag",
              "gate off plus invalid flag -> temDISABLED, flag not reached",
              flow(feature=False, flags=0x1)[0] == "temDISABLED"))
    add(check("gate_off_precedes_missing_entry",
              "gate off plus missing check entry -> temDISABLED",
              flow(feature=False, exists=False)[0] == "temDISABLED"))
    add(check("flags_zero_pass_base_mask",
              "flags=0 passes the base tfUniversalMask check",
              flag_check(0) == "tesSUCCESS"))
    add(check("flags_canonical_sig_pass",
              "tfFullyCanonicalSig alone passes the base mask check",
              flag_check(TF_FULLY_CANONICAL_SIG) == "tesSUCCESS"))
    add(check("flags_inner_batch_without_batch_feature_invalid",
              "tfInnerBatchTxn with featureBatch off -> temINVALID_FLAG",
              flag_check(TF_INNER_BATCH_TXN, False) == "temINVALID_FLAG"))
    add(check("flags_inner_batch_with_batch_feature_passes",
              "tfInnerBatchTxn with featureBatch on passes flag checks",
              flag_check(TF_INNER_BATCH_TXN, True) == "tesSUCCESS"))
    add(check("flags_both_universal_pass_mask",
              "both universal bits together pass when featureBatch on",
              flag_check(TF_UNIVERSAL, True) == "tesSUCCESS"))
    add(check("flags_low_bit_invalid",
              "flags=0x00000001 -> temINVALID_FLAG",
              flag_check(0x1) == "temINVALID_FLAG"))
    add(check("flags_immediate_or_cancel_invalid",
              "tfImmediateOrCancel (0x00020000) -> temINVALID_FLAG",
              flag_check(TF_IMMEDIATE_OR_CANCEL) == "temINVALID_FLAG"))
    add(check("flags_all_bits_invalid",
              "flags=0xFFFFFFFF -> temINVALID_FLAG",
              flag_check(0xFFFFFFFF) == "temINVALID_FLAG"))

    # Own preflight: proven absence of checks.
    add(check("preflight_own_always_success",
              "own preflight returns tesSUCCESS unconditionally",
              own_preflight() == "tesSUCCESS"))
    add(check("preflight_own_ignores_existence_and_actor",
              "own preflight does not read entry, actor, or expiry",
              flow(exists=True, actor=THIRD, expiry=None)[0]
              == "tecNO_PERMISSION"
              and own_preflight() == "tesSUCCESS"))

    # Preclaim: existence first.
    add(check("preclaim_missing_entry_tec_no_entry",
              "no check entry at sfCheckID -> tecNO_ENTRY",
              preclaim(exists=False)[0] == "tecNO_ENTRY"))
    add(check("preclaim_missing_precedes_permission",
              "missing entry wins over third-party permission outcome",
              preclaim(exists=False, actor=THIRD, expiry=None)[1]
              == "no_entry"))
    add(check("preclaim_missing_precedes_expiry_logic",
              "missing entry wins even with long-expired parameters",
              preclaim(exists=False, actor=THIRD,
                       expiry=CLOSE - 1000)[0] == "tecNO_ENTRY"))

    # Preclaim: no expiry.
    add(check("preclaim_no_expiry_source_passes",
              "no sfExpiration, actor is check source -> tesSUCCESS",
              preclaim(expiry=None, actor=SRC)[0] == "tesSUCCESS"))
    add(check("preclaim_no_expiry_destination_passes",
              "no sfExpiration, actor is destination -> tesSUCCESS",
              preclaim(expiry=None, actor=DST)[0] == "tesSUCCESS"))
    add(check("preclaim_no_expiry_third_party_no_permission",
              "no sfExpiration, third party -> tecNO_PERMISSION",
              preclaim(expiry=None, actor=THIRD)[0] == "tecNO_PERMISSION"))

    # Preclaim: unexpired.
    add(check("preclaim_unexpired_source_passes",
              "expiry after parent close, source -> tesSUCCESS",
              preclaim(expiry=CLOSE + 100, actor=SRC)[0] == "tesSUCCESS"))
    add(check("preclaim_unexpired_destination_passes",
              "expiry after parent close, destination -> tesSUCCESS",
              preclaim(expiry=CLOSE + 100, actor=DST)[0] == "tesSUCCESS"))
    add(check("preclaim_unexpired_third_party_no_permission",
              "expiry after parent close, third party -> tecNO_PERMISSION",
              preclaim(expiry=CLOSE + 100, actor=THIRD)[0]
              == "tecNO_PERMISSION"))
    add(check("preclaim_expiry_one_second_after_close_unexpired",
              "expiry = parentClose+1 is still unexpired (strict <)",
              preclaim(expiry=CLOSE + 1, actor=THIRD)[0]
              == "tecNO_PERMISSION"))

    # Preclaim: expired, boundary inclusive.
    add(check("preclaim_expiry_equal_close_expired_third_party_passes",
              "expiry = parentClose counts expired: third party passes",
              preclaim(expiry=CLOSE, actor=THIRD)
              == ("tesSUCCESS", "expired_anyone")))
    add(check("preclaim_expiry_one_before_close_expired_third_party",
              "expiry = parentClose-1: third party passes",
              preclaim(expiry=CLOSE - 1, actor=THIRD)[0] == "tesSUCCESS"))
    add(check("preclaim_long_expired_third_party_passes",
              "expiry far before parent close: third party passes",
              preclaim(expiry=1, actor=THIRD)[0] == "tesSUCCESS"))
    add(check("preclaim_expired_source_passes",
              "expired check, source -> tesSUCCESS",
              preclaim(expiry=CLOSE - 1, actor=SRC)[0] == "tesSUCCESS"))
    add(check("preclaim_expired_destination_passes",
              "expired check, destination -> tesSUCCESS",
              preclaim(expiry=CLOSE - 1, actor=DST)[0] == "tesSUCCESS"))

    # Preclaim: self-written check and zero-time edges.
    add(check("preclaim_self_check_no_expiry_actor_passes",
              "src == dst == actor, no expiry -> tesSUCCESS",
              preclaim(expiry=None, actor=SRC, src=SRC, dst=SRC)[0]
              == "tesSUCCESS"))
    add(check("preclaim_self_check_no_expiry_third_party_blocked",
              "src == dst, third party, no expiry -> tecNO_PERMISSION",
              preclaim(expiry=None, actor=THIRD, src=SRC, dst=SRC)[0]
              == "tecNO_PERMISSION"))
    add(check("preclaim_self_check_expired_third_party_passes",
              "src == dst, expired, third party -> tesSUCCESS",
              preclaim(expiry=CLOSE - 1, actor=THIRD, src=SRC, dst=SRC)[0]
              == "tesSUCCESS"))
    add(check("preclaim_expiry_zero_expired_third_party_passes",
              "sfExpiration present as 0, parentClose > 0: expired",
              preclaim(expiry=0, actor=THIRD)[0] == "tesSUCCESS"))
    add(check("preclaim_expiry_zero_close_zero_expired",
              "expiry 0 and parentClose 0: 0 < 0 false, so expired",
              preclaim(expiry=0, parent_close=0, actor=THIRD)[0]
              == "tesSUCCESS"))
    add(check("preclaim_close_zero_expiry_one_unexpired_blocked",
              "parentClose 0, expiry 1: unexpired, third party blocked",
              preclaim(expiry=1, parent_close=0, actor=THIRD)[0]
              == "tecNO_PERMISSION"))

    # doApply.
    add(check("apply_missing_entry_tec_no_entry_no_effects",
              "entry gone at apply -> tecNO_ENTRY, no effects",
              do_apply(exists=False) == ("tecNO_ENTRY", (), 5)))
    add(check("apply_distinct_src_dst_success_effects_order",
              "dst dir remove, owner dir remove, count -1, erase, in order",
              do_apply() == ("tesSUCCESS",
                             ("dir_remove_destination", "dir_remove_owner",
                              "owner_count_minus_1", "erase_check"), 4)))
    add(check("apply_self_check_skips_destination_dir_remove",
              "src == dst: no destination dir removal, rest unchanged",
              do_apply(src=SRC, dst=SRC)[1]
              == ("dir_remove_owner", "owner_count_minus_1", "erase_check")))
    add(check("apply_destination_dir_remove_fail_tef_bad_ledger",
              "destination dirRemove false -> tefBAD_LEDGER",
              do_apply(dst_dir_ok=False)[0] == "tefBAD_LEDGER"))
    add(check("apply_destination_fail_precedes_owner_and_erase",
              "destination failure: no owner removal, count, or erase",
              do_apply(dst_dir_ok=False)[1]
              == ("dir_remove_destination_failed",)
              and do_apply(dst_dir_ok=False)[2] == 5))
    add(check("apply_owner_dir_remove_fail_tef_bad_ledger",
              "owner dirRemove false -> tefBAD_LEDGER",
              do_apply(owner_dir_ok=False)[0] == "tefBAD_LEDGER"))
    add(check("apply_owner_fail_after_destination_no_erase_no_count",
              "owner failure after dst removal: no count change or erase",
              do_apply(owner_dir_ok=False)[1]
              == ("dir_remove_destination", "dir_remove_owner_failed")
              and do_apply(owner_dir_ok=False)[2] == 5))
    add(check("apply_owner_count_decremented_by_one",
              "source owner count 5 -> 4",
              do_apply(owner_count=5)[2] == 4))
    add(check("apply_owner_count_one_to_zero",
              "source owner count 1 -> 0",
              do_apply(owner_count=1)[2] == 0))
    add(check("apply_owner_count_zero_confined_zero",
              "source owner count 0 with -1 confines to 0, still succeeds",
              do_apply(owner_count=0)[0] == "tesSUCCESS"
              and do_apply(owner_count=0)[2] == 0))
    add(check("apply_missing_source_account_count_noop_still_erases",
              "source account entry absent: count step no-ops, erase runs",
              do_apply(src_account_present=False)[0] == "tesSUCCESS"
              and "owner_count_noop_missing_account"
              in do_apply(src_account_present=False)[1]
              and do_apply(src_account_present=False)[1][-1]
              == "erase_check"))
    add(check("apply_no_transfer_effect",
              "no effect moves value to source, destination, or actor",
              not any("transfer" in e or "pay" in e or "balance" in e
                      for e in do_apply()[1])))
    add(check("apply_no_destination_count_change",
              "only the source owner count is adjusted, never destination",
              do_apply()[1].count("owner_count_minus_1") == 1
              and not any("destination_count" in e for e in do_apply()[1])))
    add(check("apply_erases_check_entry",
              "final effect erases the check entry itself",
              do_apply()[1][-1] == "erase_check"))

    # Full flow and negative space.
    add(check("flow_gate_off_no_effects",
              "temDISABLED propagates with no effects",
              flow(feature=False) == ("temDISABLED", ())))
    add(check("flow_invalid_flag_no_effects",
              "temINVALID_FLAG propagates with no effects",
              flow(flags=TF_IMMEDIATE_OR_CANCEL)
              == ("temINVALID_FLAG", ())))
    add(check("flow_third_party_unexpired_blocked_before_apply",
              "third party, unexpired: tecNO_PERMISSION, no apply effects",
              flow(actor=THIRD, expiry=CLOSE + 100)
              == ("tecNO_PERMISSION", ())))
    add(check("flow_third_party_expired_full_success",
              "third party, expired: full apply sequence succeeds",
              flow(actor=THIRD, expiry=CLOSE - 1)[0] == "tesSUCCESS"
              and flow(actor=THIRD, expiry=CLOSE - 1)[1][-1]
              == "erase_check"))
    add(check("flow_source_unexpired_full_success",
              "source, unexpired: full apply sequence succeeds",
              flow(actor=SRC, expiry=CLOSE + 100)[0] == "tesSUCCESS"))
    add(check("flow_destination_no_expiry_full_success",
              "destination, no expiry: full apply sequence succeeds",
              flow(actor=DST, expiry=None)[0] == "tesSUCCESS"))
    add(check("never_creates_or_modifies_check_fields",
              "no effect creates a check or writes its fields",
              not any("create" in e or "set_" in e or "update_check" in e
                      for e in do_apply()[1] + do_apply(src=SRC, dst=SRC)[1])))

    return cases


def main():
    results = run_cases()
    passed = sum(1 for r in results if r["pass"])
    total = len(results)
    compact = json.dumps(results, sort_keys=True, separators=(",", ":"))
    digest = hashlib.sha256(compact.encode("utf-8")).hexdigest()
    payload = {
        "pin": PIN,
        "passed": passed,
        "total": total,
        "overall_pass": passed == total,
        "digest": digest,
        "cases": results,
    }
    sys.stdout.write(json.dumps(payload, sort_keys=True, indent=2) + "\n")
    if passed == total:
        sys.stderr.write(
            "HARNESS PASS: %d/%d cases passed\n" % (passed, total))
    else:
        sys.stderr.write(
            "HARNESS FAIL: %d/%d cases passed\n" % (passed, total))
    sys.stderr.write("digest: %s\n" % digest)
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
