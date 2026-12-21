# Bridgette source origins and merge discipline

Primary upstream: https://github.com/cbcoutinho/nextcloud-mcp-server

Personal Edition (PE) simplification inspiration: https://github.com/Rello/nextcloud-dynamic-mcp-server

Rello informs PE simplification: a compact discovery/search/call interface
for APIs exposed by Nextcloud ocs_api_viewer, rather than enumerating every
discovered endpoint as a separate tool. The retained PE implementation also
keeps the curated tools. This inspiration applies to PE; it does not redefine
the Multi-user authentication or tenancy model.

The retained v2.16.1 README explicitly credits Rello. This acknowledgement is not evidence that the
Rello repository was merged into Bridgette's Git ancestry.

## Recovery source pins

| Line | Original retained release commit | Common ancestor with current primary upstream |
|---|---|---|
| 1.12.x | `77eb66caea315249315b3eacb5337f784f8a5ebc` | `009243bd729c5adabc4a236ee3a9879b6f6a1ca0` |
| 2.x | `6525b8ba72ea32eb732b8c6a103331dbe1794e19` | `29e8a6943008fa9ff9848cabe3dd10852e89dfd8` |

Observed primary upstream master: `71253a6648b3ec2522af97e2539438479a113404`.
Observed inspiration main: `bc2c042ca6819b027437043e16eef8ccf69562b8`.

## Reproducible remote setup

```sh
git remote add upstream https://github.com/cbcoutinho/nextcloud-mcp-server.git
git remote add inspiration https://github.com/Rello/nextcloud-dynamic-mcp-server.git
git fetch --no-tags upstream
git fetch --no-tags inspiration
```

Retain the original ancestry for both maintenance lines. Merge primary upstream
on a review branch with an explicit merge commit, resolve each conflict, then
verify regression tests and both Personal and Multi-user behavior before
advancing a maintained branch. Keep a recoverable pre-merge ref and review the
resulting diff. A mechanically conflict-free merge is not functional acceptance.

Track Rello changes separately. Record the exact source revision and attribution
for any adopted implementation; first verify its licence permits that reuse.
Do not create an unrelated-history or empty merge merely to claim two parents.
GitHub's single fork-parent relationship is separate from these two source origins.

This document changes no runtime source and authorizes no deployment.

## Publication recovery (2026-12-21)

The restored repository is https://github.com/pi0n00r/bridgette. The separate Nextcloud app remains https://github.com/pi0n00r/bridgette-app.

The original standalone history is retained privately. This publication copy removes private email metadata and historical private workspace details; affected commit IDs therefore differ. Commit counts and parent relationships were checked, and both exact primary-upstream merge bases above remain unchanged. No synthetic unrelated-history merge was introduced.

| Source line | Publication branch | Restored tag | Publication commit |
|---|---|---|---|
| 1.12.x | `maintenance/1.12.x` | `v1.12.25` | `d93ff713d11998bc4613de60e8b410bcbb1bc4d2` |
| 2.x | `maintenance/2.x` | `v2.16.1` | `3f6031d1ff8258fba245513078158dedde9c3ac6` |

Both current source trees are byte-identical to their retained release trees. Both retain their original licences and attribution. These are restored source tags, not newly built or deployed releases.

### Edition selection

- 1.12.x contains the historical single-user and multi-user authentication paths controlled by `MCP_DEPLOYMENT_MODE`; it predates the explicit `BRIDGETTE_EDITION` selector.
- 2.x includes both PE and MU in one tree: `BRIDGETTE_EDITION=personal` or `multi_user`. See [edition documentation](bridgette-editions.md).
- Rello is the credited PE simplification inspiration. Primary-upstream Git ancestry is preserved; Rello is not falsely represented as an existing merge parent.

GitHub Actions remain disabled during recovery. Restoring source does not prove current packages or production deployment. Future upstream changes must use reviewed merge branches and PE/MU regression testing.

