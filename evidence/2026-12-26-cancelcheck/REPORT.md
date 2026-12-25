# CancelCheck — source evidence report

Pinned upstream: `postfiatorg/postfiatd` at commit `0085a1ff885d6a446369cf73a4430f75af22be55`. Every line citation
below was taken from a local checkout of that commit with `grep -n` / direct reading; no other source was used for
line numbers.

Labels: [FAKTA] is a fact read directly from the pinned source, with its citation (source-proven). [ANALISIS] is
modelled inference about how those facts compose. [ESTIMASI] is a numeric example computed from a stated rule, not a
measured value. The accompanying harness (`harness/model.py`) is synthetic: it does not execute postfiatd, builds and
links no upstream code, and observes no ledger. It mirrors branch order only. Section A8 separates what is
source-proven, what is only modelled, and what is unproven / not executed. This transactor is thin: one listed
field, an unconditional own preflight, two preclaim branches, and one apply path. The case count is reached by
permuting actor, expiry boundary, flag bits, gate state, and apply failure points that the source actually
branches on; no branch is invented.

## A1. Format, feature gate, and flags

- [FAKTA] The transaction type is `ttCHECK_CANCEL`, numeric type 18, handled by class `CheckCancel`
  (`include/xrpl/protocol/detail/transactions.macro:278`), which is an alias for `CancelCheck`
  (`src/xrpld/app/tx/detail/CancelCheck.h:46`). The macro comment describes it as cancelling an existing check
  (`include/xrpl/protocol/detail/transactions.macro:274`), and the header is included alongside the entry
  (`include/xrpl/protocol/detail/transactions.macro:275-277`).
- [FAKTA] The macro parameter order is tag, value, name, delegatable, amendments, privileges, fields
  (`include/xrpl/protocol/detail/transactions.macro:25`). For this type those slots are
  `Delegation::delegatable` (`include/xrpl/protocol/detail/transactions.macro:279`), the `featureChecks` gate
  (`include/xrpl/protocol/detail/transactions.macro:280`), and `noPriv`
  (`include/xrpl/protocol/detail/transactions.macro:281`).
- [FAKTA] The format lists exactly one field, `sfCheckID` with `soeREQUIRED`, and no optional field
  (`include/xrpl/protocol/detail/transactions.macro:282-284`). `sfCheckID` is a UINT256 field, code 24
  (`include/xrpl/protocol/detail/sfields.macro:210`).
- [FAKTA] Transaction construction applies the type template and may throw (`src/libxrpl/protocol/STTx.cpp:90-93`);
  a missing `sfCheckID` is therefore rejected before any result code exists.
- [ANALISIS] The harness labels that outcome `format_rejected`; it is a modelling label, not a TER from the source.
  A present `sfCheckID` of any 256-bit value, including zero, satisfies the format; whether it names an entry is a
  preclaim matter (A3), because the transactor performs no value check on it
  (`src/xrpld/app/tx/detail/CancelCheck.cpp:41`).
- [FAKTA] `featureChecks` corresponds to the `Checks` amendment, declared `Supported::yes` with
  `VoteBehavior::DefaultYes` (`include/xrpl/protocol/detail/features.macro:123`). The transactor reads no fix
  amendment of its own: its implementation file references no `fix*` feature
  (`src/xrpld/app/tx/detail/CancelCheck.cpp:32-121`).
- [FAKTA] Generic preflight looks up the transaction's feature and returns `temDISABLED` when that feature is not
  enabled (`src/xrpld/app/tx/detail/Transactor.h:416-420`), before the extra-features check, `preflight1`, the
  transactor's own `preflight`, and `preflight2` (`src/xrpld/app/tx/detail/Transactor.h:422-434`). A disabled
  `featureChecks` therefore masks an invalid flag and a missing check entry.
- [FAKTA] The transactor defines no `checkExtraFeatures` override, so the base implementation returning `true`
  applies (`src/xrpld/app/tx/detail/Transactor.h:375-379`); there is no second feature gate specific to this type.
- [FAKTA] The transactor also defines no `getFlagsMask` override (its header declares only `preflight`, `preclaim`,
  and `doApply`, `src/xrpld/app/tx/detail/CancelCheck.h:36-43`), so the base mask applies: `tfUniversalMask`
  (`src/xrpld/app/tx/detail/Transactor.cpp:302-306`), where `tfUniversal` is
  `tfFullyCanonicalSig | tfInnerBatchTxn` and `tfUniversalMask` is `~tfUniversal`
  (`include/xrpl/protocol/TxFlags.h:60-63`).
- [ANALISIS] No transaction-specific flag bit is therefore permitted: the only flag bits that can pass the mask are
  the two universal bits. In particular `tfImmediateOrCancel`, despite its name, is not permitted here; it is an
  offer flag valued `0x00020000` (`include/xrpl/protocol/TxFlags.h:99`).
- [ESTIMASI] `tfUniversal` evaluates to `0xC0000000`, so the mask evaluates to `0x3FFFFFFF`; flags `0x00000001`,
  `0x00020000`, and `0xFFFFFFFF` intersect the mask, while `0x00000000`, `0x80000000`, and `0xC0000000` do not.
- [FAKTA] Generic `preflight0` returns `temINVALID_FLAG` when `ctx.tx.getFlags() & flagMask` is nonzero
  (`src/xrpld/app/tx/detail/Transactor.cpp:87-93`). Separately, `preflight1` returns `temINVALID_FLAG` when
  `tfInnerBatchTxn` is set but `featureBatch` is not enabled (`src/xrpld/app/tx/detail/Transactor.cpp:234-235`).
- [FAKTA] The class uses the `Normal` consequences factory (`src/xrpld/app/tx/detail/CancelCheck.h:30`) and derives
  directly from `Transactor` (`src/xrpld/app/tx/detail/CancelCheck.h:27`).
- [FAKTA] The ledger entry it deletes is `ltCHECK`, code `0x0043`
  (`include/xrpl/protocol/detail/ledger_entries.macro:61`), with required `sfAccount`, `sfDestination`,
  `sfSendMax`, `sfSequence`, `sfOwnerNode`, `sfDestinationNode`, `sfPreviousTxnID`, and `sfPreviousTxnLgrSeq`, and
  optional `sfExpiration`, `sfInvoiceID`, `sfSourceTag`, and `sfDestinationTag`
  (`include/xrpl/protocol/detail/ledger_entries.macro:62-73`).
- [FAKTA] Field types used by this transactor: `sfAccount` ACCOUNT code 1 and `sfDestination` ACCOUNT code 3
  (`include/xrpl/protocol/detail/sfields.macro:324`, `include/xrpl/protocol/detail/sfields.macro:326`),
  `sfExpiration` UINT32 code 10 (`include/xrpl/protocol/detail/sfields.macro:76`), `sfOwnerNode` UINT64 code 4
  (`include/xrpl/protocol/detail/sfields.macro:142`), and `sfDestinationNode` UINT64 code 9
  (`include/xrpl/protocol/detail/sfields.macro:147`).
- [FAKTA] The entry is addressed directly by the supplied key: `keylet::check(uint256)` wraps the key as an
  `ltCHECK` keylet without hashing (`include/xrpl/protocol/Indexes.h:182-186`). The creating side derives that key
  by hashing source account and sequence under the CHECK namespace (`src/libxrpl/protocol/Indexes.cpp:338-341`),
  but this transactor never recomputes it; identity is the raw `sfCheckID` value alone.

## A2. Preflight (own): proven absence

- [FAKTA] `CancelCheck::preflight` has a one-statement body returning `tesSUCCESS`
  (`src/xrpld/app/tx/detail/CancelCheck.cpp:32-36`). It reads no transaction field, no ledger state, no expiry, and
  no actor identity.
- [ANALISIS] Every malformed-looking input that satisfies the format — a zero `sfCheckID`, an ID naming no entry, an
  actor unrelated to the check — passes own preflight. All rejection specific to this type happens in generic
  preflight (gate, flags) or in preclaim (A3, A4). The harness models own preflight as a constant and separately
  shows the same inputs failing later, so the absence is observable in case order rather than assumed.
- [FAKTA] Own preflight is still sequenced after the gate and flag checks and before `preflight2`
  (`src/xrpld/app/tx/detail/Transactor.h:419-434`), so its unconditional success never rescues a disabled feature
  or an invalid flag.

## A3. Preclaim: entry existence and expiry reading

- [FAKTA] Before the transactor's preclaim runs, generic dispatch performs sequence, prior-transaction/last-ledger,
  signature, fee, and permission checks, returning early on any failure
  (`src/xrpld/app/tx/detail/applySteps.cpp:196-221`), and only then calls the transactor's `preclaim`
  (`src/xrpld/app/tx/detail/applySteps.cpp:221`).
- [ANALISIS] A generic failure therefore precedes and masks every check-specific outcome below; the harness models
  the flow ordering but does not reimplement those generic checks.
- [FAKTA] Step 1: the check entry is read by `keylet::check(ctx.tx[sfCheckID])`; if absent, the result is
  `tecNO_ENTRY` (`src/xrpld/app/tx/detail/CancelCheck.cpp:41-46`). This precedes the expiry read and the permission
  test, so a missing entry masks both an unexpired third-party attempt and any expiry value.
- [FAKTA] Step 2: the optional expiry is read as `(*sleCheck)[~sfExpiration]`
  (`src/xrpld/app/tx/detail/CancelCheck.cpp:50`), matching the entry format where `sfExpiration` is optional
  (`include/xrpl/protocol/detail/ledger_entries.macro:68`).
- [FAKTA] Expiry is compared against the parent ledger close time, not the ledger under construction, for the
  reason stated in the source comment (`src/xrpld/app/tx/detail/CancelCheck.cpp:52-55`); `parentCloseTime()`
  returns the recorded parent close time (`include/xrpl/ledger/ReadView.h:109-114`).
- [FAKTA] The not-yet-expired condition is `!optExpiry || parentCloseTime() < timepoint{duration{*optExpiry}}`
  (`src/xrpld/app/tx/detail/CancelCheck.cpp:56-57`). The comparison is strict: a parent close time exactly equal
  to `sfExpiration` does not satisfy it, so the check counts as expired at equality.
- [ANALISIS] Boundary consequences, all modelled as separate cases: expiry one second after the parent close is
  unexpired; expiry equal to or one second before the parent close is expired; an absent expiry is treated exactly
  like an unexpired one; a present expiry of 0 is expired for any parent close time of 0 or more, because
  `0 < 0` is false and any positive close time is not below 0 either.
- [ESTIMASI] With a model parent close time of 800000000 (NetClock seconds, whose epoch offset from the Unix epoch
  is 946684800 seconds, `include/xrpl/basics/chrono.h:55-59`), expiry 800000001 is unexpired, while 800000000 and
  799999999 are expired. The stored `sfExpiration` is already in NetClock seconds, so no offset conversion appears
  in this transactor (`src/xrpld/app/tx/detail/CancelCheck.cpp:48-57`).
- [FAKTA] No other entry field is read in preclaim: `sfSendMax`, `sfSequence`, tags, and invoice ID play no part
  (`src/xrpld/app/tx/detail/CancelCheck.cpp:39-71`).

## A4. Preclaim: permission matrix

- [FAKTA] Inside the not-yet-expired branch, the actor is `ctx.tx[sfAccount]`
  (`src/xrpld/app/tx/detail/CancelCheck.cpp:61`). If the actor equals neither the entry's `sfAccount` (the check
  creator/source) nor its `sfDestination`, the result is `tecNO_PERMISSION`
  (`src/xrpld/app/tx/detail/CancelCheck.cpp:62-68`), as the source comment states
  (`src/xrpld/app/tx/detail/CancelCheck.cpp:59-60`).
- [FAKTA] Otherwise preclaim returns `tesSUCCESS` (`src/xrpld/app/tx/detail/CancelCheck.cpp:70`), whether the actor
  passed as a party to an unexpired check or the permission branch was skipped because the check is expired.
- [ANALISIS] The full matrix is therefore three actors by three expiry states. Source: passes with no expiry,
  unexpired, and expired. Destination: passes in all three states. Third party: `tecNO_PERMISSION` with no expiry
  and unexpired, passes only when expired. The harness covers every cell plus the equality boundary, where the
  third-party cell flips from blocked to passing.
- [ANALISIS] A self-written check (`sfAccount == sfDestination` on the entry) collapses the source and destination
  cells into one identity: that identity passes in every expiry state, and a third party is still blocked until
  expiry. Preclaim contains no special case for it; the collapse follows from the two equality tests sharing one
  value (`src/xrpld/app/tx/detail/CancelCheck.cpp:62-63`). The apply side does special-case it (A5).
- [FAKTA] Permission is decided from the transaction account alone; the transactor reads no signer list, regular
  key, or delegation field (`src/xrpld/app/tx/detail/CancelCheck.cpp:61-68`). Signing and delegation validity are
  generic-layer matters (A3), even though the type is marked delegatable
  (`include/xrpl/protocol/detail/transactions.macro:279`).
- [FAKTA] The upstream test suite exercises this matrix directly: creator, destination, and outsider cancelling
  unexpired checks, with the outsider receiving `tecNO_PERMISSION`
  (`src/test/app/Check_test.cpp:1760-1771`), the same three actors on expired checks, all succeeding
  (`src/test/app/Check_test.cpp:1776-1787`), and an outsider cancelling an expired check
  (`src/test/app/Check_test.cpp:1554-1555`).

## A5. Apply: directory removal

- [FAKTA] `doApply` peeks the same keylet; if the entry is absent it returns `tecNO_ENTRY`, with a comment that
  preclaim should have caught it (`src/xrpld/app/tx/detail/CancelCheck.cpp:76-82`). No directory or count step
  runs on that path.
- [FAKTA] Source and destination identities are read from the entry, not from the transaction:
  `srcId` from `sfAccount` and `dstId` from `sfDestination`
  (`src/xrpld/app/tx/detail/CancelCheck.cpp:84-85`). The cancelling actor may be a third party (expired check,
  A4) and still triggers removal from the source and destination directories.
- [FAKTA] When `srcId != dstId`, the entry is removed from the destination owner directory at page
  `sfDestinationNode` via `dirRemove(keylet::ownerDir(dstId), page, key, true)`; failure returns `tefBAD_LEDGER`
  (`src/xrpld/app/tx/detail/CancelCheck.cpp:90-101`). The failure block is marked `LCOV_EXCL_START`/`END`
  (`src/xrpld/app/tx/detail/CancelCheck.cpp:96-99`). `keylet::ownerDir` hashes the account under the OWNER_DIR
  namespace into an `ltDIR_NODE` key (`src/libxrpl/protocol/Indexes.cpp:376-379`).
- [FAKTA] The source comment notes a check should not be written to self
  (`src/xrpld/app/tx/detail/CancelCheck.cpp:88-89`); when `srcId == dstId` the destination removal is skipped
  entirely and only the owner removal below runs (`src/xrpld/app/tx/detail/CancelCheck.cpp:90`).
- [FAKTA] The entry is then removed from the source owner directory at page `sfOwnerNode`; failure returns
  `tefBAD_LEDGER`, likewise coverage-excluded (`src/xrpld/app/tx/detail/CancelCheck.cpp:102-112`).
- [ANALISIS] Ordering between the two failures is observable in effects, not in the code returned: a destination
  failure precedes any owner removal, count change, or erasure, while an owner failure happens after the
  destination removal has already been performed. Both return the same `tefBAD_LEDGER`, so the result code alone
  does not identify which directory failed. Whether the earlier removal persists after the failing return is a
  property of the surrounding apply machinery, which this pack does not model (A8).

## A6. Apply: owner count, erasure, and no transfer

- [FAKTA] After both directory removals, the source account entry is peeked by `keylet::account(srcId)` and
  `adjustOwnerCount(view(), sleSrc, -1, viewJ)` is called (`src/xrpld/app/tx/detail/CancelCheck.cpp:114-116`),
  under a comment about updating the check owner's reserve (`src/xrpld/app/tx/detail/CancelCheck.cpp:114`).
  `keylet::account` hashes the account under the ACCOUNT namespace into an `ltACCOUNT_ROOT` key
  (`src/libxrpl/protocol/Indexes.cpp:186-189`).
- [FAKTA] Only the source owner count is adjusted; the destination account is never peeked for a count change in
  this transactor (`src/xrpld/app/tx/detail/CancelCheck.cpp:84-121`), even though the destination directory entry
  was removed (A5).
- [FAKTA] `adjustOwnerCount` returns without effect when the account entry pointer is null
  (`src/libxrpl/ledger/View.cpp:1117-1118`); otherwise it writes the confined adjusted count back and updates the
  entry (`src/libxrpl/ledger/View.cpp:1120-1125`). A missing source account entry therefore does not fail this
  transactor: erasure and `tesSUCCESS` still follow (`src/xrpld/app/tx/detail/CancelCheck.cpp:116-120`).
- [FAKTA] The confinement helper computes `current + adjustment` in unsigned arithmetic and clamps an underflow on
  a negative adjustment to 0 (`src/libxrpl/ledger/View.cpp:665`, `src/libxrpl/ledger/View.cpp:679-692`), logging a
  fatal message and asserting in that branch (`src/libxrpl/ledger/View.cpp:686-690`).
- [ESTIMASI] Owner-count examples from that rule: 5 becomes 4, 1 becomes 0, and 0 with a -1 adjustment confines to
  0 rather than wrapping to 4294967295. The zero case is modelled from the helper text; no claim is made that a
  live ledger reaches it, since a stored check normally contributes one to its owner's count.
- [FAKTA] Finally the check entry is erased and `tesSUCCESS` returned
  (`src/xrpld/app/tx/detail/CancelCheck.cpp:118-120`).
- [ANALISIS] Negative space: this transactor never transfers value to the source, destination, or actor, never
  writes any check field, never creates an entry, and never adjusts the destination owner count. Cancelling
  releases the owner's reserve obligation by decrementing the count; no balance field is touched anywhere in
  `src/xrpld/app/tx/detail/CancelCheck.cpp:74-121`. The amount named by `sfSendMax` is not read, so the size of
  the check does not influence any branch.

## A7. Result codes and negative cases

- [FAKTA] `tesSUCCESS` is code 0 (`include/xrpl/protocol/TER.h:244`); `temINVALID_FLAG` and `temDISABLED` are tem
  codes (`include/xrpl/protocol/TER.h:111`, `include/xrpl/protocol/TER.h:114`); `tefBAD_LEDGER` sits in the tef
  range (`include/xrpl/protocol/TER.h:170`); `tecNO_PERMISSION` is 139 and `tecNO_ENTRY` is 140
  (`include/xrpl/protocol/TER.h:305-306`).
- [ANALISIS] Complete negative-case map, in the order the checks can first fire: missing `sfCheckID` (construction
  rejection, no TER); `featureChecks` off (`temDISABLED`); any non-universal flag bit, or the inner-batch bit
  without `featureBatch` (`temINVALID_FLAG`); generic preclaim failure such as sequence, signature, fee, or
  permission (passthrough, not modelled); no entry at `sfCheckID` (`tecNO_ENTRY` in preclaim, and again in
  `doApply` if the entry vanished between the two); third party cancelling a check with no expiry or an unexpired
  expiry (`tecNO_PERMISSION`); destination or owner directory removal failure (`tefBAD_LEDGER`). That is the whole
  set: five TERs plus the construction rejection and generic passthrough.
- [ANALISIS] Two codes each cover two distinct conditions: `tecNO_ENTRY` fires in both preclaim and apply, and
  `tefBAD_LEDGER` fires for either directory. Conversely, the permission outcome depends on a three-way actor
  distinction and a strict time comparison that the single `tecNO_PERMISSION` code does not further describe.
- [FAKTA] The upstream test suite exercises headline negatives: cancelling with the feature disabled gives
  `temDISABLED` (`src/test/app/Check_test.cpp:163`), a bad flag gives `temINVALID_FLAG`
  (`src/test/app/Check_test.cpp:1857-1860`), and cancelling a non-existent check gives `tecNO_ENTRY`
  (`src/test/app/Check_test.cpp:1863-1865`). The test helper builds the transaction from account, check ID, and
  type name `CheckCancel` (`src/test/jtx/impl/check.cpp:60-66`).

## A8. Limitations: proven, modelled, unproven

- Source-proven [FAKTA]: format, gate, flag mask, the unconditional own preflight, preclaim branch order, the
  strict expiry comparison against parent close time, the permission matrix, directory-removal order and its
  self-check skip, the single source owner-count decrement, erasure, and result codes, as cited above, at the
  single pinned commit named at the top. Behaviour at any other commit is out of scope.
- Thinness, stated plainly [FAKTA]: the transactor body is 90 lines with two preclaim branches and one apply path
  (`src/xrpld/app/tx/detail/CancelCheck.cpp:32-121`). The 58 harness cases reach their count by permuting the
  dimensions the source branches on — actor (source, destination, third party, self-check identity), expiry state
  (absent, unexpired, equality boundary, expired, zero), gate and flag bits, entry existence, and the two
  directory failure points — not by modelling branches that do not exist. Several cases are boundary neighbours of
  one comparison rather than distinct code paths, and are labelled as such by their names.
- Modelled only [ANALISIS]/[ESTIMASI]: the harness mirrors that branch order in Python with synthetic inputs. It
  does not execute postfiatd, does not serialize transactions, and observes no ledger, so it cannot evidence
  consensus, fee, signature, sequence, delegation, or reserve behaviour beyond the arithmetic stated in the
  source. The zero-expiry, zero-close-time, self-check, missing-source-account, and zero-owner-count cases are
  modelled readings of the cited code, checked for internal consistency by the harness, not measured on a ledger.
- Unproven / not executed: both `tefBAD_LEDGER` returns are coverage-excluded in the source
  (`src/xrpld/app/tx/detail/CancelCheck.cpp:96-99`, `src/xrpld/app/tx/detail/CancelCheck.cpp:107-110`) and are
  modelled from the code text; no claim is made that upstream tests reach them. Partial-effect persistence after a
  failing `doApply` step, directory-page behaviour, invariant enforcement, and the generic preclaim checks are not
  analysed. The missing-`sfCheckID` path produces no TER in the source; its harness label is a modelling label,
  flagged wherever it appears.
