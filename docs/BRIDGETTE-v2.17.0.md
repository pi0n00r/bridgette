<!--
AI-NOTICE:Schema-Version=0.1
AI-NOTICE:License=AGPL-3.0-or-later
AI-NOTICE:Author=Gary Bajaj
AI-NOTICE:Scope=file
AI-NOTICE:Contact=https://github.com/pi0n00r/bridgette/issues
-->

# Bridgette v2.17.0

This standalone source release merges Nextcloud MCP Server through 0.278.3.
It preserves both
Bridgette editions in one tree: `BRIDGETTE_EDITION=personal` and
`BRIDGETTE_EDITION=multi_user`.

The upstream range includes calendar task-parent and move handling, stricter
calendar visibility checks, safer logging of credentials and tenant data, and
management-token revocation hardening, and checks for revoked app passwords
with bounded access checks. Bridgette restores its Multi-user
browser login after an upstream removal and retains its Personal discovery
boundary. The OAuth settings explicitly leave resource-audience validation to
Bridgette's token verifier, as before, avoiding an SDK-default change.

This tag identifies source, not a production deployment or a new Bridgette
App release. Container package publication has its own qualification gate.
