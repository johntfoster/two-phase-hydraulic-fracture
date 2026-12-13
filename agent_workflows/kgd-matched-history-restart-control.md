# Time-sequence extension control

`KGD-extended-time-sequence-restart-r1.json` in the reference-model evidence
directory records a one-element test of du/dt=1 with u(0)=0. It isolates the
time-sequence and restart mechanism; it verifies no fracture equation or
physical mass/work ledger.

The direct run uses times0,0.1,0.2,0.3,0.4. A separate first chunk stops at0.2
with only the first three times in its input. Giving recovery the extended
input retains the saved sequence and produces no new advance. Its three
saved states are identical to the first chunk.

A restart from the same checkpoint, using
`Problem/restart_file_base` and `use_last_t_for_end_time=false`, starts at the
saved time0.2 and advances through0.3 to0.4. Its solution agrees with u=t
within the declared absolute1e-14 tolerance. The explicit endpoint matters:
the framework restart branch inserts sequence entries strictly before the
end time and appends the endpoint when the last-sequence-time option is false.
The executable and library file hashes remain unchanged. This fixture does
not attest a loaded multi-rank fracture library.

The next control is a fracture checkpoint readback and overlap on an already
solved interval, after the corrected matched-history replay passes its six
physical audits. Use the same application, MPI rank count, physical rows and
solver tolerances. Verify the actual loaded libraries, saved old-state
fields, exact accepted times and physical ledgers. Preserve the raw restarted
output separately from any combined history used by the auditors. Do not
extend the matched-history study on the strength of the scalar fixture alone.

The earlier source inspection and restriction remain recorded in
`kgd-matched-history-extension.md`. No running replay input was changed by
this control. The KGD pressure discrepancy and physical-opening resolution
requirements remain outstanding.
