"""Bind the qualified maintained fine KGD endpoint to the canonical manuscript."""
from pathlib import Path
import argparse,json,re,shutil,hashlib,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import fitz
import numpy as np
from verify_kgd_bracket_prefix import checked,sha
from verify_intrinsic_pressure_input import read_parts

def main():
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--rendered-pages-inspected',action='store_true');args=parser.parse_args()
 E=Path('validation/evidence/reference-model'); prior_path=E/'KGD-fine-growth-and-joint-endpoint-r1-manuscript.json';prior=json.loads(prior_path.read_text())
 predecessor=Path('.archive/KGD-fine-through0p09002-paper-predecessor-20261210-r1');manifest=predecessor/'snapshot-manifest.json'
 for row in checked(manifest)['files']:assert sha(row['archived'])==row['sha256']
 assert sha(predecessor/prior_path)==sha(prior_path)
 allowed={'sections/kgd_onset_window_checks.tex',*['build/main.'+s for s in ['pdf','aux','log','fls']]};changed=[]
 for path,digest in prior['bindings'].items():
  if sha(path)!=digest:
   relative=str(Path(path).resolve().relative_to(Path.cwd().resolve()));assert relative in allowed,relative;changed.append(relative)
 source=Path('sections/kgd_onset_window_checks.tex');tex=source.read_text()
 for token in [r'\widehat t=0.09002','fifteen saved states',r'$59$ updates',r'9.99\times10^{-13}',r'prefix through $\widehat t=0.04627$']:
  assert token in tex,token
 case='KGD-fine-maintained-profile-growth-t0p09002-r1';paths=[E/(case+suffix+'.json') for suffix in ['', '-owner-execution-r2','-constraint-audits-r3-execution','-initial-transfer-r2']]
 run,owner,audits,initial=[checked(p) for p in paths]
 assert run['exit_code']==0 and run['all_ranks_library_verified'] and owner['passed'] and owner['saved_states']==15
 assert owner['all_six_physical_audits_passed'] and audits['passed'] and audits['physical_tolerances_unchanged'] and initial['passed']
 assert owner['normalized_endpoint']==.09002 and initial['complete_inherited_prefix']['prefix_frames']==14
 assert run['library_sha256']=='cb6505b0ff7d14ca2996518c4870e46be9d4275824941f7e224341fa62e19844'
 assert run['parameters']['beta_s']==0 and run['parameters']['water_bulk']==0
 for row in audits['stages']:assert row['exit_code']==0 and checked(row['receipt'])['passed']
 deck=Path(run['command'][run['command'].index('-i')+1]);parts=read_parts(deck.read_text());material=next(v for v in parts['Materials'].values() if v['type']=='ADReferenceDamageEnergy')
 assert 'gas_saturation' not in material and 'saturation_enrichment' not in material
 assert not any('satur' in n.lower() or n.lower()=='sg' for n in parts['Variables'])
 assert parts['Variables']['ux']['order']==parts['Variables']['uy']['order']=='SECOND'
 assert parts['Variables']['pressure_cell']['family']=='MONOMIAL' and parts['Variables']['pressure_cell']['order']=='CONSTANT'
 flows=[v for v in parts['Materials'].values() if v['type']=='ADFractureFluidBalance']
 assert len(flows)==1 and flows[0]['phase']=='w' and flows[0]['brinkman_shear']=='wilson_landis_flux_gradient'
 source_material=Path('moose_app/src/materials/ADReferenceDamageEnergy.C');code=source_material.read_text()
 assert 'addCoupledVar("gas_saturation", 0' in code and 'addCoupledVar("saturation_enrichment", 0' in code
 reduction=dict(gas_saturation_default_zero=True,saturation_gradient_and_jump_zero=True,water_only_momentum=True,
  entropy_saturation_diffusion_zero=True,EG_pressure_preserved=True,quadratic_displacement=True,
  finite_reference_material=True,zero_damaged_grain_compliance=True,published_flow_specialization_retained=True)
 assert all(v['fluid_phases']=='w' for v in parts['Kernels'].values() if v['type']=='ADFractureMixtureMomentum')
 pdf=fitz.open('build/main.pdf');before=fitz.open(predecessor/'build/main.pdf');assert len(pdf)==len(before)
 texts=[' '.join(p.get_text().split()) for p in pdf];aux=Path('build/main.aux').read_text();old_aux=(predecessor/'build/main.aux').read_text();recorder=Path('build/main.fls').read_text();figures=[]
 for old in prior['figures']:
  assert sha(old['artifact'])==old['sha256'];match=re.search(r'\\newlabel\{'+re.escape(old['label'])+r'\}\{\{(\d+)\}\{(\d+)\}',aux)
  assert match and int(match[1])==old['figure'];row=dict(old,page=int(match[2]));assert re.search(r'Figure\s+'+str(row['figure'])+':',texts[row['page']-1]);assert row['artifact'] in recorder;figures.append(row)
 for label,number in re.findall(r'\\newlabel\{(eq:[^}]+)\}\{\{([^}]+)\}',old_aux):assert re.search(r'\\newlabel\{'+re.escape(label)+r'\}\{\{'+re.escape(number)+r'\}',aux),label
 log=Path('build/main.log').read_text();assert not any(v in log for v in ['Undefined control sequence','Fatal error','Overfull'])
 assert not re.search(r'LaTeX Warning: (?:There were undefined|Reference .* undefined|Label\(s\) may have changed)',log)
 pixels=lambda page:hashlib.sha256(page.get_pixmap().samples).hexdigest()
 changed_pages=[i+1 for i in range(len(pdf)) if pixels(pdf[i])!=pixels(before[i])]
 date_update=None
 if 1 in changed_pages:
  expression=r'(?:January|February|March|April|May|June|July|August|September|October|November|December) \d{1,2}, \d{4}'
  old_text=' '.join(before[0].get_text().split());new_text=texts[0]
  old_dates=re.findall(expression,old_text);new_dates=re.findall(expression,new_text)
  assert len(old_dates)==len(new_dates)==1
  assert old_text.replace(old_dates[0],'DATE')==new_text.replace(new_dates[0],'DATE')
  rectangles=before[0].search_for(old_dates[0])+pdf[0].search_for(new_dates[0]);assert len(rectangles)==2
  rectangle=rectangles[0]|rectangles[1]
  arrays=[]
  for page in [before[0],pdf[0]]:
   pix=page.get_pixmap();array=np.frombuffer(pix.samples,dtype=np.uint8).reshape(pix.height,pix.width,pix.n).copy()
   array[max(0,int(rectangle.y0)-2):int(rectangle.y1)+3,max(0,int(rectangle.x0)-2):int(rectangle.x1)+3]=255;arrays.append(array)
  np.testing.assert_array_equal(*arrays)
  date_update=dict(previous=old_dates[0],current=new_dates[0],all_other_title_page_text_and_pixels_identical=True)
 assert changed_pages and all(p==1 or p>max(r['page'] for r in figures[:12]) for p in changed_pages)
 assert any('fifteen saved states' in texts[p-1] and '0.09002' in texts[p-1] for p in changed_pages)
 inspected=sorted({q for p in changed_pages for q in [p-1,p,p+1] if 1<=q<=len(pdf)})
 render=Path('build/KGD-fine-through0p09002-paper-r1');images=[render/('page-'+str(p)+'.png') for p in inspected]
 if not args.rendered_pages_inspected:
  render.mkdir(exist_ok=False)
  for p,img in zip(inspected,images):pdf[p-1].get_pixmap(matrix=fitz.Matrix(1.5,1.5)).save(img)
  print(json.dumps(dict(pages=len(pdf),changed_pages=changed_pages,rendered_pages=[str(p) for p in images])));return
 assert all(p.exists() for p in images)
 output=E/'KGD-fine-through0p09002-r1-manuscript.json';snapshot=Path('.archive/KGD-fine-through0p09002-paper-snapshot-20261210-r1');assert not output.exists() and not snapshot.exists()
 paths += [*map(Path,prior['bindings']),prior_path,manifest,Path(__file__),deck,source_material,E/'KGD-maintained-initialization-source-guards-r1.json',Path('.agent-runtime/KGD-fine-through0p09002-paper-r1-build.log'),*images]
 copied=[]
 for p in dict.fromkeys(paths):
  target=snapshot/p.resolve().relative_to(Path.cwd().resolve());target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,target);assert sha(p)==sha(target);copied.append(dict(original=str(p),archived=str(target),sha256=sha(p)))
 snapshot_manifest=snapshot/'snapshot-manifest.json';snapshot_manifest.write_text(json.dumps(dict(scope='Canonical scientific source/PDF snapshot; no review verdict',files=copied),indent=2)+'\n')
 result=dict(prior,scope=__doc__,pages=len(pdf),manuscript_sha256=sha('build/main.pdf'),figures=figures,
  previous_manifest=str(prior_path),previous_manifest_historical=True,predecessor_snapshot=str(predecessor),immutable_current_snapshot=str(snapshot),
  qualified_fine_saved_states=15,title_date_update=date_update,fine_normalized_endpoint=.09002,fine_last_newton_updates=59,
  fine_endpoint_all_six_checks_and_exact_inherited_prefix_verified=True,fine_initialization_proof=str(E/(case+'-initial-transfer-r2.json')),
  new_fine_single_water_input_reduction=reduction,changed_predecessor_bindings=changed,changed_pages=changed_pages,
  existing_equation_numbers_preserved=True,figures_1_to12_pages_pixel_identical=True,
  rendered_pages_inspected=[str(p) for p in images],
  full_KGD_agreement_verified=False,physical_opening_range_verified=False,
  bindings={str(p):sha(p) for p in [*dict.fromkeys(paths),snapshot_manifest,snapshot/'build/main.pdf']})
 output.write_text(json.dumps(result,indent=2)+'\n');print(output)
if __name__=='__main__':main()
