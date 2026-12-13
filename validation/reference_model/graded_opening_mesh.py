"""Grade reference rows around an independently measured opening candidate.

Retain parent edges and restrict the parent Q2 current map exactly. Mesh
counts predicted on that frozen map do not certify re-equilibrated flow.
"""
import numpy as np
from nested_opening_mesh import LOCAL
from transverse_mesh import rectangular_layout
from wilson_landis.circular_mesh import shape


def graded_axis(parent, center, half_width, spacing, growth=1.25):
    parent = np.asarray(parent, float)
    assert np.all(np.diff(parent) > 0) and growth > 1
    assert parent[0] < center-half_width < center+half_width < parent[-1]
    assert spacing > 0 and half_width > 0
    count = max(1, int(np.ceil(half_width/spacing)))
    core = center+np.arange(-count, count+1)*(half_width/count)
    # Keep every parent edge, including an edge through the center.
    result = list(core)+parent.tolist()
    for sign in [-1, 1]:
        anchors = sorted((sign*(edge-center), edge) for edge in parent
                         if sign*(edge-center) > half_width)
        position, previous = half_width, half_width/count
        for stop, original_edge in anchors:
            length = stop-position
            widths, total, width = [], 0., previous
            while total < length:
                width *= growth
                widths.append(width); total += width
            widths = np.asarray(widths)*length/total
            points = position+np.cumsum(widths)
            points[-1] = stop
            physical = center+sign*points
            physical[-1] = original_edge
            result.extend(physical.tolist())
            position, previous = stop, float(widths[-1])
    result = np.unique(result)
    assert np.all(np.isin(parent, result)) and np.all(np.diff(result) > 0)
    return result


def bisect(edges):
    result = np.empty(2*len(edges)-1)
    result[::2] = edges
    result[1::2] = (edges[:-1]+edges[1:])/2
    return result


def restrict_current_grid(reference, current, x, y):
    """Evaluate exact parent Q2 maps on arbitrary nested child rectangles."""
    layout = rectangular_layout(reference)
    assert np.all(np.isin(layout['x_edges'], x))
    assert np.all(np.isin(layout['y_edges'], y))
    children = []
    local = np.asarray(LOCAL, float)
    for lo_y, hi_y in zip(y[:-1], y[1:]):
        j = int(np.searchsorted(layout['y_edges'], (lo_y+hi_y)/2)-1)
        for lo_x, hi_x in zip(x[:-1], x[1:]):
            i = int(np.searchsorted(layout['x_edges'], (lo_x+hi_x)/2)-1)
            e = layout['grid'][(i, j)]
            points = np.array([(lo_x+hi_x)/2, (lo_y+hi_y)/2])+local*np.array([hi_x-lo_x, hi_y-lo_y])/2
            coordinates = 2*(points-reference[e, 0])/np.array([layout['widths'][e], layout['heights'][e]])-1
            assert np.max(abs(coordinates)) <= 1+2e-10
            values = [current[e, 8]+shape(a, b)[0]@(current[e]-current[e, 8])
                      for a, b in coordinates]
            children.append(values)
    return np.asarray(children)
