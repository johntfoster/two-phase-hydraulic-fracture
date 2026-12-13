"""Check fixed physical forcing across time grids and preserve prior defaults."""
from pathlib import Path
import hashlib
import importlib.util
import json
import tempfile
import numpy as np
from fracture_injection import generate


def main():
    old_path=Path('.agent-runtime/arithmetic-point-trace-cohort/validation/reference_model/fracture_injection.py')
    spec=importlib.util.spec_from_file_location('previous_injection',old_path)
    old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
    preserved=[];histories=[]
    with tempfile.TemporaryDirectory() as temporary:
        a=Path(temporary)/'current.i';b=Path(temporary)/'previous.i'
        for gas in (0.,.1):
            for radius in (0.,.75):
                options=dict(gas=gas,gas_source_fraction=.1 if gas else 0.,condensed=True,well_half_width=radius)
                generate(a,**options);old.generate(b,**options)
                assert a.read_bytes()==b.read_bytes(),options
                preserved.append(dict(options,input_sha256=hashlib.sha256(a.read_bytes()).hexdigest()))
        for dt in (.01,.005,.0025):
            generate(a,dt=dt,source_start_time=.01,end=.04)
            assert "if(t>0.0100000001," in a.read_text()
            times=np.arange(round(.04/dt)+1)*dt
            mass=np.r_[0.,np.cumsum(np.diff(times)*.01*(times[1:]>.0100000001))]
            np.testing.assert_allclose(mass[::round(.01/dt)],[0.,0.,.0001,.0002,.0003],rtol=0,atol=1e-18)
            histories.append(dict(dt=dt,source_start_time=.01,mass_at_common_times=mass[::round(.01/dt)].tolist()))
        for dt,start in ((0.,.01),(.01,-.01),(.01,.015)):
            try:generate(a,dt=dt,source_start_time=start)
            except ValueError:pass
            else:raise AssertionError((dt,start))
    result=dict(scope='Fixed physical mass-rate switch independent of initial time step; default point and finite-size water/gas input bytes preserved',default_preservation=preserved,common_time_histories=histories,
        generator_sha256=hashlib.sha256(Path('validation/reference_model/fracture_injection.py').read_bytes()).hexdigest(),previous_generator_sha256=hashlib.sha256(old_path.read_bytes()).hexdigest(),driver_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    Path('validation/evidence/reference-model/injection-time-protocol.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
