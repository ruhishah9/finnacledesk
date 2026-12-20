# G.U.I.D.E. State: Module 5

**Current stage:** Finish  
**Stages completed:** Start, Requirements, Execution Plan, Code Generation Plan, Code and Test Run

This is Module 5: Signed Approve and Reject links with "first click wins".

## What we're building

Four functions in `links.py`:
1. `sign()` - HMAC-SHA256 signature
2. `make_token()` - Build the signed token
3. `check_token()` - Validate signature, form, and expiry
4. `record_decision()` - Atomic "first click wins" database update
