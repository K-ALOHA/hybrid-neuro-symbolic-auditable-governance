# Failure Matrix Summary

Total active scenarios analyzed: 73
Total mismatches observed: 70

## Category breakdown

- Decision-controller failure: 4 scenarios (S031, S032, S041, S042)
- Legitimate unresolved ambiguity: 2 scenarios (S029, S030)
- Policy condition evaluation failure: 28 scenarios (S033, S035, S036, S037, S043, S044, S048, S049, S053, S056, S057, S063, S064, S068, S069, S072, S074, S077, S078, S080, S081, S084, S088, S095, S096, S098, S099, S100)
- Policy trigger failure: 7 scenarios (S024, S039, S045, S055, S066, S085, S097)
- Route propagation failure: 32 scenarios (S034, S038, S040, S046, S047, S050, S051, S052, S054, S058, S059, S060, S061, S062, S065, S067, S070, S071, S073, S075, S076, S079, S082, S083, S086, S087, S089, S090, S091, S092, S093, S094)

## Notes
- This matrix compares the frozen gold labels against the current Neuro-Symbolic pipeline output on the active 73-scenario benchmark set.
- Route and policy mismatches are preserved as semantic evidence; they are not benchmark-optimized adjustments.
- Remaining mismatches are grouped by the earliest wrong stage in the decision pipeline.
