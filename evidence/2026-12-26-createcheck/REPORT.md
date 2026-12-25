# CreateCheck — source evidence report

Pinned upstream: `postfiatorg/postfiatd` at commit `0085a1ff885d6a446369cf73a4430f75af22be55`. Every line citation
below was taken from a local checkout of that commit with `grep -n` / direct reading; no other source was used for
line numbers.

Labels: [FAKTA] is a fact read directly from the pinned source, with its citation (source-proven). [ANALISIS] is
modelled inference about how those facts compose. [ESTIMASI] is a numeric example computed from a stated rule, not a
measured value. The accompanying harness (`harness/model.py`) is synthetic: it does not execute postfiatd, builds and
links no upstream code, and observes no ledger. It mirrors branch order only. Section A8 separates what is
source-proven, what is only modelled, and what is unproven / not executed.

## A1. Format, feature gates, and flags

- [FAKTA] The transaction type is `ttCHECK_CREATE`, numeric type 16, handled by class `CheckCreate`
  (`include/xrpl/protocol/detail/transactions.macro:248`), which is an alias for `CreateCheck`
  (`src/xrpld/app/tx/detail/CreateCheck.h:46`); the class itself derives from `Transactor`
  (`src/xrpld/app/tx/detail/CreateCheck.h:27`).
- [FAKTA] The macro entry marks the type `Delegation::delegatable`
  (`include/xrpl/protocol/detail/transactions.macro:249`), gates it on `featureChecks`
  (`include/xrpl/protocol/detail/transactions.macro:250`), and assigns `noPriv`
  (`include/xrpl/protocol/detail/transactions.macro:251`).
- [FAKTA] The format lists two required fields, `sfDestination` and `sfSendMax`, and three optional fields,
  `sfExpiration`, `sfDestinationTag`, and `sfInvoiceID`
  (`include/xrpl/protocol/detail/transactions.macro:253-257`).
- [FAKTA] Field types: `sfDestination` ACCOUNT code 3 (`include/xrpl/protocol/detail/sfields.macro:326`),
  `sfSendMax` AMOUNT code 9 (`include/xrpl/protocol/detail/sfields.macro:260`), `sfExpiration` UINT32 code 10
  (`include/xrpl/protocol/detail/sfields.macro:76`), `sfDestinationTag` UINT32 code 14
  (`include/xrpl/protocol/detail/sfields.macro:80`), and `sfInvoiceID` UINT256 code 17
  (`include/xrpl/protocol/detail/sfields.macro:203`). Two further fields are read or copied without appearing in
  this format list: `sfAccount` ACCOUNT code 1 (`include/xrpl/protocol/detail/sfields.macro:324`) and
  `sfSourceTag` UINT32 code 3 (`include/xrpl/protocol/detail/sfields.macro:69`).
- [FAKTA] Transaction construction applies the type template and may throw (`src/libxrpl/protocol/STTx.cpp:90-93`);
  a missing required field is therefore rejected before any result code exists.
- [ANALISIS] The harness labels that outcome `format_rejected`; it is a modelling label, not a TER from the source.
- [FAKTA] `featureChecks` is declared `Supported::yes` with `VoteBehavior::DefaultYes`
  (`include/xrpl/protocol/detail/features.macro:123`). Exactly one further feature is read inside the transactor:
  `featureDisallowIncoming`, also `Supported::yes` / `VoteBehavior::DefaultYes`
  (`include/xrpl/protocol/detail/features.macro:92`), consulted in preclaim
  (`src/xrpld/app/tx/detail/CreateCheck.cpp:83`). No fix amendment is read anywhere in `CreateCheck.cpp`; the only
  feature reference in that file is the `featureDisallowIncoming` check just cited, and the pseudo-account check
  beside it is explicitly not amendment-gated (`src/xrpld/app/tx/detail/CreateCheck.cpp:87-92`).
- [FAKTA] Generic preflight looks up the transaction's feature and returns `temDISABLED` when that feature is not
  enabled (`src/xrpld/app/tx/detail/Transactor.h:416-420`), before the extra-features check, `preflight1`, the
  transactor's own `preflight`, and `preflight2` (`src/xrpld/app/tx/detail/Transactor.h:422-434`). A disabled
  `featureChecks` therefore masks an invalid flag and a check written to oneself.
- [FAKTA] The transactor defines no `checkExtraFeatures` override, so the base implementation returning `true`
  applies (`src/xrpld/app/tx/detail/Transactor.h:375-379`); there is no second feature gate specific to this type
  at preflight. The `featureDisallowIncoming` read in preclaim is a behaviour switch, not a gate on the type.
- [FAKTA] The transactor also defines no `getFlagsMask` override (its header declares only `preflight`, `preclaim`,
  and `doApply`, `src/xrpld/app/tx/detail/CreateCheck.h:36-43`), so the base mask applies: `tfUniversalMask`
  (`src/xrpld/app/tx/detail/Transactor.cpp:302-306`), where `tfUniversal` is
  `tfFullyCanonicalSig | tfInnerBatchTxn` and `tfUniversalMask` is `~tfUniversal`
  (`include/xrpl/protocol/TxFlags.h:60-63`).
- [ANALISIS] No transaction-specific flag bit is therefore permitted: the only flag bits that can pass the mask are
  the two universal bits.
- [ESTIMASI] `tfUniversal` evaluates to `0xC0000000`, so the mask evaluates to `0x3FFFFFFF`; flags `0x00000001` and
  `0xFFFFFFFF` intersect the mask, while `0x00000000` and `0x80000000` do not.
- [FAKTA] Generic `preflight0` returns `temINVALID_FLAG` when `ctx.tx.getFlags() & flagMask` is nonzero
  (`src/xrpld/app/tx/detail/Transactor.cpp:87-93`), and `preflight1` invokes `preflight0` before its own checks
  (`src/xrpld/app/tx/detail/Transactor.cpp:183-184`). Separately, `preflight1` returns `temINVALID_FLAG` when
  `tfInnerBatchTxn` is set but `featureBatch` is not enabled (`src/xrpld/app/tx/detail/Transactor.cpp:234-235`).
- [FAKTA] The class uses the `Normal` consequences factory (`src/xrpld/app/tx/detail/CreateCheck.h:30`).
- [FAKTA] The ledger entry it creates is `ltCHECK`, code `0x0043`
  (`include/xrpl/protocol/detail/ledger_entries.macro:61`), with required `sfAccount`, `sfDestination`,
  `sfSendMax`, `sfSequence`, `sfOwnerNode`, `sfDestinationNode`, `sfPreviousTxnID`, and `sfPreviousTxnLgrSeq`, and
  optional `sfExpiration`, `sfInvoiceID`, `sfSourceTag`, and `sfDestinationTag`
  (`include/xrpl/protocol/detail/ledger_entries.macro:62-73`).
- [FAKTA] The entry key is `keylet::check(account, seq)`, hashing the creator account and a sequence value under
  the CHECK namespace into an `ltCHECK` key (`src/libxrpl/protocol/Indexes.cpp:337-341`). Identity is therefore the
  pair (creator, sequence value); the destination plays no part in the key.

## A2. Preflight (own)

- [FAKTA] `CreateCheck::preflight` exists and is the transactor's own check
  (`src/xrpld/app/tx/detail/CreateCheck.h:36-37`, `src/xrpld/app/tx/detail/CreateCheck.cpp:31-32`). It runs after
  the feature gate and `preflight1`, per the generic order in A1.
- [FAKTA] Step 1: if `sfAccount` equals `sfDestination`, the result is `temREDUNDANT`
  (`src/xrpld/app/tx/detail/CreateCheck.cpp:34-39`). This is checked before the amount, so a check to oneself with
  a bad amount still returns `temREDUNDANT`.
- [FAKTA] Step 2: `sfSendMax` must be legal net and strictly positive; otherwise the result is `temBAD_AMOUNT`
  (`src/xrpld/app/tx/detail/CreateCheck.cpp:42-48`). `isLegalNet` is true for every non-native amount and caps a
  native mantissa at `cMaxNativeN` (`include/xrpl/protocol/STAmount.h:632-636`), where `cMaxNativeN` is
  100000000000000000 (`include/xrpl/protocol/STAmount.h:76`).
- [ANALISIS] A zero or negative `sfSendMax` fails on signum alone, in either native or issued form; an issued
  amount of any magnitude passes this step, while a native amount one unit above `cMaxNativeN` fails it.
- [FAKTA] Step 3: if the `sfSendMax` currency equals `badCurrency()`, the result is `temBAD_CURRENCY`
  (`src/xrpld/app/tx/detail/CreateCheck.cpp:50-54`). `badCurrency()` is the deliberately disallowed currency that
  looks like the native currency code (`include/xrpl/protocol/UintTypes.h:77-80`).
- [FAKTA] Step 4: if `sfExpiration` is present and equal to zero, the result is `temBAD_EXPIRATION`
  (`src/xrpld/app/tx/detail/CreateCheck.cpp:57-64`). An absent expiration, and any nonzero expiration however
  small, passes own preflight.
- [FAKTA] Otherwise it returns `tesSUCCESS` (`src/xrpld/app/tx/detail/CreateCheck.cpp:66`). It reads no ledger
  state: destination existence, freeze state, and expiry against close time are all preclaim matters (A3, A4).
- [ANALISIS] Ordering inside own preflight is observable between distinct codes: self-destination masks a bad
  amount, a bad amount masks a bad currency, and a bad currency masks a zero expiration.

## A3. Preclaim: destination checks

- [FAKTA] Before the transactor's preclaim runs, generic dispatch performs sequence, prior-transaction/last-ledger,
  signature, fee, and permission checks, returning early on any failure
  (`src/xrpld/app/tx/detail/applySteps.cpp:196-221`).
- [ANALISIS] A generic failure therefore precedes and masks every check-specific outcome below; the harness models
  the flow ordering but does not reimplement those generic checks.
- [FAKTA] Step 1: the destination account entry is read; if absent, the result is `tecNO_DST`
  (`src/xrpld/app/tx/detail/CreateCheck.cpp:72-78`). This precedes every other preclaim check, including the
  disallow-incoming flag read, which needs the entry.
- [FAKTA] Step 2: if `featureDisallowIncoming` is enabled and the destination carries `lsfDisallowIncomingCheck`,
  the result is `tecNO_PERMISSION` (`src/xrpld/app/tx/detail/CreateCheck.cpp:80-85`). The flag value is
  `0x08000000` (`include/xrpl/protocol/LedgerFormats.h:142-143`). With the feature disabled, the same flag is
  ignored by this transactor.
- [FAKTA] Step 3: if the destination is a pseudo-account, the result is `tecNO_PERMISSION`
  (`src/xrpld/app/tx/detail/CreateCheck.cpp:91-92`). `isPseudoAccount` holds when the account entry carries any of
  the pseudo-account discriminator fields (`src/libxrpl/ledger/View.cpp:1200-1218`). The source comment states
  this check is deliberately not amendment-gated, because writes to those discriminator fields are gated
  (`src/xrpld/app/tx/detail/CreateCheck.cpp:87-90`).
- [ANALISIS] Steps 2 and 3 share one code, so the result alone does not say which fired; the harness keeps a
  branch label to make the order checkable.
- [FAKTA] Step 4: if the destination carries `lsfRequireDestTag` (`0x00020000`,
  `include/xrpl/protocol/LedgerFormats.h:126-127`) and the transaction has no `sfDestinationTag` field, the result
  is `tecDST_TAG_NEEDED` (`src/xrpld/app/tx/detail/CreateCheck.cpp:94-100`). Presence is what is tested
  (`isFieldPresent`), not the tag value.
- [ANALISIS] A destination tag of zero therefore satisfies step 4, and a tag supplied to a destination that does
  not require one is accepted and later copied onto the entry (A5).

## A4. Preclaim: freeze checks and expiration

- [FAKTA] Step 5 runs only when `sfSendMax` is not native (`src/xrpld/app/tx/detail/CreateCheck.cpp:102-104`); a
  native check skips every freeze check in this transactor.
- [FAKTA] Step 5a: if the issuer of `sfSendMax` is globally frozen, the result is `tecFROZEN`
  (`src/xrpld/app/tx/detail/CreateCheck.cpp:106-112`). `isGlobalFrozen` reads the issuer account entry and tests
  `lsfGlobalFreeze` (`0x00400000`, `include/xrpl/protocol/LedgerFormats.h:133`), returning false when the issuer
  entry is absent (`src/libxrpl/ledger/View.cpp:183-191`).
- [FAKTA] Step 5b: when the issuer differs from the creator, the creator's trust line for the currency is read; if
  it exists and carries the issuer-side freeze flag, the result is `tecFROZEN`
  (`src/xrpld/app/tx/detail/CreateCheck.cpp:118-132`). The side is `lsfHighFreeze` when the issuer id is greater
  than the creator id, else `lsfLowFreeze` (`src/xrpld/app/tx/detail/CreateCheck.cpp:124-126`); those flags are
  `0x00800000` and `0x00400000` on a trust line (`include/xrpl/protocol/LedgerFormats.h:165-166`).
- [FAKTA] The source comment states the complement explicitly: creating a check for a currency the creator has no
  trust line for is allowed (`src/xrpld/app/tx/detail/CreateCheck.cpp:113-117`). An absent line, and a line frozen
  only on the opposite side, both pass step 5b.
- [FAKTA] Step 5c: when the issuer differs from the destination, the destination's trust line is read; if it exists
  and carries the destination-side freeze flag, the result is `tecFROZEN`
  (`src/xrpld/app/tx/detail/CreateCheck.cpp:133-146`). The side is `lsfHighFreeze` when the destination id is
  greater than the issuer id, else `lsfLowFreeze` (`src/xrpld/app/tx/detail/CreateCheck.cpp:138-140`).
- [ANALISIS] When the creator is the issuer, step 5b is skipped entirely; when the destination is the issuer, step
  5c is skipped entirely. Neither skip affects the global-freeze check in step 5a. All three freeze branches share
  `tecFROZEN`, so the code alone does not identify which line, or the global flag, fired.
- [FAKTA] Step 6: if the check has already expired, the result is `tecEXPIRED`
  (`src/xrpld/app/tx/detail/CreateCheck.cpp:149-153`). `hasExpired` holds exactly when `sfExpiration` is present
  and the parent close time is greater than or equal to it (`src/libxrpl/ledger/View.cpp:174-181`).
- [ANALISIS] The boundary is inclusive on the failing side: an expiration equal to the parent close time is
  already expired, one second later is not, and an absent expiration never expires. Freeze checks precede this
  step, so a frozen and expired check returns `tecFROZEN`.
- [ESTIMASI] With a model parent close time of 800000000, expiration 800000000 returns `tecEXPIRED`, expiration
  800000001 passes preclaim, and expiration 1 passes own preflight (nonzero) but returns `tecEXPIRED` here.
- [FAKTA] Otherwise preclaim returns `tesSUCCESS` (`src/xrpld/app/tx/detail/CreateCheck.cpp:154`). Notably,
  preclaim never checks the creator's balance, the creator's reserve, or whether the creator holds `sfSendMax` at
  all; reserve is a doApply matter (A5) and the amount itself is never debited at creation (A6).

## A5. Apply: reserve and entry construction

- [FAKTA] `doApply` peeks the creator account entry; if absent, the result is `tefINTERNAL`, a line the source
  marks `LCOV_EXCL_LINE` (`src/xrpld/app/tx/detail/CreateCheck.cpp:160-162`).
- [FAKTA] The reserve compared is `accountReserve(sfOwnerCount + 1)`, tested against the balance before fees
  (`mPriorBalance`, `src/xrpld/app/tx/detail/Transactor.h:148`); a strict less-than returns
  `tecINSUFFICIENT_RESERVE` (`src/xrpld/app/tx/detail/CreateCheck.cpp:167-173`). `accountReserve(n)` is
  `reserve + n * increment` (`include/xrpl/protocol/Fees.h:48-52`). A prior balance exactly equal to the reserve
  passes.
- [FAKTA] The source comment gives the reason for the prior balance: the check counts against the creator's
  reserve, but dipping into the reserve to pay the fee is allowed
  (`src/xrpld/app/tx/detail/CreateCheck.cpp:164-166`).
- [ESTIMASI] With model fees reserve base 10000000 and increment 2000000, a creator with owner count 1 must have a
  prior balance of at least 14000000; 13999999 returns `tecINSUFFICIENT_RESERVE` and 14000000 passes. Owner count
  7 compares against 26000000.
- [FAKTA] The check sequence is the transaction's sequence value, from sequence or ticket
  (`src/xrpld/app/tx/detail/CreateCheck.cpp:175-178`), where `getSeqValue` returns the sequence proxy value
  (`src/libxrpl/protocol/STTx.cpp:230-234`). The entry is constructed at `keylet::check(account, seq)`
  (`src/xrpld/app/tx/detail/CreateCheck.cpp:178-179`).
- [FAKTA] Fields always written: `sfAccount` (creator), `sfDestination`, `sfSequence` (the same sequence value),
  and `sfSendMax` copied from the transaction (`src/xrpld/app/tx/detail/CreateCheck.cpp:181-185`).
  `sfSequence` is UINT32 code 4 (`include/xrpl/protocol/detail/sfields.macro:70`).
- [FAKTA] Fields written only when present in the transaction: `sfSourceTag`, `sfDestinationTag`, `sfInvoiceID`,
  and `sfExpiration`, each copied verbatim (`src/xrpld/app/tx/detail/CreateCheck.cpp:186-193`).
- [FAKTA] The entry is then inserted into the view (`src/xrpld/app/tx/detail/CreateCheck.cpp:195`), before either
  directory insert below. `sfPreviousTxnID` and `sfPreviousTxnLgrSeq` are required on the entry format (A1) but
  are never written by this transactor.

## A6. Apply: directories, owner count, negative space

- [FAKTA] Unless the destination is the creator, the check is inserted into the destination's owner directory;
  failure returns `tecDIR_FULL` (`LCOV_EXCL_LINE`), and success records `sfDestinationNode` from the directory
  page (`src/xrpld/app/tx/detail/CreateCheck.cpp:198-215`). `sfDestinationNode` is UINT64 code 9
  (`include/xrpl/protocol/detail/sfields.macro:147`).
- [ANALISIS] The self-destination guard on this step is unreachable through the modelled path, because own
  preflight already returned `temREDUNDANT` for that input (A2); it is modelled as written, not as reachable.
- [FAKTA] The check is then inserted into the creator's owner directory; failure returns `tecDIR_FULL`
  (`LCOV_EXCL_LINE`), and success records `sfOwnerNode`
  (`src/xrpld/app/tx/detail/CreateCheck.cpp:217-231`). `sfOwnerNode` is UINT64 code 4
  (`include/xrpl/protocol/detail/sfields.macro:142`).
- [FAKTA] Only after both directory steps does the creator's owner count increase by exactly 1, via
  `adjustOwnerCount(view(), sle, 1, viewJ)`, and the result is `tesSUCCESS`
  (`src/xrpld/app/tx/detail/CreateCheck.cpp:232-234`). The helper writes the adjusted `sfOwnerCount` back and
  updates the account entry (`src/libxrpl/ledger/View.cpp:1110-1126`).
- [ANALISIS] Partial-effect order matters for reading the code: on the destination `tecDIR_FULL` path the entry
  insert has already happened but neither directory record nor the owner-count change has; on the owner
  `tecDIR_FULL` path the destination node is already recorded. Whether those partial effects persist is a property
  of the surrounding apply machinery, which this pack does not model (A8).
- [ANALISIS] Negative space: creation never debits `sfSendMax` from the creator, never credits the destination,
  never requires the creator to hold the issued currency, and never deletes or modifies any existing entry other
  than the creator's owner count. `sfSendMax` is a recorded ceiling, not a movement of value at creation time.
- [ANALISIS] One check always costs exactly one owner-count unit and one reserve increment, regardless of amount,
  currency, or expiration; there is no banding by size.

## A7. Result codes and negative cases

- [FAKTA] `tesSUCCESS` is code 0 (`include/xrpl/protocol/TER.h:244`). The tem codes are sequential from
  `temMALFORMED = -299` (`include/xrpl/protocol/TER.h:87`): `temBAD_AMOUNT` -298, `temBAD_CURRENCY` -297, and
  `temBAD_EXPIRATION` -296 (`include/xrpl/protocol/TER.h:89-91`); `temINVALID_FLAG` -275, `temREDUNDANT` -274, and
  `temDISABLED` -272 (`include/xrpl/protocol/TER.h:111-114`).
- [FAKTA] `tefINTERNAL` is -192, sequential from `tefFAILURE = -199` (`include/xrpl/protocol/TER.h:166`,
  `include/xrpl/protocol/TER.h:173`). The tec codes are explicit: `tecDIR_FULL` 121
  (`include/xrpl/protocol/TER.h:287`), `tecNO_DST` 124 (`include/xrpl/protocol/TER.h:290`), `tecFROZEN` 137
  (`include/xrpl/protocol/TER.h:303`), `tecNO_PERMISSION` 139 (`include/xrpl/protocol/TER.h:305`),
  `tecINSUFFICIENT_RESERVE` 141 (`include/xrpl/protocol/TER.h:307`), `tecDST_TAG_NEEDED` 143
  (`include/xrpl/protocol/TER.h:309`), and `tecEXPIRED` 148 (`include/xrpl/protocol/TER.h:314`).
- [ANALISIS] Complete negative-case map, in the order the checks can first fire: missing required field
  (construction rejection, no TER); `featureChecks` off (`temDISABLED`); any non-universal flag bit, or the
  inner-batch bit without `featureBatch` (`temINVALID_FLAG`); check to oneself (`temREDUNDANT`); non-positive or
  illegal-native `sfSendMax` (`temBAD_AMOUNT`); bad currency (`temBAD_CURRENCY`); zero expiration
  (`temBAD_EXPIRATION`); generic preclaim failure (passthrough); destination absent (`tecNO_DST`);
  disallow-incoming flag under its feature, or pseudo-account destination (`tecNO_PERMISSION`); required
  destination tag missing (`tecDST_TAG_NEEDED`); global freeze, creator-line freeze, or destination-line freeze
  for an issued `sfSendMax` (`tecFROZEN`); expiration at or before parent close (`tecEXPIRED`); creator entry
  missing in doApply (`tefINTERNAL`); prior balance below reserve for one more owned object
  (`tecINSUFFICIENT_RESERVE`); directory full on either insert (`tecDIR_FULL`).
- [ANALISIS] Two codes each cover several distinct conditions: `tecNO_PERMISSION` covers the disallow-incoming flag
  and the pseudo-account destination, and `tecFROZEN` covers three freeze locations. A caller seeing only the code
  cannot tell which condition fired; the harness branch labels exist to keep those orders checkable.
- [FAKTA] The upstream test suite exercises headline paths including a check to oneself giving `temREDUNDANT`
  (`src/test/app/Check_test.cpp:420`), an absent destination giving `tecNO_DST`
  (`src/test/app/Check_test.cpp:455`), a missing required tag giving `tecDST_TAG_NEEDED`
  (`src/test/app/Check_test.cpp:462`), frozen issued amounts giving `tecFROZEN`
  (`src/test/app/Check_test.cpp:476`, `src/test/app/Check_test.cpp:500`), and an expired creation giving
  `tecEXPIRED` (`src/test/app/Check_test.cpp:549`).

## A8. Limitations: proven, modelled, unproven

- Source-proven [FAKTA]: format, gates, flag mask, branch order, freeze side selection, expiration boundary,
  reserve comparison, entry fields, directory order, owner-count effect, and result codes as cited above, at the
  single pinned commit named at the top. Behaviour at any other commit is out of scope.
- Modelled only [ANALISIS]/[ESTIMASI]: the harness mirrors that branch order in Python with synthetic inputs. It
  does not execute postfiatd, does not serialize transactions, and observes no ledger, so it cannot evidence
  consensus, fee, signature, sequence, delegation, or reserve behaviour beyond the arithmetic stated in the
  source. Account ids are modelled as plain integers for the freeze side comparisons, amounts as signed
  mantissa-like values, and all numeric examples are computed from the cited rules, not measured on a ledger.
- Unproven / not executed: paths the source marks `LCOV_EXCL_LINE` (the doApply `tefINTERNAL` return and both
  `tecDIR_FULL` returns) are modelled from the code text; no claim is made that upstream tests reach them. The
  doApply self-destination directory skip is unreachable through own preflight and is modelled as written.
  Partial-effect persistence after a failing doApply step, directory-page behaviour, cashing or cancelling the
  created check, and invariant enforcement are not analysed. The missing-required-field path produces no TER in
  the source; its harness label is a modelling label, flagged wherever it appears.
