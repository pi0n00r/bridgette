<!--
AI-NOTICE:Schema-Version=0.1
AI-NOTICE:License=AGPL-3.0-or-later
AI-NOTICE:Author=Gary Bajaj
AI-NOTICE:Scope=file
AI-NOTICE:Contact=https://github.com/pi0n00r/bridgette/issues
-->

# Bridgette v1.12.26

This stable-line source update bounds the verified-token cache to 4,096
entries and evicts the least recently used entry first. The change applies to
both MCP and management-token cache entries without changing token validation
or the existing cross-client login behavior. Focused tests cover eviction and
cache-hit ordering.

The earlier 1.12.x calendar, credential-redaction, PDF, and search-access
backports remain in place. This release does not merge the 2.x feature train,
change the Bridgette App, or claim a production deployment. Container package
publication has a separate qualification gate.
