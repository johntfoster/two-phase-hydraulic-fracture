"""Independent polynomial volume-source check of the compiled entropy detector."""
from pathlib import Path
import csv
import hashlib
import json
import subprocess

import numpy as np
from input_file import block,section
from verify_entropy_detector import generate


def main():
    runtime=Path('.agent-runtime/reference-model/finite-well-detector')
    output=Path('build/reference-model/finite-well-detector')
    runtime.mkdir(parents=True,exist_ok=True);output.mkdir(parents=True,exist_ok=True)
    path=runtime/'polynomial.i';generate(path,7,False)
    text=path.read_text().replace("prop_names = 'fracture_J density porosity source'", "prop_names = 'fracture_J density porosity'")
    text=text.replace("prop_values = '1 1 .25 7'", "prop_values = '1 1 .25'")
    text+=section('Functions',[block('source',{'type':'ParsedFunction',
        'expression':"'7+1e-4*225/64*(1-(2*x-1)^2)^2*(1-(2*y-1)^2)^2'"})])
    text+=section('Materials',[block('source',{'type':'ADGenericFunctionMaterial',
        'prop_names':'source','prop_values':'source'})])
    path.write_text(text)
    base=output/'polynomial';log=runtime/'polynomial.log'
    library=Path('moose_app/lib/libfour_phase_fracture-opt.so.0')
    before=hashlib.sha256(library.read_bytes()).hexdigest()
    with log.open('w') as stream:
        subprocess.run(['moose_app/four_phase_fracture-opt','--n-threads=1','-i',str(path),
            'Outputs/file_base='+str(base)],stdout=stream,stderr=subprocess.STDOUT,check=True)
    nodes,weights=np.polynomial.legendre.leggauss(3)
    means=[];residual=[]
    for i in range(2):
        for j in range(2):
            mean=R=0.
            for xi,wx in zip(nodes,weights):
                for eta,wy in zip(nodes,weights):
                    x=(i+(1+xi)/2)/2;y=(j+(1+eta)/2)/2
                    s=.2+.1*x+.05*y;weight=wx*wy/4
                    mean-=weight*np.log(s*(1-s)+1e-4)
                    bump=225/64*(1-(2*x-1)**2)**2*(1-(2*y-1)**2)**2
                    R+=weight*abs((2*s-1)/(s*(1-s)+1e-4))*1e-4*bump/.25
            means.append(mean);residual.append(R)
    spread=max(max(means)-min(means),1e-8)
    # The viscosity is below its constant linear cap in every quadrature point.
    viscosity=.25*np.array(residual)/spread
    expected={'residual_min':min(residual),'residual_max':max(residual),
              'nu_min':min(viscosity),'nu_max':max(viscosity),'spread':spread}
    with base.with_suffix('.csv').open() as stream:
        rows=[{k:float(v) for k,v in row.items()} for row in csv.DictReader(stream)]
    for row in rows:
        for key,value in expected.items():
            np.testing.assert_allclose(row[key],value,rtol=3e-9,atol=3e-12)
    assert max(viscosity)<.01 and min(viscosity)>1e-5
    assert before==hashlib.sha256(library.read_bytes()).hexdigest()
    result={'scope':'Prescribed affine flux with exact divergence7 and stationary inventory; a nonconstant polynomial source7+1e-4*bump produces independently reconstructed entropy residual and viscosity. This isolates the volume-source detector path, not fracture propagation.',
        'expected':expected,'measured':rows,'omitted_polynomial_source_prediction':'zero volume residual and zero viscosity; the balanced affine source fixture verifies this control separately',
        'library_sha256':before,'input_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
        'log_sha256':hashlib.sha256(log.read_bytes()).hexdigest(),'driver_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    Path('validation/evidence/reference-model/finite-well-detector.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result)


if __name__=='__main__':
    main()
