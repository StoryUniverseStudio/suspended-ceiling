"""Builds the Suspended ceiling node group: mineral panels resting in a grid of thin steel rails. Imported by build.py."""
import bpy, math

def group(name):
    g = bpy.data.node_groups.new(name, 'GeometryNodeTree'); g.is_modifier = True; I = g.interface
    I.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); I.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    def S(p, n, t, d=None, lo=None, hi=None, sub=None, tip=''):
        s = I.new_socket(n, in_out='INPUT', socket_type='NodeSocket' + t, parent=p); s.description = tip
        if sub: s.subtype = sub
        if d is not None: s.default_value = d
        if lo is not None: s.min_value = lo
        if hi is not None: s.max_value = hi
        return s
    return g, I, S


class Nodes:
    """Short names for adding maths and geometry nodes."""
    def __init__(self, g): self.g, self.n, self.gi, self.made = g, 0, None, {}; self.gi = self.N('NodeGroupInput').outputs
    def N(self, t, **k):
        n = self.g.nodes.new(t); self.n += 1; n.name = f'{self.n}'; n.location = ((self.n % 40) * 190, -(self.n // 40) * 320)
        for a, b in k.items(): setattr(n, a, b)
        return n
    def L(self, a, b): self.g.links.new(a, b) if hasattr(a, "links") else self.put(a, b)   # plain numbers work too
    def put(self, v, s):
        if isinstance(v, (int, float, tuple)): s.default_value = int(v) if s.type == 'INT' else bool(v) if s.type == 'BOOLEAN' else v
        else: self.L(v, s)
    def m(self, op, *a):
        if all(isinstance(v, (int, float)) for v in a) and op in ('ADD', 'MULTIPLY', 'SUBTRACT', 'DIVIDE'): return {'ADD': lambda x, y: x + y, 'MULTIPLY': lambda x, y: x * y, 'SUBTRACT': lambda x, y: x - y, 'DIVIDE': lambda x, y: x / y}[op](*a)
        return self.once(('m', op, *a), lambda: self.fill(self.N('ShaderNodeMath', operation=op), a))
    def once(self, key, make):   # the same sum is only worked out once
        key = tuple(v.as_pointer() if hasattr(v, 'as_pointer') else v for v in key)
        if key not in self.made: self.made[key] = make()
        return self.made[key]
    def fill(self, n, a): [self.put(v, n.inputs[i]) for i, v in enumerate(a)]; return n.outputs[0]
    def add(self, *a): return a[0] if len(a) == 1 else self.m('ADD', a[0], self.add(*a[1:]))
    def mul(self, *a): return a[0] if len(a) == 1 else self.m('MULTIPLY', a[0], self.mul(*a[1:]))
    def sub(self, a, b): return self.m('SUBTRACT', a, b)
    def div(self, a, b): return self.m('DIVIDE', a, b)
    def mn(self, a, b): return self.m('MINIMUM', a, b)
    def mx(self, a, b): return self.m('MAXIMUM', a, b)
    def ab(self, a): return self.m('ABSOLUTE', a)
    def pw(self, a, b): return self.m('POWER', self.mx(a, 0.), b)
    def gt(self, a, b): return self.m('GREATER_THAN', a, b)
    def lt(self, a, b): return self.m('LESS_THAN', a, b)
    def cl(self, v, a=0., b=1.): return self.mn(self.mx(v, a), b)
    def sw(self, f, a, b): return self.add(self.mul(self.sub(1., f), a), self.mul(f, b))
    def ease(self, v, a, b):   # smooth 0 to 1 as v goes from a to b
        t = self.cl(self.div(self.sub(v, a), self.sub(b, a))); return self.mul(t, t, self.sub(3., self.mul(2., t)))
    def gauss(self, t): return self.m('EXPONENT', self.mul(t, t, -1.))
    def xyz(self, a, b, c):
        return self.once(('xyz', a, b, c), lambda: self.fill(self.N('ShaderNodeCombineXYZ'), (a, b, c)))
    def sep(self, v): return self.once(('sep', v), lambda: self.fill(self.N('ShaderNodeSeparateXYZ'), (v,)).node.outputs[:3])
    def rnd(self, i, a=0., b=1.):
        c = self.N('FunctionNodeInputInt'); c.integer = i; n = self.N('FunctionNodeRandomValue', data_type='FLOAT'); f = [s for s in n.inputs if s.type == 'VALUE']; f[0].default_value = a; f[1].default_value = b
        self.L(c.outputs[0], n.inputs['ID']); self.L(self.gi['Seed'], n.inputs['Seed']); return [o for o in n.outputs if o.type == 'VALUE'][0]
    def choose(self, sock, names):
        n = self.N('GeometryNodeMenuSwitch', data_type='INT'); n.enum_items.clear()
        for i, q in enumerate(names): n.enum_items.new(q); n.inputs[q].default_value = i
        self.L(self.gi[sock], n.inputs[0]); return n.outputs[0]
    def pick(self, idx, *v):
        n = self.N('GeometryNodeIndexSwitch', data_type='FLOAT'); [n.index_switch_items.new() for _ in v[2:]]; self.L(idx, n.inputs[0]); [self.put(q, n.inputs[i + 1]) for i, q in enumerate(v)]; return n.outputs[0]
    def noise(self, p, f, det=2., o=0.):   # about -1 to 1
        off = [self.rnd(q, 0., 60.) for q in (1, 2, 3)]; n = self.N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.; n.inputs['Detail'].default_value = det
        f = f if isinstance(f, tuple) else (f,) * 3; self.L(self.xyz(*(self.add(self.mul(v, f[q]), off[q], o * (q + 1)) for q, v in enumerate(p))), n.inputs['Vector']); return self.mul(self.sub(n.outputs[0], .5), 2.4)
    def cells(self, p, size, smooth=.2):   # distance to the middle of each dent
        v = self.N('ShaderNodeTexVoronoi', voronoi_dimensions='3D', feature='SMOOTH_F1'); v.inputs['Scale'].default_value = 1.; v.inputs['Randomness'].default_value = .9; v.inputs['Smoothness'].default_value = smooth
        size = size if isinstance(size, tuple) else (size,) * 3; self.L(self.xyz(*(self.add(self.div(q, size[w]), self.rnd(w + 5, 0., 60.)) for w, q in enumerate(p))), v.inputs['Vector']); return v.outputs['Distance']
    def keep(self, geo, vals, domain='POINT'):   # stores values so that later nodes see the originals
        c = self.N('GeometryNodeCaptureAttribute', domain=domain); [c.capture_items.new('FLOAT', q) for q in vals]; self.L(geo, c.inputs[0]); [self.put(v, c.inputs[q]) for q, v in vals.items()]; return c.outputs[0], c.outputs
    def move(self, geo, pos): n = self.N('GeometryNodeSetPosition'); self.L(geo, n.inputs['Geometry']); self.L(pos, n.inputs['Position']); return n.outputs[0]
    def store(self, geo, name, v, t='FLOAT', domain='POINT'):
        q = self.N('GeometryNodeStoreNamedAttribute', data_type=t, domain=domain); q.inputs['Name'].default_value = name; self.L(geo, q.inputs['Geometry']); self.L(v, next(s for s in q.inputs if s.name == 'Value' and s.enabled)); return q.outputs[0]
    def named(self, name): n = self.N('GeometryNodeInputNamedAttribute', data_type='FLOAT'); n.inputs['Name'].default_value = name; return n.outputs['Attribute']
    def on_face(self, v): n = self.N('GeometryNodeFieldOnDomain', data_type='FLOAT', domain='FACE'); self.L(v, n.inputs[0]); return n.outputs[0]
    def paint(self, geo, mat, where=None):
        n = self.N('GeometryNodeSetMaterial'); self.L(geo, n.inputs['Geometry']); self.L(self.gi[mat], n.inputs['Material'])
        if where is not None: self.L(where, n.inputs['Selection'])
        return n.outputs[0]
    def finish(self, geo, smooth, angle):
        n = self.N('GeometryNodeSetShadeSmooth'); self.L(geo, n.inputs[0]); self.L(smooth, n.inputs['Shade Smooth'] if 'Shade Smooth' in n.inputs else n.inputs[2]); geo = n.outputs[0]
        n = self.N('GeometryNodeSetShadeSmooth', domain='EDGE'); self.L(geo, n.inputs[0]); self.L(self.lt(self.N('GeometryNodeInputMeshEdgeAngle').outputs[0], angle), n.inputs['Shade Smooth'] if 'Shade Smooth' in n.inputs else n.inputs[2]); self.L(n.outputs[0], self.N('NodeGroupOutput').inputs[0])
    def curve(self, v, vals):   # a smooth line through evenly spaced values, as v goes from 0 to 1
        return self.once(('curve', v, *vals), lambda: self.curve_(v, vals))
    def curve_(self, v, vals):
        n = self.N('ShaderNodeFloatCurve'); c = n.mapping; c.use_clip = False; p = c.curves[0].points; k = len(vals) - 1
        p[0].location = (0., vals[0]); p[1].location = (1., vals[-1])
        for i in range(1, k): p.new(i / k, vals[i])
        for q in p: q.handle_type = 'AUTO'
        c.update(); self.L(self.cl(v), n.inputs['Value']); return n.outputs[0]
    def vm(self, op, a, b=None, scale=None):
        n = self.N('ShaderNodeVectorMath', operation=op); self.put(a, n.inputs[0]); self.put(b, n.inputs[1]) if b is not None else None; self.put(scale, n.inputs['Scale']) if scale is not None else None
        return n.outputs['Value'] if op in ('LENGTH', 'DOT_PRODUCT', 'DISTANCE') else n.outputs[0]
    def hold(self, geo, **vals):   # like keep, for vectors
        c = self.N('GeometryNodeCaptureAttribute'); [c.capture_items.new('VECTOR', k) for k in vals]; self.L(geo, c.inputs[0]); [self.put(v, c.inputs[k]) for k, v in vals.items()]; return c.outputs[0], c.outputs
    def index(self): return self.once(('GeometryNodeInputIndex',), lambda: self.N('GeometryNodeInputIndex').outputs[0])
    def here(self): return self.once(('GeometryNodeInputPosition',), lambda: self.N('GeometryNodeInputPosition').outputs[0])
    def normal(self): return self.once(('GeometryNodeInputNormal',), lambda: self.N('GeometryNodeInputNormal').outputs[0])
    def flip(self, geo): n = self.N('GeometryNodeFlipFaces'); self.L(geo, n.inputs[0]); return n.outputs[0]
    def on_surface(self, geo, uv, value, at):   # the value of a surface at a place on its map
        n = self.N('GeometryNodeSampleUVSurface', data_type='FLOAT_VECTOR'); self.L(geo, n.inputs['Mesh']); self.L(value, n.inputs['Value']); self.L(uv, n.inputs['UV Map'] if 'UV Map' in n.inputs else n.inputs['Source UV Map']); self.L(at, n.inputs['Sample UV']); return n.outputs[0]



def new(name, g, col, **k):
    o = bpy.data.objects.new(name, bpy.data.meshes.new(name)); col.objects.link(o); md = o.modifiers.new(g.name, 'NODES'); md.node_group = g; setin(md, **k); return o


def setin(md, **k):
    ids = {s.name: s.identifier for s in md.node_group.interface.items_tree if s.item_type == 'SOCKET' and s.in_out == 'INPUT'}
    for n, v in k.items(): getattr(md.properties.inputs, ids[n.replace('_', ' ')]).value = v


def swap(q, f, a, b):
    n = q.N('GeometryNodeSwitch', input_type='GEOMETRY'); q.L(f, n.inputs[0]); q.L(a, n.inputs[1]) if a else None; q.L(b, n.inputs[2]) if b else None; return n.outputs[0]


def join(q, *geo):
    j = q.N('GeometryNodeJoinGeometry'); [q.L(a, j.inputs[0]) for a in geo[::-1]]; return j.outputs[0]


def slab(q, L, W, T, r, steps, ends=0., least=(1., 1., 1.)):
    """A box with rounded edges. Its points are worked out flat, so the caller can bend it. `ends` leaves that much of the X ends sharp, as 0 or 1."""
    add, mul, sub, div = q.add, q.mul, q.sub, q.div; lvl = q.lvl; ke = q.pick(lvl, 3., 1., 0.); ke1 = q.mx(ke, 1.); half = [mul(v, .5) for v in (L, W, T)]; r = mul(q.mn(r, mul(q.mn(q.mn(L, W), T), .45)), q.mn(ke, 1.)); n = [q.mx(q.m('ROUND', div(v, s)), k) for v, s, k in zip((L, W, T), steps, least)]
    c = q.N('GeometryNodeMeshCube'); c.inputs['Size'].default_value = (2., 2., 2.); [q.L(add(a, mul(ke, 2.), 1.), c.inputs[f'Vertices {b}']) for a, b in zip(n, 'XYZ')]; f = q.N('GeometryNodeCaptureAttribute', domain='FACE'); f.capture_items.new('VECTOR', 'side'); q.L(c.outputs[0], f.inputs[0]); q.L(q.normal(), f.inputs['side']); at = []
    for u, k, h_ in zip(q.sep(q.here()), n, half): i = q.m('ROUND', mul(add(u, 1.), .5, add(k, mul(ke, 2.)))); at.append(add(mul(h_, -1.), mul(div(q.mn(i, ke), ke1), r), mul(div(q.cl(sub(i, ke), 0., k), k), sub(mul(h_, 2.), mul(q.mn(ke, 1.), r, 2.))), mul(div(q.mx(sub(sub(i, ke), k), 0.), ke1), r)))
    geo, C = q.keep(f.outputs[0], dict(x=at[0], y=at[1], z=at[2])); inner = [q.cl(C[a], sub(r, h_), sub(h_, r)) for a, h_ in zip('xyz', half)]; d = [sub(C[a], b) for a, b in zip('xyz', inner)]; d[0] = mul(d[0], sub(1., ends)) if ends else d[0]; long = q.mx(q.m('SQRT', add(mul(d[0], d[0]), mul(d[1], d[1]), mul(d[2], d[2]))), 1e-9); d = [mul(v, q.gt(r, 1e-9)) for v in d]
    pos = [add(b, mul(div(e, long), r)) for b, e in zip(inner, d)]; pos[0] = C['x'] if ends else pos[0]; gaps = [sub(h_, q.ab(C[a])) for a, h_ in zip('xyz', half)]; lo, hi = q.mn(q.mn(*gaps[:2]), gaps[2]), q.mx(q.mx(*gaps[:2]), gaps[2]); edge = sub(sub(add(*gaps), lo), hi) if not ends else q.mx(gaps[1], gaps[2])   # how far each point is from the nearest edge
    return geo, dict(x=C['x'], y=C['y'], z=C['z'], pos=pos, edge=edge, side=q.sep(f.outputs['side']))


def path(q, s, v, parts, start=0., stop=0.):
    """Bends a flat strip. `parts` is a list of (length, turn before it). s runs along it and v across it. `start` and `stop` are the angles of the end cuts."""
    add, mul, sub, div = q.add, q.mul, q.sub, q.div; cos, sin, tan = (lambda a: q.m('COSINE', a)), (lambda a: q.m('SINE', a)), (lambda a: q.m('TANGENT', a)); px = py = 0.; way = 0.; nodes = [(0., 0.)]; dirs = []; used = [1.]
    for i, (l, turn) in enumerate(parts): way = add(way, turn) if i else 0.; dirs.append((cos(way), sin(way)) if i else (1., 0.)); px, py = add(px, mul(l, dirs[-1][0])), add(py, mul(l, dirs[-1][1])); nodes.append((px, py))
    used = [1.] + [q.gt(l, 1e-6) for l, _ in parts[1:]] + [0.]; M = [(tan(start), 1.)]
    for i in range(1, len(parts) + 1):
        d0 = dirs[i - 1]; end = (add(mul(d0[1], -1.), mul(d0[0], tan(stop))), add(d0[0], mul(d0[1], tan(stop))))
        if i == len(parts): M.append(end); continue
        d1 = dirs[i]; k = div(1., add(1., mul(d0[0], d1[0]), mul(d0[1], d1[1]))); M.append(tuple(q.sw(used[i], end[a], mul(add(*n), k)) for a, n in enumerate((((mul(d0[1], -1.)), mul(d1[1], -1.)), (d0[0], d1[0])))))
    x, y = mul(v, M[0][0]), mul(v, M[0][1]); before = 0.
    for i, (l, _) in enumerate(parts):
        t = mul(q.cl(div(sub(s, before), q.mx(l, 1e-6)), 0., 1.), used[i]); before = add(before, l); x = add(x, mul(t, add(sub(nodes[i + 1][0], nodes[i][0]), mul(v, sub(M[i + 1][0], M[i][0]))))); y = add(y, mul(t, add(sub(nodes[i + 1][1], nodes[i][1]), mul(v, sub(M[i + 1][1], M[i][1])))))
    return x, y


def lathe(q, shape, r, cols):   # a small turned piece on the Z axis. `shape` is a list of (radius, height), from the middle of the top round to the middle of the bottom
    rows = len(shape) - 1; gr = q.N('GeometryNodeMeshGrid'); gr.inputs[0].default_value = gr.inputs[1].default_value = 1.; gr.inputs[2].default_value = rows + 1; q.L(q.add(cols, 1.), gr.inputs[3]); a, b, _ = q.sep(q.here()); i, j = q.m('ROUND', q.mul(q.add(a, .5), rows)), q.m('ROUND', q.mul(q.add(b, .5), cols)); w = q.mul(q.div(q.m('MODULO', j, cols), cols), 2 * math.pi); rr, h = q.mul(q.pick(i, *[c[0] for c in shape]), r), q.pick(i, *[c[1] for c in shape])
    m = q.move(gr.outputs[0], q.xyz(q.mul(rr, q.m('COSINE', w)), q.mul(rr, q.m('SINE', w)), h)); X, Y, Z = q.sep(q.here()); m = q.store(m, 'UVMap', q.xyz(q.add(X, Z), Y, 0.), 'FLOAT2', 'CORNER'); md = q.N('GeometryNodeMergeByDistance'); md.inputs['Distance'].default_value = 1e-7; q.L(m, md.inputs[0]); return md.outputs[0]


def place(q, points, piece, turn=None):
    n = q.N('GeometryNodeInstanceOnPoints'); q.L(points, n.inputs['Points']); q.L(piece, n.inputs['Instance'])
    if turn is not None: e = q.N('FunctionNodeEulerToRotation'); q.L(turn, e.inputs[0]); q.L(e.outputs[0], n.inputs['Rotation'])
    r = q.N('GeometryNodeRealizeInstances'); q.L(n.outputs[0], r.inputs[0]); return r.outputs[0]


def levels(q, menu): q.lvl = q.choose('Detail', ('Hero', 'Standard', 'Background')); menu.default_value = 'Hero'; return (lambda *v: q.pick(q.lvl, *v)), q.pick(q.lvl, 1., 1., 0.)
DETAIL = 'Hero for close-ups, Standard for a few metres away, Background for filling a scene'


def tube(q, curve, r, sides, caps=True):   # a round wire along a curve
    c = q.N('GeometryNodeCurvePrimitiveCircle'); c.inputs['Radius'].default_value = 1.; q.L(sides, c.inputs['Resolution']); n = q.N('GeometryNodeSetCurveNormal'); n.inputs['Mode'].default_value = 'Minimum Twist'; q.L(curve, n.inputs[0]); far = q.N('GeometryNodeSplineParameter').outputs['Length']; path, A = q.keep(n.outputs[0], dict(s=far)); prof, P = q.keep(c.outputs[0], dict(v=q.N('GeometryNodeSplineParameter').outputs['Factor']))
    m = q.N('GeometryNodeCurveToMesh'); q.L(path, m.inputs['Curve']); q.L(prof, m.inputs['Profile Curve']); q.put(r, m.inputs['Scale']); m.inputs['Fill Caps'].default_value = caps; v = q.ab(q.sub(P['v'], .5)); return q.store(m.outputs[0], 'UVMap', q.xyz(A['s'], q.mul(v, r, 6.2832), 0.), 'FLOAT2', 'CORNER')


def points(q, count, x, y, z, make):   # a line through `count` places. `make` turns the number of each place into a position
    n = q.N('GeometryNodeMeshLine'); n.inputs['Offset'].default_value = (.001, 0., 0.); q.L(count, n.inputs['Count']) if hasattr(count, 'links') else n.inputs['Count'].__setattr__('default_value', int(count)); c = q.N('GeometryNodeMeshToCurve'); q.L(q.move(n.outputs[0], q.xyz(*make(q.index()))), c.inputs[0]); return c.outputs[0]


def rubbed(q, geo, amount):   # how worn each point is, for materials that show it
    X, Y, Z = q.sep(q.here()); return q.store(geo, 'wear', q.cl(q.mul(q.ease(q.noise((X, Y, Z), 45., 3.), .15, .9), amount)))


def build():
    g, I, S = group('Suspended ceiling'); d = 'DISTANCE'
    S(None, 'Length', 'Float', 3.66, .3, 60., d, 'Along X'); S(None, 'Width', 'Float', 4.88, .3, 60., d, 'Along Y'); S(None, 'Panel length', 'Float', 1.2192, .2, 3., d, 'Along Y'); S(None, 'Panel width', 'Float', .6096, .2, 3., d, 'Along X'); S(None, 'Rail width', 'Float', .024, .008, .06, d); S(None, 'Recess', 'Float', .001, 0., .02, d, 'How far the panels sit above the face of the rails'); S(None, 'Panel thickness', 'Float', .016, .005, .06, d); S(None, 'Sag', 'Float', .003, 0., .04, d, 'Old panels bow downwards'); S(None, 'Seed', 'Int', 1, 0, 100000); S(None, 'Edge wear', 'Float', .2, 0., 1., 'FACTOR'); S(None, 'Panel', 'Material'); S(None, 'Rail', 'Material'); menu = S(None, 'Detail', 'Menu', tip=DETAIL)
    q = Nodes(g); gi = q.gi; add, mul, sub, div, sw = q.add, q.mul, q.sub, q.div, q.sw; fine, mid = levels(q, menu); L_, W, pw_, pl, rw, rt = gi['Length'], gi['Width'], gi['Panel width'], gi['Panel length'], gi['Rail width'], .0010
    # the grid is centred, so the cut panels along opposite walls match
    def cuts(size, pitch): n = q.m('FLOOR', add(div(size, pitch), .02)); even = q.lt(sub(div(size, pitch), n), .05); lines = q.mx(sub(sub(n, 1.), even), -1.); return add(lines, 1.), mul(sub(size, mul(lines, pitch)), .5)   # whole panels to the walls when they fit, otherwise two cut ones that match
    nx, fx = cuts(L_, pw_); ny, fy = cuts(W, pl); edge = lambda i, n, first, pitch, size: q.cl(sw(q.lt(i, .5), sw(q.gt(i, sub(n, -.5)), add(first, mul(sub(i, 1.), pitch)), size), 0.), 0., size)
    line = q.N('GeometryNodeMeshLine'); line.inputs['Offset'].default_value = (0., 0., 0.); nx1, ny1 = add(nx, 1.), add(ny, 1.); q.L(mul(nx1, ny1), line.inputs['Count']); i = q.index(); cx, cy = q.m('MODULO', i, nx1), q.m('FLOOR', div(i, nx1)); x0, x1, y0, y1 = edge(cx, nx, fx, pw_, L_), edge(add(cx, 1.), nx, fx, pw_, L_), edge(cy, ny, fy, pl, W), edge(add(cy, 1.), ny, fy, pl, W); r = q.N('FunctionNodeRandomValue', data_type='FLOAT'); q.L(i, r.inputs['ID']); q.L(gi['Seed'], r.inputs['Seed']); rnd = [s for s in r.outputs if s.type == 'VALUE'][0]
    keep = q.N('GeometryNodeDeleteGeometry', domain='POINT'); pts, K = q.keep(line.outputs[0], dict(bad=q.lt(q.mn(sub(x1, x0), sub(y1, y0)), .01), x=mul(add(x0, x1), .5), y=mul(add(y0, y1), .5), w=sub(mul(sub(x1, x0), .5), .002), h=sub(mul(sub(y1, y0), .5), .002), r=rnd)); q.L(pts, keep.inputs[0]); q.L(K['bad'], keep.inputs[1]); pts = keep.outputs[0]; cube = q.N('GeometryNodeMeshCube'); cube.inputs['Size'].default_value = (2., 2., 2.); q.L(fine(9., 5., 2.), cube.inputs['Vertices X']); q.L(fine(17., 7., 2.), cube.inputs['Vertices Y']); box, F = q.hold(cube.outputs[0], u=q.here()); fc = q.N('GeometryNodeCaptureAttribute', domain='FACE'); fc.capture_items.new('VECTOR', 'n'); q.L(box, fc.inputs[0]); q.L(q.normal(), fc.inputs['n'])
    ins = q.N('GeometryNodeInstanceOnPoints'); q.L(pts, ins.inputs['Points']); q.L(fc.outputs[0], ins.inputs['Instance']); rl = q.N('GeometryNodeRealizeInstances'); q.L(ins.outputs[0], rl.inputs[0]); ux, uy, uz = q.sep(F['u']); bow = mul(sub(1., mul(ux, ux)), sub(1., mul(uy, uy)), gi['Sag'], q.pw(K['r'], 2.), mid); z = add(gi['Recess'], rt, mul(add(uz, 1.), .5, gi['Panel thickness']), mul(bow, -1.)); panels = q.move(rl.outputs[0], q.xyz(add(K['x'], mul(ux, K['w'])), add(K['y'], mul(uy, K['h'])), z)); X, Y, Z = q.sep(q.here()); n = q.sep(fc.outputs['n']); sh = mul(K['r'], 53.)
    panels = q.store(panels, 'UVMap', q.xyz(add(sw(q.gt(q.ab(n[0]), .5), X, Z), sh), add(sw(q.gt(q.ab(n[1]), .5), Y, Z), sh), 0.), 'FLOAT2', 'CORNER'); panels = q.paint(q.store(panels, 'tone', K['r']), 'Panel')
    def rails(count, at, wide, long, turned):   # flat steel tees. The ones that cross are cut to fit between the long ones
        ln = q.N('GeometryNodeMeshLine'); ln.inputs['Offset'].default_value = (0., 0., 0.); q.L(count, ln.inputs['Count']); a, b = at(q.index()); one = join(q, *[bar_(q, c, z0, z1, wide_, long) for c, z0, z1, wide_ in ((0., 0., rt, wide), (0., rt, .030, .0016))]); return place(q, q.move(ln.outputs[0], q.xyz(a, b, 0.)), one, q.xyz(0., 0., math.pi / 2) if turned else None)
    def bar_(q, c, z0, z1, wide, long): m = q.N('GeometryNodeMeshCube'); q.L(q.xyz(wide, long, z1 - z0 - .00005), m.inputs['Size']); X, Y, Z = q.sep(q.here()); m2 = q.move(m.outputs[0], q.xyz(X, Y, add(Z, (z0 + z1) / 2))); n = q.sep(q.normal()); return q.store(m2, 'UVMap', q.xyz(add(Y, 0.), add(X, Z), 0.), 'FLOAT2', 'CORNER')
    mains = rails(add(nx1, 1.), lambda i: (q.cl(edge(i, nx, fx, pw_, L_), mul(rw, .5), sub(L_, mul(rw, .5))), mul(W, .5)), rw, W, False); total = mul(nx1, add(ny1, 1.)); cross = rails(total, lambda i: (add(edge(q.m('MODULO', i, nx1), nx, fx, pw_, L_), 0.), q.cl(edge(q.m('FLOOR', div(i, nx1)), ny, fy, pl, W), mul(rw, .5), sub(W, mul(rw, .5)))), rw, .01, True)
    # cross rails run the full length, just above the long ones
    ln = q.N('GeometryNodeMeshLine'); ln.inputs['Offset'].default_value = (0., 0., 0.); q.L(add(ny1, 1.), ln.inputs['Count']); m = q.N('GeometryNodeMeshCube'); q.L(q.xyz(L_, rw, .0008), m.inputs['Size']); X, Y, Z = q.sep(q.here()); flat = q.store(m.outputs[0], 'UVMap', q.xyz(X, add(Y, Z), 0.), 'FLOAT2', 'CORNER'); at = q.xyz(mul(L_, .5), q.cl(edge(q.index(), ny, fy, pl, W), mul(rw, .5), sub(W, mul(rw, .5))), .0006); cross = place(q, q.move(ln.outputs[0], at), flat)
    far = q.N('GeometryNodeMeshCube'); q.L(q.xyz(L_, W, .01), far.inputs['Size']); steel = q.paint(rubbed(q, join(q, mains, cross), gi['Edge wear']), 'Rail'); q.finish(join(q, panels, steel), 1., .5); return g