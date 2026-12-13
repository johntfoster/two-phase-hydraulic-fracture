"""Objective intact-side opening on a measured current normal.

The reference crack centerline is straight and horizontal on a rectangular
QUAD9 mesh. Its deformed tangent and normal come from the actual Q2 map.
Opening fits and localization remain diagnostics, not physical-wall acceptance.
"""
import numpy as np

from measure_centered_gradient_opening import sampling_plan, damage_widths
from transverse_mesh import rectangular_layout
from conditioned_opening_geometry import inverse_map, mesh_section
from circular_mesh import shape
from opening_geometry import MeasurementError
from opening_side_patch import fit_patches, background, excess_normal_gradient
from section_profiles import cumulative_localization


class OpeningField:
    def __init__(self, reference, displacement, damage):
        self.X = np.asarray(reference, float)
        self.u = np.asarray(displacement, float)
        self.d = np.asarray(damage, float)
        assert self.X.shape == self.u.shape and self.X.shape[1:] == (9, 2)
        assert self.d.shape == self.X.shape[:2]
        assert all(np.all(np.isfinite(v)) for v in [self.X,self.u,self.d])
        self.current = self.X+self.u
        self.layout = rectangular_layout(self.X)

    def interpolate(self, cell, local):
        xi,eta = local
        N,G = shape(xi,eta)
        P = np.array([(1-xi)*(1-eta),(1+xi)*(1-eta),(1+xi)*(1+eta),(1-xi)*(1+eta)])/4
        nodes = self.X[cell]
        F = np.eye(2)+self.u[cell].T@G@np.linalg.inv((nodes-nodes[8]).T@G)
        if np.linalg.det(F) <= 0:
            raise MeasurementError('Nonpositive current deformation Jacobian.')
        return N@self.u[cell],float(P@self.d[cell,:4]),F,nodes[8]+N@(nodes-nodes[8])

    def reference_sample(self, point):
        point = np.asarray(point,float)
        layout = self.layout
        index = tuple(int(np.searchsorted(layout[key],point[i],side='right')-1)
                      for i,key in enumerate(['x_edges','y_edges']))
        cell = layout['grid'].get(index)
        if cell is None:
            raise MeasurementError('Reference patch sample outside the rectangular mesh.')
        spacing = np.array([layout['widths'][cell],layout['heights'][cell]])
        local = 2*(point-self.X[cell,0])/spacing-1
        value = self.interpolate(cell,local)
        if np.linalg.norm(value[3]-point)>1e-10*min(spacing):
            raise MeasurementError('Reference sample does not map to its declared cell.')
        return value

    def frame(self, center):
        F = self.reference_sample(center)[2]
        tangent = F[:,0]/np.linalg.norm(F[:,0])
        normal = np.array([-tangent[1],tangent[0]])
        if normal@F[:,1] <= 0:
            raise MeasurementError('Current normal is inconsistent with reference side orientation.')
        return tangent,normal

    def measure(self, station, center_y, plan, *, localization=True):
        center = np.array([station,center_y])
        tangent,normal = self.frame(center)
        extent,width = plan['sample_extent'],plan['tangent_half_width']
        points = np.array([center+[x,y] for x in np.linspace(-width,width,7)
                           for y in np.linspace(-extent,extent,321)])
        values = [self.reference_sample(p) for p in points]
        displacement = np.array([v[0] for v in values])
        damage = np.array([v[1] for v in values])
        fits,primary = [],None
        for degree in [1,2]:
            for threshold in [.025,.05,.1]:
                for window in plan['normal_windows']:
                    try:
                        fit = fit_patches(points,displacement,damage,center,[0.,1.],normal,
                                          window,width,degree,threshold)
                        fits.append(fit)
                        if degree==2 and threshold==.05 and window==plan['primary_window']:
                            primary = fit
                    except MeasurementError as error:
                        fits.append(dict(degree=degree,damage_threshold=threshold,
                                         normal_window=window,error=str(error)))
        candidates = [v['opening'] for v in fits if 'opening' in v]
        row = dict(reference_station=float(station),current_tangent=tangent.tolist(),
            current_normal=normal.tolist(),fit_candidates=fits,
            candidate_opening_range=[min(candidates),max(candidates)] if candidates else None,
            physical_side_identification_accepted=False,advancing_tip_matched=False)
        origin = center+self.reference_sample(center)[0]
        if primary is not None:
            row['primary_candidate'] = primary
            origin = center+(np.array(primary['sides']['plus']['trace'])+
                             np.array(primary['sides']['minus']['trace']))/2
            if primary['opening']>0:
                try:
                    row['candidate_opening_current_geometry'] = mesh_section(
                        self.current,origin,normal,[-primary['opening']/2,primary['opening']/2])
                except MeasurementError as error:
                    row['candidate_opening_current_geometry_error'] = str(error)
        else:
            row['section_origin_definition'] = 'deformed reference centerline; no aperture sides identified'
        row['current_section_origin'] = origin.tolist()
        geometry = mesh_section(self.current,origin,normal,[-extent,extent])
        row['sampling_section_geometry'] = geometry
        row['sampling_extent_is_measured_opening'] = False
        cache = {}
        def state(cell,s):
            key = (cell,float(s))
            if key not in cache:
                z = inverse_map(self.current[cell],origin+normal*s)
                if z is None:
                    raise MeasurementError('Current normal section inverse map failed.')
                cache[key] = self.interpolate(cell,z)
            return cache[key]
        row['damage_band_widths'] = damage_widths(geometry,lambda cell,s:state(cell,s)[1])
        if primary is not None and localization:
            def density(cell,s):
                _,_,F,point = state(cell,s)
                _,B = background(primary,point,'plus' if point[1]>=center_y else 'minus')
                return excess_normal_gradient(F,B,normal)
            try:
                strain = cumulative_localization(geometry['chords'],density)
                row['excess_normal_strain_localization'] = strain
                row['signed_excess_integral_minus_candidate_opening'] = strain['signed_integral']-primary['opening']
            except (MeasurementError,RuntimeError,Warning) as error:
                row['excess_normal_strain_localization_error'] = str(error)
        if not localization:
            row['adaptive_localization_requested'] = False
        return row
