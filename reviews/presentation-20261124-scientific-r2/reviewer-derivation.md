# Independent simulated AI derivation review

Snapshot 46f350a2dadebe1c7e87996c64db8bb965e7b34cd595f99a49cfebf8e1271212. I independently rehashed the manifest and all 61 payloads. All matched. I also rechecked all 18 parent-provenance payload hashes.

I compared the corrected candidate with the preceding immutable revision and with the pre-edit manuscript. All 66 equation and align environments, 13 citation commands, and three table and figure environments are byte-identical as multisets relative to the pre-edit manuscript. The parent action and current/reference conventions remain intact.

## Required findings and disposition

- DER-PRES-01 — main.tex:19. Resolved. The revised abstract attributes the microforce balance to stationarity and states separately that the phase-field law imposes irreversibility.
- DER-PRES-02 — sections/coupled_theory.tex:222 and :286. Resolved. The multiplier is identified as enforcing volume filling, and the interphase force and gravity are defined with the correct per-volume and per-mass conventions. The zero sum of interphase forces is stated before summing phase balances.
- No new required finding. Phase velocity, current and reference position, and stoichiometric conventions are defined before or near first use. The homogeneous benchmark narrative now states the zero-velocity assumption that gives zero spatial transport.

## Optional findings

- DER-PRES-03 — sections/coupled_theory.tex:91. Describing a shared diffuse crack field as cutting through both solids could be made more precise by saying one field represents the crack for both solids. The constituent energy equations already make the model scope clear.
- DER-PRES-04 — sections/coupled_theory.tex:326. Resolved. The reference normal and microtraction are named before the boundary equation. The reference/current area conversion remains stated.

ACCEPT
