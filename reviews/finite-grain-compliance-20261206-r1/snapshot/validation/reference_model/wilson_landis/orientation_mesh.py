"""Geometry for the finite-channel orientation comparison; no constitutive code."""
import itertools
from math import ceil, hypot

def periodic_quad_mesh(path, p, q, half_width, spacing=.25, lattice_offset=.5, repeat=24, node_centered=False):
    """Write a finite strip cut from a rotated square lattice."""
    length = hypot(p, q)
    lattice_spacing = spacing / length
    period_key = repeat * (p * p + q * q)
    y_limit = half_width / lattice_spacing
    lattice_limit = ceil((repeat * spacing * length + half_width) / spacing) + 5
    vertices = ((0, 0), (1, 0), (1, 1), (0, 1))
    neighbors = ((0, -1), (1, 0), (0, 1), (-1, 0))
    nodes = {}
    elements = []
    periodic_nodes = {"primary": set(), "secondary": set()}
    crack_vertices = set()

    def x_center(i, j):
        return p * (i + 0.5) - q * (j + 0.5)

    def y_center(i, j):
        return q * (i + 0.5) + p * (j + 0.5) + lattice_offset

    def y_key(node):
        return q * node[0] + p * node[1] + lattice_offset

    for i, j in itertools.product(range(-lattice_limit, lattice_limit + 1), repeat=2):
        if not (0 <= x_center(i, j) < period_key and abs(y_center(i, j)) < y_limit):
            continue
        quad = tuple((i + a, j + b) for a, b in vertices)
        for vertex in quad:
            nodes.setdefault(vertex, len(nodes) + 1)
        cut = (min(map(y_key, quad)) <= 0 <= max(map(y_key, quad)) if node_centered else
               min(map(y_key, quad)) < 0 < max(map(y_key, quad)))
        if cut:
            crack_vertices.update(quad)
        elements.append((3, 1, quad))
        for local_edge, (a, b) in enumerate(neighbors):
            edge = quad[local_edge], quad[(local_edge + 1) % 4]
            if abs(y_center(i + a, j + b)) >= y_limit:
                elements.append((1, 13, edge))
            elif x_center(i + a, j + b) < 0:
                elements.append((1, 11, edge))
                periodic_nodes["primary"].update(edge)
            elif x_center(i + a, j + b) >= period_key:
                elements.append((1, 12, edge))
                periodic_nodes["secondary"].update(edge)

    assert {(i + repeat * p, j - repeat * q) for i, j in periodic_nodes["primary"]} == (
        periodic_nodes["secondary"])
    target = (p, -q)
    assert target in nodes and all(target not in values for values in periodic_nodes.values())
    elements.append((15, 14, (target,)))
    with path.open("w") as mesh:
        mesh.write('$MeshFormat\n2.2 0 8\n$EndMeshFormat\n$PhysicalNames\n5\n'
                   '2 1 "strip"\n1 11 "primary"\n1 12 "secondary"\n1 13 "far"\n'
                   '0 14 "gauge"\n$EndPhysicalNames\n')
        mesh.write(f"$Nodes\n{len(nodes)}\n")
        for (i, j), node_id in nodes.items():
            mesh.write(f"{node_id} {(p * i - q * j) * lattice_spacing:.17g} "
                       f"{y_key((i, j)) * lattice_spacing:.17g} 0\n")
        mesh.write(f"$EndNodes\n$Elements\n{len(elements)}\n")
        for index, (shape, tag, corners) in enumerate(elements, start=1):
            mesh.write(f"{index} {shape} 2 {tag} {tag} "
                       + " ".join(str(nodes[vertex]) for vertex in corners) + "\n")
        mesh.write("$EndElements\n")
    cut_levels = [y_key(node) for node in crack_vertices]
    return period_key * lattice_spacing, (min(cut_levels) * lattice_spacing,
                                            max(cut_levels) * lattice_spacing)
