#!/usr/bin/env bash
# Anchors-only check: this script verifies that the pinned upstream commit
# exists and that the source anchors cited in REPORT.md are present at that
# commit. It does not build or execute upstream code and does not verify
# behaviour beyond the presence of those anchors.
set -euo pipefail

PIN="0085a1ff885d6a446369cf73a4430f75af22be55"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

git init -q "$WORK/repo"
git -C "$WORK/repo" remote add origin https://github.com/postfiatorg/postfiatd.git
git -C "$WORK/repo" fetch -q --depth 1 origin "$PIN"
git -C "$WORK/repo" checkout -q FETCH_HEAD

HEAD="$(git -C "$WORK/repo" rev-parse HEAD)"
if [ "$HEAD" != "$PIN" ]; then
  echo "PIN MISMATCH: HEAD=$HEAD expected=$PIN" >&2
  exit 1
fi
echo "PIN VERIFIED: $PIN"

cd "$WORK/repo"
grep -n "CreateCheck::preflight" src/xrpld/app/tx/detail/CreateCheck.cpp
grep -n "CreateCheck::preclaim" src/xrpld/app/tx/detail/CreateCheck.cpp
grep -n "CreateCheck::doApply" src/xrpld/app/tx/detail/CreateCheck.cpp
grep -n "temREDUNDANT" src/xrpld/app/tx/detail/CreateCheck.cpp
grep -n "temBAD_AMOUNT" src/xrpld/app/tx/detail/CreateCheck.cpp
grep -n "temBAD_CURRENCY" src/xrpld/app/tx/detail/CreateCheck.cpp
grep -n "temBAD_EXPIRATION" src/xrpld/app/tx/detail/CreateCheck.cpp
grep -n "tecNO_DST" src/xrpld/app/tx/detail/CreateCheck.cpp
grep -n "tecNO_PERMISSION" src/xrpld/app/tx/detail/CreateCheck.cpp
grep -n "tecDST_TAG_NEEDED" src/xrpld/app/tx/detail/CreateCheck.cpp
grep -n "tecFROZEN" src/xrpld/app/tx/detail/CreateCheck.cpp
grep -n "tecEXPIRED" src/xrpld/app/tx/detail/CreateCheck.cpp
grep -n "tecINSUFFICIENT_RESERVE" src/xrpld/app/tx/detail/CreateCheck.cpp
grep -n "tecDIR_FULL" src/xrpld/app/tx/detail/CreateCheck.cpp
grep -n "tefINTERNAL" src/xrpld/app/tx/detail/CreateCheck.cpp
grep -n "ttCHECK_CREATE, 16" include/xrpl/protocol/detail/transactions.macro
grep -n "featureChecks" include/xrpl/protocol/detail/transactions.macro
grep -n "featureDisallowIncoming" src/xrpld/app/tx/detail/CreateCheck.cpp
grep -n "ltCHECK, 0x0043" include/xrpl/protocol/detail/ledger_entries.macro
grep -n "lsfDisallowIncomingCheck" include/xrpl/protocol/LedgerFormats.h
grep -n "cMaxNativeN = 100" include/xrpl/protocol/STAmount.h
grep -n "isPseudoAccount" src/xrpld/app/tx/detail/CreateCheck.cpp
grep -n "hasExpired" src/xrpld/app/tx/detail/CreateCheck.cpp
grep -n "adjustOwnerCount(view(), sle, 1" src/xrpld/app/tx/detail/CreateCheck.cpp

echo "UPSTREAM PIN CHECK PASS"
