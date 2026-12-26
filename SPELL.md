# Blood Memory — the spell

**Status:** Cast

## Purpose

The spell reads one Hook state entry through the `ledger_entry` hook-state form the court's Hookcraft lane proved live (cookbook chapter "pulse", log 0008): the request names the account, the namespace id, and the key right-aligned in a 32-byte field; the node returns the HookState object; the field HookStateData holds the value bytes. Memory generalizes exactly that one proven read shape into a named spell — account, namespace, and key as arguments — and grows no new surface: one entry per run.

## The law of this spell

Memory never signs. Memory never submits. The spell holds no keys. Its only method is a `ledger_entry` read, and a read changes nothing on any ledger. No code path in this spell builds a transaction, a signature, or a submission.

## Stance

- **Stance:** Open — Local.
- **Declared capabilities:** the first-party `pkg/http` package declares Clock, Fs, Net, Process, Random, and Scheduler. This spell's own source adds an Fs read of the policy file, the Clock for the witness line,, and Stdio. The declared set is wide because the package's set is wide. The fact is reported, not hidden.
- **Stated plainly:** the spell reads only the files named in its arguments and queries only the node the policy admits. Those are disciplines of this spell's code. The capability grant itself is the wide one above, and no narrower grant is claimed.

## Protocol

Usage: `blood_memory <policy-file> <account> <namespace-id> <key> [node-url]`. The node defaults to `http://xahau-test.net:51234/`, the Xahau testnet node in a plain-HTTP form. The verdict set stands in the source header of `main.blood`, and the protocol block in README.md shows a real run.

- Exit 0 on a rendered entry, or on an absent entry (the node's entryNotFound renders as state=absent, a fact, not a failure).
- Exit 1 on a Gate denial, a node error, or a transport failure.
- Exit 2 on a shape, policy, or usage error, before any wire contact.

## The rendering

- The entry renders with its key as the ledger spells it (the node's own HookStateKey), its HookStateData verbatim, and the PreviousTxnID and PreviousTxnLgrSeq that name the last write.
- An absent entry renders as `state=absent`. The spell never invents a value for an entry that does not stand.
- The witness line names the node, the response's ledger_index, the retrieval time, and the validated flag.

## Limits

One entry per run, one request per run. The response limit is 1,048,576 bytes, the house ceiling, enforced at the wire by `pkg/http`. The request timeout is 20 seconds. Plain HTTP only: `pkg/tls` stays unaudited and unused.

## Failure modes

- A denied node earns no wire contact.
- A malformed account, namespace, or key earns its shape error with no wire contact and no policy judgement.
- A node error other than entryNotFound renders in the node's own word.
- An undecodable reply earns `bad_response`. The spell never renders a partial result as if it were whole.

## Proof tier

The Blood binary's tier is the **fixture tier**: the court's Mock carries the recorded Pulse PRICE capture from the live node, and the spell renders it whole. The **live tier stands in the cross-check**: memory.py reads the Pulse entries PRICE, LTIME, and UPDN from the live Xahau testnet node over HTTPS and compares them key for key with the recorded captures — all three AGREE. The spell itself speaks no https, so no live claim is made for the binary; the chapter states the split in the open.

## Communion battery

This spell speaks to COM-03 (destination policy), COM-06 (resource limits), COM-07 (response validation), and COM-11 (execution evidence). This chapter marks no COM gate passed. The battery stands 0/12 until a dedicated qualification run.
