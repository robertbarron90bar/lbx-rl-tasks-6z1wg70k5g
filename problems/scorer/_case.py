"""Pure Python 2D truss structural analysis engine."""
import json
import math
import copy

def solve_linear(A, b):
    """Gaussian elimination with partial pivoting. Pure Python, no numpy."""
    n = len(b)
    M = [row[:] for row in A]
    y = b[:]

    for i in range(n):
        max_row = i
        for k in range(i + 1, n):
            if abs(M[k][i]) > abs(M[max_row][i]):
                max_row = k
        M[i], M[max_row] = M[max_row], M[i]
        y[i], y[max_row] = y[max_row], y[i]

        if abs(M[i][i]) < 1e-18:
            raise ValueError("Singular matrix — structure is unstable or mechanism exists.")

        for k in range(i + 1, n):
            factor = M[k][i] / M[i][i]
            for j in range(i, n):
                M[k][j] -= factor * M[i][j]
            y[k] -= factor * y[i]

    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        if abs(M[i][i]) < 1e-18:
            raise ValueError("Singular matrix during back-substitution.")
        x[i] = y[i]
        for j in range(i + 1, n):
            x[i] -= M[i][j] * x[j]
        x[i] /= M[i][i]
    return x


class TrussAnalyzer:
    def __init__(self, nodes, members, material):
        self.nodes = {int(k): v for k, v in nodes.items()}
        self.members = {m['id']: m for m in members}
        self.E = material['E']          # MPa = N/mm²
        self.density = material['density']  # kg/m³
        self.yield_stress = material['yield_stress']  # MPa
        self.safety_factor = material.get('safety_factor', 1.5)
        self.allowable_stress = self.yield_stress / self.safety_factor

    def analyze(self, design, load_cases):
        active = {mid: m for mid, m in self.members.items() if design.get(mid, 0) > 0}
        if len(active) < 3:
            return {'stable': False, 'error': 'Too few active members'}

        nnodes = len(self.nodes)
        ndof = 2 * nnodes
        K = [[0.0] * ndof for _ in range(ndof)]

        member_data = {}
        for mid, m in active.items():
            i, j = m['nodes']
            xi, yi = self.nodes[i]['x'], self.nodes[i]['y']
            xj, yj = self.nodes[j]['x'], self.nodes[j]['y']
            L_m = math.hypot(xj - xi, yj - yi)
            L_mm = L_m * 1000.0
            A_mm2 = design[mid]
            A_m2 = A_mm2 * 1e-6
            EA_N = self.E * A_mm2  # N (E in MPa = N/mm², A in mm²)

            c = (xj - xi) / L_m if L_m > 0 else 1.0
            s = (yj - yi) / L_m if L_m > 0 else 0.0

            k = EA_N / L_mm  # N/mm
            k_loc = [
                [k * c * c, k * c * s, -k * c * c, -k * c * s],
                [k * c * s, k * s * s, -k * c * s, -k * s * s],
                [-k * c * c, -k * c * s, k * c * c, k * c * s],
                [-k * c * s, -k * s * s, k * c * s, k * s * s]
            ]
            dofs = [2 * i, 2 * i + 1, 2 * j, 2 * j + 1]
            for a in range(4):
                for b in range(4):
                    K[dofs[a]][dofs[b]] += k_loc[a][b]

            member_data[mid] = {
                'L_m': L_m, 'L_mm': L_mm, 'A_mm2': A_mm2,
                'c': c, 's': s, 'EA_N': EA_N
            }

        constrained = []
        for nid, node in self.nodes.items():
            ctype = node.get('constraint', 'free')
            if ctype == 'pin':
                constrained.extend([2 * nid, 2 * nid + 1])
            elif ctype == 'roller':
                constrained.append(2 * nid + 1)

        free_dofs = [i for i in range(ndof) if i not in constrained]
        n_free = len(free_dofs)
        if n_free == 0:
            return {'stable': False, 'error': 'All DOFs constrained'}

        K_red = [[K[r][c] for c in free_dofs] for r in free_dofs]

        weight_kg = 0.0
        for mid, m in active.items():
            L_m = member_data[mid]['L_m']
            A_mm2 = design[mid]
            V_m3 = L_m * A_mm2 * 1e-6
            weight_kg += V_m3 * self.density

        results = {
            'stable': True,
            'load_cases': {},
            'member_data': member_data,
            'weight_kg': weight_kg,
            'active_members': list(active.keys())
        }

        for lc in load_cases:
            F = [0.0] * ndof
            for nid_str, load in lc['loads'].items():
                nid = int(nid_str)
                F[2 * nid] = load[0] * 1000.0      # kN → N
                F[2 * nid + 1] = load[1] * 1000.0  # kN → N

            F_red = [F[i] for i in free_dofs]

            try:
                u_red = solve_linear(K_red, F_red)
            except ValueError as e:
                results['stable'] = False
                results['error'] = str(e)
                return results

            u = [0.0] * ndof
            for idx, dof in enumerate(free_dofs):
                u[dof] = u_red[idx]

            lc_forces = {}
            for mid, m in active.items():
                i, j = m['nodes']
                dofs = [2 * i, 2 * i + 1, 2 * j, 2 * j + 1]
                d = [u[d] for d in dofs]
                c = member_data[mid]['c']
                s = member_data[mid]['s']
                L_mm = member_data[mid]['L_mm']
                EA_N = member_data[mid]['EA_N']

                force_N = (EA_N / L_mm) * (-c * d[0] - s * d[1] + c * d[2] + s * d[3])
                stress_MPa = force_N / member_data[mid]['A_mm2']  # N/mm² = MPa

                lc_forces[mid] = {
                    'force_N': force_N,
                    'stress_MPa': stress_MPa,
                    'strain': force_N / EA_N
                }

            deflections = {}
            for nid in self.nodes:
                ux = u[2 * nid]
                uy = u[2 * nid + 1]
                deflections[nid] = {
                    'ux_mm': ux,
                    'uy_mm': uy,
                    'mag_mm': math.hypot(ux, uy)
                }

            results['load_cases'][lc['name']] = {
                'deflections': deflections,
                'member_forces': lc_forces
            }

        m_count = len(active)
        r_count = len(constrained)
        j_count = nnodes
        dsd = m_count + r_count - 2 * j_count
        results['redundancy'] = dsd
        results['is_redundant'] = dsd > 0

        return results
