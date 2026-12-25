#!/usr/bin/env python3
"""Synthetic branch model of CreateCheck (CheckCreate) at a pinned commit.

This harness is synthetic: it does NOT execute postfiatd, does not build or
link any upstream code, and observes no ledger. It mirrors, in pure Python
(standard library only), the branch order read from the pinned source:
feature gate and base flag mask in generic preflight, the transactor's own
preflight, generic preclaim checks, the transactor's preclaim (destination
existence, disallow-incoming, pseudo-account, destination tag, freeze
checks, expiration), and doApply effects (reserve, check entry fields,
directory inserts, owner count). Result strings are the TER names used by
that source; one label ("format_rejected") is a modelling label for a path
where the source produces no TER at all, and is marked as such in the
report.
"""

import hashlib
import json
import sys

PIN = "0085a1ff885d6a446369cf73a4430f75af22be55"

TF_FULLY_CANONICAL_SIG = 0x80000000
TF_INNER_BATCH_TXN = 0x40000000
TF_UNIVERSAL = TF_FULLY_CANONICAL_SIG | TF_INNER_BATCH_TXN
# No getFlagsMask override: base returns tfUniversalMask = ~tfUniversal.
UNIVERSAL_MASK = (~TF_UNIVERSAL) & 0xFFFFFFFF

# STAmount::cMaxNativeN; isLegalNet caps a native mantissa at this value.
C_MAX_NATIVE_N = 100_000_000_000_000_000

# (field, style) in macro order.
TX_FIELDS = (
    ("sfDestination", "soeREQUIRED"),
    ("sfSendMax", "soeREQUIRED"),
    ("sfExpiration", "soeOPTIONAL"),
    ("sfDestinationTag", "soeOPTIONAL"),
    ("sfInvoiceID", "soeOPTIONAL"),
)

# Model clock: parent close time in seconds since the Ripple epoch, the
# same units sfExpiration carries.
PARENT_CLOSE = 800_000_000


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


def own_preflight(account="alice", destination="bob", send_max=10,
                  native=True, bad_currency=False, expiration=None):
    """CreateCheck::preflight in source order.

    send_max is the signed mantissa-like value; a native amount above
    C_MAX_NATIVE_N is not legal net. expiration None = field absent.
    """
    if account == destination:
        return "temREDUNDANT"
    legal_net = (not native) or (send_max <= C_MAX_NATIVE_N)
    if not legal_net or send_max <= 0:
        return "temBAD_AMOUNT"
    if bad_currency:
        return "temBAD_CURRENCY"
    if expiration is not None and expiration == 0:
        return "temBAD_EXPIRATION"
    return "tesSUCCESS"


def preclaim(dst_exists=True, disallow_feature=True, disallow_flag=False,
             pseudo=False, require_dest_tag=False, dst_tag_present=False,
             native=True, global_frozen=False,
             src_id=10, issuer_id=20, dst_id=30,
             src_line_exists=True, src_line_flags=(),
             dst_line_exists=True, dst_line_flags=(),
             expiration=None, parent_close=PARENT_CLOSE):
    """CreateCheck::preclaim in source order.

    Account ids are plain integers so the freeze side selection
    (issuer > src, dst > issuer) is modelled with its real comparisons.
    Line flags are the set of freeze sides present on that trust line,
    drawn from {"low", "high"}. Returns (result, branch) so that two
    branches sharing one TER stay distinguishable in ordering cases.
    """
    if not dst_exists:
        return ("tecNO_DST", "no_dst")
    if disallow_feature and disallow_flag:
        return ("tecNO_PERMISSION", "disallow_incoming_check")
    if pseudo:
        return ("tecNO_PERMISSION", "pseudo_account")
    if require_dest_tag and not dst_tag_present:
        return ("tecDST_TAG_NEEDED", "dst_tag_needed")
    if not native:
        if global_frozen:
            return ("tecFROZEN", "global_frozen")
        if issuer_id != src_id:
            side = "high" if issuer_id > src_id else "low"
            if src_line_exists and side in src_line_flags:
                return ("tecFROZEN", "src_line_frozen")
        if issuer_id != dst_id:
            side = "high" if dst_id > issuer_id else "low"
            if dst_line_exists and side in dst_line_flags:
                return ("tecFROZEN", "dst_line_frozen")
    if expiration is not None and parent_close >= expiration:
        return ("tecEXPIRED", "expired")
    return ("tesSUCCESS", "ok")


def do_apply(account_exists=True, prior_balance=10**12, owner_count=1,
             reserve_base=10_000_000, reserve_inc=2_000_000,
             same_account=False, dst_dir_ok=True, owner_dir_ok=True,
             source_tag=False, dst_tag=False, invoice_id=False,
             expiration=False):
    """CreateCheck::doApply in source order.

    Returns (result, effects) with effects in the order the source
    performs them: reserve compare, field writes, insert, destination
    directory, owner directory, owner-count adjustment.
    """
    effects = []
    if not account_exists:
        return ("tefINTERNAL", tuple(effects))
    reserve = reserve_base + (owner_count + 1) * reserve_inc
    effects.append("reserve_for_owner_count_plus_1:%d" % reserve)
    if prior_balance < reserve:
        return ("tecINSUFFICIENT_RESERVE", tuple(effects))
    effects.append("set_account")
    effects.append("set_destination")
    effects.append("set_sequence_from_seq_value")
    effects.append("set_send_max")
    if source_tag:
        effects.append("set_source_tag")
    if dst_tag:
        effects.append("set_destination_tag")
    if invoice_id:
        effects.append("set_invoice_id")
    if expiration:
        effects.append("set_expiration")
    effects.append("insert_check")
    if not same_account:
        if not dst_dir_ok:
            return ("tecDIR_FULL", tuple(effects))
        effects.append("dst_dir_insert")
        effects.append("set_destination_node")
    if not owner_dir_ok:
        return ("tecDIR_FULL", tuple(effects))
    effects.append("owner_dir_insert")
    effects.append("set_owner_node")
    effects.append("owner_count_plus_1")
    return ("tesSUCCESS", tuple(effects))


def apply_flow(feature_checks=True, flags=0, feature_batch=True,
               preflight_kw=None, preclaim_kw=None, apply_kw=None):
    """Generic order: gate, flags, own preflight, preclaim, doApply."""
    result = gate(feature_checks)
    if result != "tesSUCCESS":
        return (result, ())
    result = flag_check(flags, feature_batch)
    if result != "tesSUCCESS":
        return (result, ())
    result = own_preflight(**(preflight_kw or {}))
    if result != "tesSUCCESS":
        return (result, ())
    result, _branch = preclaim(**(preclaim_kw or {}))
    if result != "tesSUCCESS":
        return (result, ())
    return do_apply(**(apply_kw or {}))


def check(name, detail, ok):
    return {"case": name, "detail": detail, "pass": bool(ok)}


def run_cases():
    cases = []

    def add(case):
        cases.append(case)

    required = {"sfDestination", "sfSendMax"}

    # Format, gate, flags.
    add(check("format_required_fields_present",
              "two soeREQUIRED fields present: format ok",
              format_check(required) == "format_ok"))
    add(check("format_missing_destination_rejected",
              "sfDestination absent: construction rejects, no TER",
              format_check({"sfSendMax"}) == "format_rejected"))
    add(check("gate_checks_off_tem_disabled",
              "featureChecks off -> temDISABLED",
              gate(False) == "temDISABLED"))
    add(check("gate_off_precedes_invalid_flag_and_self",
              "gate off plus invalid flag and self destination -> "
              "temDISABLED, later stages not reached",
              apply_flow(feature_checks=False, flags=1,
                         preflight_kw={"destination": "alice"})[0]
              == "temDISABLED"))
    add(check("flags_zero_pass_base_mask",
              "flags 0 pass the base tfUniversalMask",
              flag_check(0) == "tesSUCCESS"))
    add(check("flags_canonical_sig_pass",
              "tfFullyCanonicalSig alone passes the base mask",
              flag_check(TF_FULLY_CANONICAL_SIG) == "tesSUCCESS"))
    add(check("flags_inner_batch_without_batch_feature_invalid",
              "tfInnerBatchTxn set, featureBatch off -> temINVALID_FLAG",
              flag_check(TF_INNER_BATCH_TXN, feature_batch=False)
              == "temINVALID_FLAG"))
    add(check("flags_inner_batch_with_batch_feature_pass",
              "tfInnerBatchTxn set, featureBatch on -> flag stage passes",
              flag_check(TF_INNER_BATCH_TXN, feature_batch=True)
              == "tesSUCCESS"))
    add(check("flags_low_bit_invalid",
              "flag bit 0x00000001 intersects the mask -> temINVALID_FLAG",
              flag_check(0x00000001) == "temINVALID_FLAG"))
    # Own preflight.
    add(check("preflight_self_destination_tem_redundant",
              "sfAccount == sfDestination -> temREDUNDANT",
              own_preflight(destination="alice") == "temREDUNDANT"))
    add(check("preflight_self_precedes_bad_amount",
              "self destination plus zero SendMax -> temREDUNDANT first",
              own_preflight(destination="alice", send_max=0)
              == "temREDUNDANT"))
    add(check("preflight_zero_send_max_tem_bad_amount",
              "SendMax signum zero -> temBAD_AMOUNT",
              own_preflight(send_max=0) == "temBAD_AMOUNT"))
    add(check("preflight_negative_send_max_tem_bad_amount",
              "SendMax negative -> temBAD_AMOUNT",
              own_preflight(send_max=-5) == "temBAD_AMOUNT"))
    add(check("preflight_native_above_max_tem_bad_amount",
              "native mantissa above cMaxNativeN is not legal net -> "
              "temBAD_AMOUNT",
              own_preflight(send_max=C_MAX_NATIVE_N + 1)
              == "temBAD_AMOUNT"))
    add(check("preflight_native_at_max_passes",
              "native mantissa exactly cMaxNativeN is legal net and "
              "positive -> tesSUCCESS",
              own_preflight(send_max=C_MAX_NATIVE_N) == "tesSUCCESS"))
    add(check("preflight_non_native_large_passes_amount_stage",
              "isLegalNet is true for any non-native amount, so a large "
              "issued amount passes the amount stage",
              own_preflight(send_max=C_MAX_NATIVE_N + 1, native=False)
              == "tesSUCCESS"))
    add(check("preflight_bad_currency_tem_bad_currency",
              "SendMax currency is badCurrency -> temBAD_CURRENCY",
              own_preflight(bad_currency=True) == "temBAD_CURRENCY"))
    add(check("preflight_bad_amount_precedes_bad_currency",
              "zero SendMax in bad currency -> temBAD_AMOUNT first",
              own_preflight(send_max=0, bad_currency=True)
              == "temBAD_AMOUNT"))
    add(check("preflight_expiration_zero_tem_bad_expiration",
              "sfExpiration present and zero -> temBAD_EXPIRATION",
              own_preflight(expiration=0) == "temBAD_EXPIRATION"))
    add(check("preflight_expiration_absent_passes",
              "sfExpiration absent passes own preflight",
              own_preflight(expiration=None) == "tesSUCCESS"))
    add(check("preflight_expiration_one_passes",
              "sfExpiration 1 is nonzero, so own preflight passes; "
              "expiry against close time is a preclaim matter",
              own_preflight(expiration=1) == "tesSUCCESS"))
    add(check("preflight_bad_currency_precedes_expiration_zero",
              "bad currency plus zero expiration -> temBAD_CURRENCY first",
              own_preflight(bad_currency=True, expiration=0)
              == "temBAD_CURRENCY"))

    # Preclaim: destination checks.
    add(check("preclaim_no_dst_tec_no_dst",
              "destination account entry absent -> tecNO_DST",
              preclaim(dst_exists=False)[0] == "tecNO_DST"))
    add(check("preclaim_no_dst_precedes_disallow",
              "absent destination plus disallow flag -> tecNO_DST first",
              preclaim(dst_exists=False, disallow_flag=True)
              == ("tecNO_DST", "no_dst")))
    add(check("preclaim_disallow_incoming_tec_no_permission",
              "featureDisallowIncoming on and lsfDisallowIncomingCheck "
              "set -> tecNO_PERMISSION",
              preclaim(disallow_flag=True)
              == ("tecNO_PERMISSION", "disallow_incoming_check")))
    add(check("preclaim_disallow_flag_without_feature_passes",
              "disallow flag set but featureDisallowIncoming off -> "
              "check skipped, tesSUCCESS",
              preclaim(disallow_feature=False, disallow_flag=True)[0]
              == "tesSUCCESS"))
    add(check("preclaim_pseudo_destination_tec_no_permission",
              "pseudo-account destination -> tecNO_PERMISSION, not "
              "amendment gated in this transactor",
              preclaim(pseudo=True)
              == ("tecNO_PERMISSION", "pseudo_account")))
    add(check("preclaim_disallow_precedes_pseudo",
              "disallow and pseudo both hold -> disallow branch fires "
              "first (same TER, branch distinguishes)",
              preclaim(disallow_flag=True, pseudo=True)[1]
              == "disallow_incoming_check"))
    add(check("preclaim_require_dest_tag_missing",
              "lsfRequireDestTag set, no sfDestinationTag -> "
              "tecDST_TAG_NEEDED",
              preclaim(require_dest_tag=True)[0] == "tecDST_TAG_NEEDED"))
    add(check("preclaim_require_dest_tag_present_passes",
              "lsfRequireDestTag set, sfDestinationTag present (value "
              "not examined) -> tesSUCCESS",
              preclaim(require_dest_tag=True, dst_tag_present=True)[0]
              == "tesSUCCESS"))
    add(check("preclaim_pseudo_precedes_tag_needed",
              "pseudo destination plus missing required tag -> "
              "tecNO_PERMISSION first",
              preclaim(pseudo=True, require_dest_tag=True)[0]
              == "tecNO_PERMISSION"))

    # Preclaim: freeze checks.
    add(check("preclaim_native_send_max_skips_freeze",
              "native SendMax skips the whole freeze block even with "
              "global freeze modelled on",
              preclaim(native=True, global_frozen=True)[0]
              == "tesSUCCESS"))
    add(check("preclaim_global_frozen_iou_tec_frozen",
              "issued SendMax, issuer globally frozen -> tecFROZEN",
              preclaim(native=False, global_frozen=True)
              == ("tecFROZEN", "global_frozen")))
    add(check("preclaim_global_frozen_precedes_src_line",
              "global freeze plus frozen source line -> global branch "
              "first (same TER, branch distinguishes)",
              preclaim(native=False, global_frozen=True,
                       src_line_flags=("high",))[1] == "global_frozen"))
    add(check("preclaim_src_line_frozen_issuer_high_side",
              "issuer id above source id: lsfHighFreeze on the source "
              "line -> tecFROZEN",
              preclaim(native=False, src_id=10, issuer_id=20,
                       src_line_flags=("high",))
              == ("tecFROZEN", "src_line_frozen")))
    add(check("preclaim_src_line_frozen_issuer_low_side",
              "issuer id below source id: lsfLowFreeze on the source "
              "line -> tecFROZEN",
              preclaim(native=False, src_id=20, issuer_id=10,
                       src_line_flags=("low",))
              == ("tecFROZEN", "src_line_frozen")))
    add(check("preclaim_src_line_wrong_side_flag_passes",
              "only the opposite freeze side set on the source line -> "
              "tesSUCCESS",
              preclaim(native=False, src_id=10, issuer_id=20,
                       src_line_flags=("low",))[0] == "tesSUCCESS"))
    add(check("preclaim_src_line_absent_passes",
              "no source trust line for the currency is allowed -> "
              "tesSUCCESS",
              preclaim(native=False, src_line_exists=False,
                       src_line_flags=("high",))[0] == "tesSUCCESS"))
    add(check("preclaim_src_is_issuer_skips_src_line",
              "source is the issuer: source-line check skipped even "
              "with the freeze side set",
              preclaim(native=False, src_id=20, issuer_id=20,
                       dst_id=30, src_line_flags=("high",))[0]
              == "tesSUCCESS"))
    add(check("preclaim_dst_line_frozen_dst_high_side",
              "destination id above issuer id: lsfHighFreeze on the "
              "destination line -> tecFROZEN",
              preclaim(native=False, issuer_id=20, dst_id=30,
                       dst_line_flags=("high",))
              == ("tecFROZEN", "dst_line_frozen")))
    add(check("preclaim_dst_line_frozen_dst_low_side",
              "destination id below issuer id: lsfLowFreeze on the "
              "destination line -> tecFROZEN",
              preclaim(native=False, issuer_id=20, dst_id=10,
                       src_id=5, dst_line_flags=("low",))
              == ("tecFROZEN", "dst_line_frozen")))
    add(check("preclaim_dst_is_issuer_skips_dst_line",
              "destination is the issuer: destination-line check "
              "skipped even with the freeze side set",
              preclaim(native=False, src_id=10, issuer_id=20,
                       dst_id=20, dst_line_flags=("high",))[0]
              == "tesSUCCESS"))
    add(check("preclaim_src_frozen_precedes_dst_frozen",
              "both lines frozen on their checked sides -> source "
              "branch first (same TER, branch distinguishes)",
              preclaim(native=False, src_line_flags=("high",),
                       dst_line_flags=("high",))[1] == "src_line_frozen"))
    add(check("preclaim_tag_needed_precedes_frozen",
              "missing required tag plus globally frozen issued "
              "SendMax -> tecDST_TAG_NEEDED first",
              preclaim(require_dest_tag=True, native=False,
                       global_frozen=True)[0] == "tecDST_TAG_NEEDED"))

    # Preclaim: expiration.
    add(check("preclaim_expired_at_parent_close",
              "sfExpiration equal to parent close time -> tecEXPIRED "
              "(comparison is >=)",
              preclaim(expiration=PARENT_CLOSE)[0] == "tecEXPIRED"))
    add(check("preclaim_expiration_after_close_passes",
              "sfExpiration one second after parent close -> "
              "tesSUCCESS",
              preclaim(expiration=PARENT_CLOSE + 1)[0] == "tesSUCCESS"))
    add(check("preclaim_no_expiration_never_expired",
              "sfExpiration absent: hasExpired is false at any close "
              "time",
              preclaim(expiration=None,
                       parent_close=PARENT_CLOSE + 10**9)[0]
              == "tesSUCCESS"))
    add(check("preclaim_frozen_precedes_expired",
              "globally frozen issued SendMax plus expired check -> "
              "tecFROZEN first",
              preclaim(native=False, global_frozen=True,
                       expiration=PARENT_CLOSE)[0] == "tecFROZEN"))

    # doApply.
    add(check("apply_no_account_tef_internal",
              "creator account entry missing in doApply -> tefINTERNAL, "
              "no effects",
              do_apply(account_exists=False) == ("tefINTERNAL", ())))
    add(check("apply_insufficient_reserve",
              "prior balance below accountReserve(ownerCount + 1) -> "
              "tecINSUFFICIENT_RESERVE",
              do_apply(prior_balance=13_999_999, owner_count=1)[0]
              == "tecINSUFFICIENT_RESERVE"))
    add(check("apply_reserve_exact_equal_passes",
              "prior balance exactly accountReserve(ownerCount + 1) "
              "passes (strict less-than fails)",
              do_apply(prior_balance=14_000_000, owner_count=1)[0]
              == "tesSUCCESS"))
    add(check("apply_reserve_scales_with_owner_count",
              "reserve compared is base + (ownerCount + 1) * increment: "
              "ownerCount 7 compares 26000000 with the model fees",
              do_apply(owner_count=7)[1][0]
              == "reserve_for_owner_count_plus_1:26000000"))
    success = do_apply(source_tag=True, dst_tag=True, invoice_id=True,
                       expiration=True)
    add(check("apply_success_effects_in_source_order",
              "success: fields set, insert, destination directory and "
              "node, owner directory and node, owner count +1, in "
              "that order",
              success[0] == "tesSUCCESS"
              and success[1][1:] == (
                  "set_account", "set_destination",
                  "set_sequence_from_seq_value", "set_send_max",
                  "set_source_tag", "set_destination_tag",
                  "set_invoice_id", "set_expiration", "insert_check",
                  "dst_dir_insert", "set_destination_node",
                  "owner_dir_insert", "set_owner_node",
                  "owner_count_plus_1")))
    bare = do_apply()
    add(check("apply_optional_fields_only_when_present",
              "absent source tag, destination tag, invoice id and "
              "expiration write no optional fields",
              not any(e in bare[1] for e in (
                  "set_source_tag", "set_destination_tag",
                  "set_invoice_id", "set_expiration"))
              and bare[0] == "tesSUCCESS"))
    add(check("apply_dst_dir_full_tec_dir_full",
              "destination dirInsert failure -> tecDIR_FULL after the "
              "insert effect, before owner directory and owner count",
              (lambda r: r[0] == "tecDIR_FULL"
               and "insert_check" in r[1]
               and "owner_dir_insert" not in r[1]
               and "owner_count_plus_1" not in r[1])(
                   do_apply(dst_dir_ok=False))))
    add(check("apply_owner_dir_full_tec_dir_full",
              "owner dirInsert failure -> tecDIR_FULL after the "
              "destination node is set, before owner count",
              (lambda r: r[0] == "tecDIR_FULL"
               and "set_destination_node" in r[1]
               and "set_owner_node" not in r[1]
               and "owner_count_plus_1" not in r[1])(
                   do_apply(owner_dir_ok=False))))
    add(check("apply_self_destination_skips_dst_directory",
              "doApply branch: destination equal to creator skips the "
              "destination directory (unreachable through own "
              "preflight, modelled as written)",
              (lambda r: r[0] == "tesSUCCESS"
               and "dst_dir_insert" not in r[1]
               and "owner_count_plus_1" in r[1])(
                   do_apply(same_account=True))))

    # Full flow and negative space.
    add(check("flow_success_end_to_end",
              "gate, flags, preflight, preclaim and doApply all pass "
              "-> tesSUCCESS with the insert effect",
              (lambda r: r[0] == "tesSUCCESS"
               and "insert_check" in r[1])(apply_flow())))
    add(check("flow_preflight_failure_no_effects",
              "temREDUNDANT propagates with no effects",
              apply_flow(preflight_kw={"destination": "alice"})
              == ("temREDUNDANT", ())))
    add(check("never_debits_send_max_or_transfers",
              "no effect debits SendMax, transfers value, or deletes "
              "an entry; creation only records the check",
              not any("debit" in e or "transfer" in e or "pay" in e
                      or "delete" in e for e in success[1])))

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
