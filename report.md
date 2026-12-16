# Postfiatd PermissionedDomainDelete Safety Assessment

Pinned upstream: postfiatorg/postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`. All file:line citations verified in a local checkout of that commit. Source: `src/xrpld/app/tx/detail/PermissionedDomainDelete.cpp` (86 lines) unless stated.

## Source inventory
- L27-L35 `preflight`: zero domain id `temMALFORMED` (L30-L32); else `tesSUCCESS`. No feature-gate function is defined in this file.
- L37-L53 `preclaim`: reads domain entry by ltPERMISSIONED_DOMAIN key (L40-L41); missing domain `tecNO_ENTRY` (L43-L44); non-owner `tecNO_PERMISSION` (L49-L50); else `tesSUCCESS`.
- L56-L84 `doApply`: peeks domain entry and owner node (L63-L65); owner-directory removal failure `tefBAD_LEDGER` with fatal log (L67-L74); asserts owner exists with non-zero owner count (L76-L79); decrements owner count by 1 (L80); erases domain entry (L81); returns `tesSUCCESS` (L83).

## Findings
- F1 (medium): deletion is owner-only; no check for domains still referenced elsewhere is present in this file.
- F2 (low): directory removal precedes erase and owner-count decrement, so a directory failure aborts before state changes in this function.
- F3 (info): no credentials feature gate in this file, unlike domain creation/modification.

## Claim-to-evidence index
- Preflight zero id: [source-derived] PermissionedDomainDelete.cpp#L27-L35; cases zero-domain-id, nonzero-domain-id.
- Preclaim existence/owner: [source-derived] PermissionedDomainDelete.cpp#L37-L53; cases missing-domain, account-deletion-domain-gone, non-owner-delete, owner-delete-ok.
- Directory removal + erase + owner count: [source-derived] PermissionedDomainDelete.cpp#L63-L83; cases delete-ok, delete-last-owned-object, delete-dir-remove-fails, delete-reserve-released-modelled.
- Account deletion interaction: [source-derived] PermissionedDomainDelete.cpp#L43-L44; case account-deletion-domain-gone. [unsupported] live deleted-account state.
- Resource exhaustion: [modelled] fee-bounded delete count; cases resource-exhaustion-1000-deletes, resource-exhaustion-fee-bound. [unsupported] live load test.
- Manifest integrity: [modelled] cases manifest-report.md, manifest-README.md, manifest-tamper-detected with full SHA-256 digests.

## Reproduction
`bash run_all.sh` verifies `evidence/SHA256SUMS` before regeneration, runs `harness/permissioneddomaindelete.py`, prints `harness=PASS`, regenerates and re-verifies the manifest. CI runs the same plus a tamper-abort job.
