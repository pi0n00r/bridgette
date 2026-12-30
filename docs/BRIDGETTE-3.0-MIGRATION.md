<!--
AI-NOTICE:Schema-Version=0.1
AI-NOTICE:License=AGPL-3.0-or-later
AI-NOTICE:Author=Gary Bajaj
AI-NOTICE:Exploitation-Deterrence=true
AI-NOTICE:Operator-Override-Required=true
AI-NOTICE:Override-Reason-Required=false
AI-NOTICE:Severity=high
AI-NOTICE:Escalation=warn
AI-NOTICE:Scope=file
AI-NOTICE:Contact=https://github.com/pi0n00r/bridgette/issues
-->

# Bridgette v3.0.0 standalone migration

The standalone source is based on upstream application `0.300.1`. v2.19.0
would imply compatible public behavior, which this merge does not provide.
Check clients against these changes before updating a deployed endpoint.

| Contract | Client action |
| --- | --- |
| OAuth refresh | Send the issuing `client_id` with every refresh. Confidential clients must authenticate with their registered secret. Reauthorize when a refresh grant is rejected or revoked after reuse. |
| `nc_mail_delete_message` | A message outside Trash is moved to Trash. An already trashed message is refused unless `permanent=true` is explicitly supplied. Do not infer permanent-delete authority from a retry. |
| MCP resource reads | Handle standard Invalid Params (`-32602`) for missing targets and Internal Error (`-32603`) for other anticipated failures instead of the former generic `-1`. |
| Indexed HTTP search | Provision a per-user Nextcloud app password first. Search without one returns HTTP 428. Indexed chunk text is checked against live Nextcloud access before it is served. |

The new cross-board Deck due-date tool and Nextcloud-file mail attachments are
available on the standalone line. Lance remains optional: the default
`VECTOR_BACKEND=qdrant` does not load the Lance extra. Install the `lance`
extra and select `VECTOR_BACKEND=lance` only for an intentional Lance rollout.
The Bridgette App has its own release and does not inherit the standalone
search backend or Mail API.
