"""Assemble current labeled, receipt-bound comparisons with an explicit scope page."""
from pathlib import Path
import datetime
import hashlib
import json
import shutil
import subprocess
import textwrap

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    root=Path('build/reference-model/wilson-landis')
    evidence=Path('validation/evidence/reference-model')
    # The dossier is refreshed as runs finish; preserve its previous bindings.
    history=Path('.archive/20261203-previous-work/benchmark-bundle-source-versions')
    history.mkdir(exist_ok=True)
    for previous in [root/'current-comparison-scope.pdf',
                     evidence/'current-benchmark-comparison-bundle.json']:
        if previous.exists():
            archived=history/(previous.stem+'-'+digest(previous)[:16]+previous.suffix)
            if archived.exists():
                assert digest(archived)==digest(previous)
            else:
                shutil.copy2(previous,archived)
    specifications=[
        ('figure-01-labeled.pdf','geometric-illustrations'),
        ('figure-02-labeled.pdf','completed-benchmark-stages'),
        ('figure-03-labeled.pdf','completed-benchmark-stages'),
        ('figure-04-eg-explicit-diffuse-refined-labeled.pdf','figure-04-eg-explicit-diffuse-refined-labeled'),
        ('figure-04-evolving-damage-diagnostic-labeled.pdf','figure-04-evolving-damage-diagnostic-labeled'),
        ('figure-04-reservoir-three-level-refinement-labeled.pdf','figure-04-reservoir-three-level-refinement-labeled'),
        ('figure-05-line-seed-three-meshes-labeled.pdf','figure-05-line-seed-three-meshes-labeled'),
        ('figure-05-additional-length-comparison-labeled.pdf','figure-05-additional-length-comparison-labeled'),
        ('figure-05-admissibility-diagnostic-labeled.pdf','figure-05-admissibility-diagnostic-labeled'),
        ('figure-05-integration-prefix-labeled.pdf','figure-05-integration-prefix-labeled'),
        ('figure-05-three-rule-prefix-labeled.pdf','figure-05-three-rule-prefix-labeled'),
        ('figure-05-completed-length-quadrature-controls-labeled.pdf','figure-05-completed-length-quadrature-controls-labeled'),
        ('figure-06-toughness-reference-labeled.pdf','kgd-toughness-reference'),
        ('figure-06-corner-viscosity-transient-labeled.pdf','figure-06-corner-viscosity-transient-labeled'),
        ('figure-06-printed-viscosity-initial-transient-labeled.pdf','figure-06-printed-viscosity-initial-transient-labeled'),
        ('figure-06-storage-control-labeled.pdf','figure-06-storage-control-labeled'),
        ('figure-06-completed-domain-prefixes-labeled.pdf','figure-06-completed-domain-prefixes-labeled'),
        ('figure-06-kgd-quadrature-diagnostic-labeled.pdf','figure-06-kgd-quadrature-diagnostic-labeled'),
        ('figure-06-aperture-estimator-t0p1-labeled.pdf','figure-06-aperture-estimator-t0p1-labeled'),
        ('figure-07-reference-targets-labeled.pdf','figure-07-reference-targets-labeled'),
        ('figure-08-merger-prefix-fields-labeled.pdf','merger-interrupted-prefix-comparison-labeled'),
        ('figure-08-pressure-drop-damage-labeled.pdf','figure-08-pressure-drop-damage-labeled'),
        ('figure-09-merger-prefix-pressure-labeled.pdf','merger-interrupted-prefix-comparison-labeled'),
        ('figure-09-audited-printed-prefix-labeled.pdf','figure-09-audited-printed-prefix-labeled'),
        ('figure-09-failed-printed-continuation-labeled.pdf','figure-09-failed-printed-continuation-labeled'),
        ('figure-09-fixed-seed-startup-refinement-labeled.pdf','figure-09-fixed-seed-startup-refinement-labeled'),
        ('figure-09-h1-seed-geometry-startup-labeled.pdf','figure-09-h1-seed-geometry-startup-labeled'),
        ('figure-09-inventory-diagnostic-labeled.pdf','figure-09-inventory-diagnostic-labeled'),
        ('figure-10-labeled.pdf','geometric-illustrations'),
        ('figure-11-orientation-length-diagnostic-labeled.pdf','figure-11-orientation-length-diagnostic-labeled'),
        ('figure-11-selected-source-openings-labeled.pdf','figure-11-selected-source-openings-labeled'),
        ('figure-11-pressure-penalty-diagnostic-labeled.pdf','figure-11-pressure-penalty-diagnostic-labeled'),
        ('figure-11-discretization-reference-labeled.pdf','figure-11-discretization-reference-labeled'),
        ('figure-11-periodic-reference-labeled.pdf','figure-11-periodic-reference-labeled'),
        ('figure-11-mechanical-opening-diagnostic-labeled.pdf','figure-11-mechanical-opening-diagnostic-labeled'),
        ('figure-11-printed-trace-comparison-labeled.pdf','figure-11-printed-trace-comparison-labeled'),
        ('figure-11-localization-comparison-labeled.pdf','figure-11-localization-comparison-labeled'),
        ('figure-11-fullrange-stopped-prefix64-labeled.pdf','figure-11-fullrange-stopped-prefix64-labeled'),
        ('figure-11-completed-conductance78-labeled.pdf','figure-11-completed-conductance78-labeled')]
    bindings=[];pdfs=[]
    for filename,receipt_name in specifications:
        path=root/filename;rp=evidence/(receipt_name+'.json');r=json.loads(rp.read_text())
        expected=r.get('artifacts',{}).get(str(path))
        if expected is None:
            assert r.get('artifact')==str(path),receipt_name
            expected=r['artifact_sha256']
        assert digest(path)==expected,path
        pdfs.append(path)
        bindings.append(dict(pdf=str(path),pdf_sha256=expected,receipt=str(rp),receipt_sha256=digest(rp)))
    supplements=[]
    for filename in ['gas-water-coinjection-vs-water-t8-observables','injection-source-symmetry-diagnostic','point-source-trace-correction','arithmetic-point-water-gas-n8-t3p2-observables','finite-well-water-gas-n8-t3p2-observables','finite-well-water-three-mesh-adjacent-changes','finite-well-water-gas-three-mesh-comparison','finite-well-six-case-admissibility','finite-well-completed-n16-time-controls-labeled-r2']:
        supplement=Path('build/reference-model')/(filename+'.pdf')
        rp=evidence/(filename+'.json');r=json.loads(rp.read_text())
        assert r['artifact']==str(supplement) and r['artifact_sha256']==digest(supplement)
        supplements.append(supplement)
        bindings.append(dict(pdf=str(supplement),pdf_sha256=digest(supplement),receipt=str(rp),receipt_sha256=digest(rp)))

    fig=plt.figure(figsize=(8.27,11.69),layout='constrained')
    ax=fig.add_axes([.07,.04,.86,.92]);ax.axis('off')
    y=.98
    def paragraph(value,size=10,weight='normal',gap=.015):
        nonlocal y
        lines=textwrap.wrap(value,width=92 if size<=10 else 67)
        ax.text(0,y,'\n'.join(lines),va='top',fontsize=size,weight=weight,linespacing=1.35)
        y-=len(lines)*(.0179 if size<=10 else .023)+gap
    paragraph('Wilson–Landis benchmark comparisons',17,'bold')
    paragraph('Current finite-deformation results — incomplete verification dossier',12,'bold')
    paragraph('Generated '+datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d %H:%M UTC'),9)
    paragraph('All new simulation plots use the sole active finite-deformation solid law. Pressure and saturation use enriched Galerkin spaces where those balances are solved, and displacement is quadratic. Geometric illustrations and prescribed-state flow tests have narrower scopes stated in their captions.')
    paragraph('Flow assumptions: earlier Wilson–Landis flow plots use the retained deviatoric flux-gradient benchmark. Printed Eq. (2.60) subtracts one third of the gradient trace. New audited printed-stress pages cover orientation and viscosity-regime injection through volume 0.1; discrepancies remain. The gas–water supplement uses intrinsic Newtonian shear. All use the same finite solid law.',9)
    paragraph('Status by published figure',12,'bold')
    rows=[
        ('1, 10','Geometric illustrations; these pages do not verify constitutive behavior.'),
        ('2–3','Fresh fixed-state channel comparisons. Opening, cutoff and permeability assumptions are recorded.'),
        ('4','Same-mesh reservoir: three temporal and spatial levels audited. Source material, reservoir motion, phase-field history and fluid-compressibility assumptions remain explicit; remaining differences are quantified.'),
        ('5','Positive-pore a5 L7/L9 and a10 L7 controls are complete. The a5 peaks differ 0.00172%; the a10 peak is 4.24% above LEFM and 6.75% above the nearby source marker. The corrected page records the actual clamped square boundary. Different control/exterior assumptions, libraries and missing length/mesh/load convergence prevent reproduction.'),
        ('6','R40/R400 printed-stress segments reach volume 0.1 with complete mass/work and sampled pore audits. Endpoint pressure falls 3.81%; refined intervals, steps, restart and libraries also differ. Broad digitized stroke bounds are shown. Startup pressure is clipped. Full range and source boundary matching remain open.'),
        ('7','Published target profiles at approximate half-lengths 25, 50 and 75, with an independent toughness reference. Coupled MOOSE profiles at these lengths remain pending.'),
        ('8–9','Both printed-stress continuations stop before merger: Eprime at volume 0.46773 and sigma0 at 0.32977, with audited positive-pore prefixes. The sigma0 prefix ends 13.86% above the source curve. Seed/grid controls show strong startup sensitivity. Full merger and source-resolution comparisons remain unmet.'),
        ('11','The original sweep stopped after 64 accepted cases at a cell-mass gate. Qualified binary loading completes all 14 tail cases with unchanged actual-load mass/work gates. The combined 78-case conductance comparison spans the aperture range; RMS source-marker difference is 20.55 percentage points. Source geometry/domain and convergence remain unmatched. The original failed unit-load audit is preserved.')]
    for number,value in rows:paragraph('Figure '+number+': '+value,9,gap=.009)
    paragraph('Gas–water supplements: all six spatial cases and both n16 half-step trajectories pass phase/cell mass and all-saved-state pore checks through time 3.2. At n16, halving the step changes endpoint pressure below 0.0009%; startup differences reach 0.86% of peak. Rank counts also differ. At n32, gas reduces pressure 3.04% and damage growth 4.54%; spatial convergence remains unresolved.',9)
    cover=root/'current-comparison-scope.pdf';fig.savefig(cover);plt.close(fig)
    output=Path('build/reference-model/wilson-landis-benchmark-comparison.pdf')
    prior=None
    if output.exists():
        prior=digest(output)
        archive=Path('.archive/20261203-previous-work')/('benchmark-bundle-'+prior[:16]+'.pdf')
        if not archive.exists():shutil.copy2(output,archive)
    subprocess.run(['pdfunite',str(cover),*[str(p) for p in pdfs],*[str(p) for p in supplements],str(output)],check=True)
    result=dict(scope='Current labeled partial dossier; full objective and final acceptance remain incomplete',
                output=str(output),output_sha256=digest(output),cover=str(cover),cover_sha256=digest(cover),
                prior_bundle_sha256=prior,inputs=bindings,
                driver_sha256=digest(__file__))
    (evidence/'current-benchmark-comparison-bundle.json').write_text(json.dumps(result,indent=2)+'\n')
    print(output)


if __name__=='__main__':main()
