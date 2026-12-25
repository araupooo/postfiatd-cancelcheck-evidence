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
grep -n "CancelCheck::preflight" src/xrpld/app/tx/detail/CancelCheck.cpp
grep -n "CancelCheck::preclaim" src/xrpld/app/tx/detail/CancelCheck.cpp
grep -n "CancelCheck::doApply" src/xrpld/app/tx/detail/CancelCheck.cpp
grep -n "tecNO_ENTRY" src/xrpld/app/tx/detail/CancelCheck.cpp
grep -n "tecNO_PERMISSION" src/xrpld/app/tx/detail/CancelCheck.cpp
grep -n "tefBAD_LEDGER" src/xrpld/app/tx/detail/CancelCheck.cpp
grep -n "sfExpiration" src/xrpld/app/tx/detail/CancelCheck.cpp
grep -n "parentCloseTime" src/xrpld/app/tx/detail/CancelCheck.cpp
grep -n "adjustOwnerCount" src/xrpld/app/tx/detail/CancelCheck.cpp
grep -n "dirRemove" src/xrpld/app/tx/detail/CancelCheck.cpp
grep -n "ttCHECK_CANCEL, 18" include/xrpl/protocol/detail/transactions.macro
grep -n "featureChecks" include/xrpl/protocol/detail/transactions.macro
grep -n "sfCheckID, soeREQUIRED" include/xrpl/protocol/detail/transactions.macro
grep -n "ltCHECK, 0x0043" include/xrpl/protocol/detail/ledger_entries.macro
grep -n "sfCheckID," include/xrpl/protocol/detail/sfields.macro
grep -n "tecNO_PERMISSION = 139" include/xrpl/protocol/TER.h
grep -n "tecNO_ENTRY = 140" include/xrpl/protocol/TER.h
grep -n "using CheckCancel = CancelCheck" src/xrpld/app/tx/detail/CancelCheck.h

echo "UPSTREAM PIN CHECK PASS"
