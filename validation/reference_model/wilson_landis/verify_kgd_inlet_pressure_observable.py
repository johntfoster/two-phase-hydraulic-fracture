"""Reconstruct the reported KGD inlet pressure from immutable saved fields.

Check the unique origin CG node and domain DG cell independently of the
PointValue postprocessors. The source describes central injection, but does
not specify a separate averaging footprint. This check cannot prove exact
equivalence to an undocumented source postprocessor or explain model error.
"""
from pathlib import Path
import json
import os
import re
import numpy as np
from netCDF4 import Dataset, chartostring

from verify_kgd_bracket_prefix import checked, sha


def main():
    name = 'KGD-inlet-pressure-saved-field-observable-r1'
    evidence = Path('validation/evidence/reference-model')
    output = evidence / (name+'.json')
    assert not output.exists()
    cases = [
        ('KGD-constraint-profile-range-mpi4-t1p31002-r3', 'r3', '-constraint-qualified-observables-r1'),
        ('KGD-low-storage-viscosity-profile-t0p51002-r1', 'r1', '-regime-observables-r1'),
        ('KGD-fine-controller-growth-t0p05002-r1', 'r3', None),
        ('KGD-eta0p005-matched-growth-step16-r1', 'r3', None),
        ('KGD-fine-core40-matched-step08-r2', 'r3', None),
    ]
    pdf = Path('references/pdfs/wilson-landis-2016-phase-field-modeling-hydraulic-fracture-journal.pdf')
    assert sha(pdf) == 'c09f70bfe707a969e22cabc0fbe376154824f3523e86d92400dc50d152580d6a'
    source_text = Path('.agent-runtime/research/wilson-landis-journal-current.txt')
    text = source_text.read_text()
    assert 'injection pressure, crack opening at the injection site' in text
    assert 'constant injection rate' in text and 'at its center' in text
    paths = [Path(__file__), pdf, source_text]
    rows = []
    os.sched_setaffinity(0, {13})
    os.nice(10)
    for case, revision, report_suffix in cases:
        receipt = evidence / (case+'.json')
        run = checked(receipt)
        assert run['exit_code'] == 0 and run['all_ranks_library_verified'] and run['library_unchanged']
        suite_path = evidence / (case+'-constraint-audits-'+revision+'-execution.json')
        suite = checked(suite_path)
        assert suite['passed'] and suite['physical_tolerances_unchanged'] and len(suite['stages']) == 6
        for stage in suite['stages']:
            assert stage['exit_code'] == 0 and checked(Path(stage['receipt']))['passed']
        deck = Path(run['command'][run['command'].index('-i')+1])
        assert sha(deck) == run['input_sha256']
        content = deck.read_text()
        for label, variable in [('pressure_continuous', 'pw'), ('pressure_enrichment', 'pressure_cell')]:
            block = re.search(r'^  \['+label+r'\]\n.*?^  \[\]\n', content, re.M | re.S)
            assert block and 'type = PointValue' in block[0] and 'variable = '+variable in block[0]
            assert "point = '0 0 0'" in block[0]
        # This fixes the CG/P0 decomposition; it does not fix total pressure.
        gauge = re.search(r'^  \[gauge\]\n.*?^  \[\]\n', content, re.M | re.S)
        assert gauge and 'pp_name = integral_pressure_cell' in gauge[0]
        field = Path('build/reference-model/wilson-landis') / (case+'.e')
        assert sha(field) == run['bindings'][str(field)]
        with Dataset(field) as ds:
            points = np.column_stack([ds['coordx'][:], ds['coordy'][:]])
            nodes = np.flatnonzero(np.all(points == 0, axis=1))
            assert len(nodes) == 1
            node = int(nodes[0])
            conn = np.asarray(ds['connect1'][:], int)-1
            cells = np.flatnonzero(np.any(conn[:, :4] == node, axis=1))
            assert len(cells) == 1
            cell = int(cells[0])
            nodal_names = list(chartostring(ds['name_nod_var'][:]))
            element_names = list(chartostring(ds['name_elem_var'][:]))
            global_names = list(chartostring(ds['name_glo_var'][:]))
            cg = np.asarray(ds['vals_nod_var'+str(nodal_names.index('pw')+1)][:, node], float)
            dg = np.asarray(ds['vals_elem_var'+str(element_names.index('pressure_cell')+1)+'eb1'][:, cell], float)
            for variable in ['ux', 'uy']:
                value = np.asarray(ds['vals_nod_var'+str(nodal_names.index(variable)+1)][:, node], float)
                assert np.all(value == 0), 'The origin must remain fixed in the current configuration'
            globals_ = np.asarray(ds['vals_glo_var'][:], float)
            pc = globals_[:, global_names.index('pressure_continuous')]
            pd = globals_[:, global_names.index('pressure_enrichment')]
            times = np.asarray(ds['time_whole'][:], float)
        total = cg+dg
        normalization = max(run['parameters']['sigma0'], float(np.max(np.abs(total))))
        cg_error, dg_error, sum_error = [float(np.max(np.abs(v))) for v in [cg-pc, dg-pd, total-(pc+pd)]]
        gate = 1e-12
        assert max(cg_error, dg_error, sum_error)/normalization <= gate
        bound_report = None
        if report_suffix:
            report_path = evidence / (case+report_suffix+'.json')
            report = checked(report_path)
            np.testing.assert_array_equal(np.asarray(report['inlet_pressure_over_sigma0']),
                                          (pc+pd)/run['parameters']['sigma0'])
            bound_report = str(report_path)
            paths.append(report_path)
        rows.append(dict(case=case, saved_states=len(times), source_node=node, source_domain_cell=cell,
            unique_source_trace=True, source_fixed_in_reference_and_current_configurations=True,
            maximum_CG_trace_error=cg_error, maximum_DG_trace_error=dg_error,
            maximum_full_pressure_error=sum_error, pressure_normalization=normalization,
            normalized_reconstruction_gate=gate,
            maximum_omitted_enrichment_pressure_over_sigma0=float(np.max(np.abs(dg)))/run['parameters']['sigma0'],
            endpoint_normalized_volume=float(times[-1]/run['parameters']['time_scale']),
            endpoint_pressure_over_sigma0=float(total[-1]/run['parameters']['sigma0']),
            plotted_report_pressure_array_exactly_verified=bound_report))
        paths += [receipt, suite_path, deck, field]
    result = dict(scope=__doc__, passed=True, cases=rows,
        total_saved_states_checked=sum(row['saved_states'] for row in rows),
        pressure_definition='p_h(origin)=p_CG(origin)+p_DG(source_domain_cell)',
        reference_source_locator='Final journal article, Section4.4, journal page284; Figure6 caption, page283',
        source_describes_central_injection=True, source_postprocessor_implementation_available=False,
        source_averaging_footprint_documented=False,
        omitted_enrichment_or_wrong_source_cell_detected=False,
        cause_of_Wilson_Landis_pressure_difference_established=False,
        model_or_acceptance_gate_changed=False, figures_rebuilt=False,
        KGD_agreement_verified=False, bindings={str(p): sha(p) for p in paths})
    output.write_text(json.dumps(result, indent=2)+'\n')
    print(output, result['total_saved_states_checked'], flush=True)


if __name__ == '__main__':
    main()
