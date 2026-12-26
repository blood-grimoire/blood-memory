<p align="center"><img src="assets/logo.png" alt="Blood Memory" width="280"></p>

# Blood Memory

**Status:** ✅ CAST — built and verified 2026-12-25
**Stance:** Open — Local. **Capabilities:** the first-party `pkg/http` package's declared set (`Clock`, `Fs`, `Net`, `Process`, `Random`, `Scheduler`) plus this spell's own `Fs` reads and `Stdio`, the `Clock`, and `Stdio`.
**Writing:** the Ledger writing (Batch D). This chapter speaks to COM-03, COM-06, COM-07, and COM-11. No COM gate is marked passed by this chapter; the battery stands 0/12.

Inspect Hook state entries and return their keys and values in a normalized shape. The read is the `ledger_entry` hook-state form the Hookcraft lane proved live on the Pulse (log 0008): account, namespace id, and the key right-aligned in a 32-byte field. One entry per run, exactly the proven shape, no new surface. **The spell never signs. The spell never submits.**

## Protocol

```
$ blood_memory fixtures/policy-lab.txt rJDxdW4oex8KsgPbb3bBSd9XwYWGrCCAJR DD3A53817945ECAFD78A2BA6EB90D4B3A71F57BEABBA0984C2E92A375C154451 0000000000000000000000000000000000000000000000000000005052494345 http://127.0.0.1:8921/
MEMORY account=rJDxdW4oex8KsgPbb3bBSd9XwYWGrCCAJR namespace=DD3A53817945ECAFD78A2BA6EB90D4B3A71F57BEABBA0984C2E92A375C154451 key=0000000000000000000000000000000000000000000000000000005052494345 data=000000000027AC40 previous_txn=6EC3E5826A94B0734BD7A4FFC7C08E6B329B6D23116D5F69F6FCF29B3B6FB541 previous_ledger=15238164
WITNESS node=http://127.0.0.1:8921/ ledger_index=15247644 retrieved_unix=1798261798 validated=true
```

The full verdict set and the failure modes stand in [SPELL.md](SPELL.md) and in the source header of `main.blood`.

## Proof tier

The Blood binary's tier is the **fixture tier**: the Mock carries the recorded Pulse PRICE capture. The **live tier stands in the cross-check**: memory.py reads PRICE, LTIME, and UPDN from the live Xahau testnet node over HTTPS and they agree key for key with the recorded captures. The spell speaks no https (pkg/tls is unaudited), and the chapter claims no live run for the binary.

## Caller

`memory.py` is the independent cross-check. It ports the spell's work to Python and runs the Blood binary against the lab double, against denying and proxy routes, and reads the live Xahau testnet itself where the chapter claims a live tier.

- `python3 memory.py check` — every line must read AGREE

## Receipts (2026-12-25)

- `blood check` ok · `blood lint` 0 findings · `blood test` **3 of 3**
- Binary: `blood_memory`, 1,838,720 bytes, native ELF
- Lab run: Blood Mock served the recorded Pulse PRICE capture (taken from the live node 2026-12-25) and the spell rendered it whole
- L2 battery: **3 shape refusals** (short key, non-hex namespace, malformed account) — **zero reached the Mock**, counted by the tallying proxy; the positive control through the same proxy passed
- Live reads (cross-check, HTTPS): the Pulse entries PRICE (000000000027AC40), LTIME, and UPDN read back from the live node agree key for key with the recorded captures
- Cross-check: `memory.py check` — **AGREE** on all 7 cases

## The law

Blood is an early pre-alpha language. Nothing in this org touches keys, payments, or production systems. Every spell declares its reach in its own source, and the compiler enforces the declaration. A manifest describes intent. Only the compiler, the execution environment, and independent tests enforce it.

*Agents bound by Blood.*
