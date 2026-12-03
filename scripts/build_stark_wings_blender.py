import bpy
import bmesh
import math
import os
from mathutils import Vector, Matrix, Quaternion

# AERO-WINGS MK-V — Blender 3.4+ Hard-Surface Generator (glTF-Blender-IO + Cycles)
OUT_DIR = os.path.abspath("./models")
os.makedirs(OUT_DIR, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = 48
scene.cycles.use_denoising = False
scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.view_settings.view_transform = 'Filmic'
scene.view_settings.look = 'High Contrast'

world = bpy.data.worlds.new("StarkStudioWorld")
scene.world = world
world.use_nodes = True
wn = world.node_tree.nodes
wn.clear()
bg = wn.new('ShaderNodeBackground')
bg.inputs['Color'].default_value = (0.012, 0.018, 0.032, 1.0)
bg.inputs['Strength'].default_value = 0.7
wout = wn.new('ShaderNodeOutputWorld')
world.node_tree.links.new(bg.outputs['Background'], wout.inputs['Surface'])

def make_pbr_mat(name, base_color, metallic, roughness, clearcoat=0.0, cc_rough=0.05, emission=None, em_strength=0.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs['Base Color'].default_value = (*base_color, 1.0)
    bsdf.inputs['Metallic'].default_value = metallic
    bsdf.inputs['Roughness'].default_value = roughness
    bsdf.inputs['Clearcoat'].default_value = clearcoat
    bsdf.inputs['Clearcoat Roughness'].default_value = cc_rough
    if emission and em_strength > 0:
        bsdf.inputs['Emission'].default_value = (*emission, 1.0)
        bsdf.inputs['Emission Strength'].default_value = em_strength
    return mat

MAT_CRIMSON  = make_pbr_mat("Stark_Crimson", (0.48, 0.035, 0.045), 0.85, 0.20, clearcoat=1.0, cc_rough=0.04)
MAT_GOLD     = make_pbr_mat("Stark_TitaniumGold", (0.78, 0.56, 0.22), 0.94, 0.24, clearcoat=0.35, cc_rough=0.14)
MAT_CARBON   = make_pbr_mat("Stark_Carbon", (0.045, 0.055, 0.075), 0.42, 0.48, clearcoat=0.30, cc_rough=0.28)
MAT_CHROME   = make_pbr_mat("Stark_Chrome", (0.86, 0.90, 0.94), 0.98, 0.09)
MAT_GUNMETAL = make_pbr_mat("Stark_Gunmetal", (0.14, 0.17, 0.22), 0.88, 0.30)
MAT_PLASMA   = make_pbr_mat("Stark_ArcPlasma", (0.55, 0.95, 1.0), 0.1, 0.1, emission=(0.18, 0.86, 1.0), em_strength=16.0)

def finalize_hardsurface(obj, mat, bevel_w=0.012, bevel_segs=2):
    obj.data.materials.append(mat)
    for p in obj.data.polygons:
        p.use_smooth = True
    obj.data.use_auto_smooth = True
    obj.data.auto_smooth_angle = math.radians(32)
    if bevel_w > 0:
        bev = obj.modifiers.new(name="Bevel", type='BEVEL')
        bev.width = bevel_w
        bev.segments = bevel_segs
        bev.limit_method = 'ANGLE'
        bev.angle_limit = math.radians(30)
    return obj

def create_extruded_plate(name, pts2d, thickness, mat, loc=(0,0,0), rot=(0,0,0), bevel_w=0.016):
    bm = bmesh.new()
    verts = [bm.verts.new((x, y, -thickness * 0.5)) for (x, y) in pts2d]
    bm.faces.new(verts)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    res = bmesh.ops.extrude_face_region(bm, geom=bm.faces[:])
    bmesh.ops.translate(bm, vec=(0, 0, thickness), verts=[e for e in res['geom'] if isinstance(e, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh); bm.free()
    obj = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(obj)
    obj.location = loc; obj.rotation_euler = rot
    return finalize_hardsurface(obj, mat, bevel_w=bevel_w, bevel_segs=3)

def create_cylinder_between(name, pA, pB, r, mat, segs=20, bevel_w=0.008):
    vA, vB = Vector(pA), Vector(pB)
    diff = vB - vA
    if diff.length < 1e-4:
        return None
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r, radius2=r, depth=diff.length)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh); bm.free()
    obj = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(obj)
    obj.location = (vA + vB) * 0.5
    obj.rotation_mode = 'QUATERNION'
    obj.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(diff.normalized())
    return finalize_hardsurface(obj, mat, bevel_w=bevel_w, bevel_segs=2)

def create_curve_rail(name, pts3d, radius, mat):
    cd = bpy.data.curves.new(name=name + "_C", type='CURVE')
    cd.dimensions = '3D'; cd.resolution_u = 24; cd.bevel_depth = radius; cd.bevel_resolution = 6; cd.use_fill_caps = True
    sp = cd.splines.new('POLY'); sp.points.add(len(pts3d) - 1)
    for i, p in enumerate(pts3d):
        sp.points[i].co = (p[0], p[1], p[2], 1.0)
    obj = bpy.data.objects.new(name, cd)
    scene.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj; obj.select_set(True)
    bpy.ops.object.convert(target='MESH'); obj.select_set(False)
    return finalize_hardsurface(obj, mat, bevel_w=0.0)

def catmull_rom(pts, num_samples):
    vecs = [Vector(p) for p in pts]; n = len(vecs); out = []
    for s in range(num_samples):
        u = s / (num_samples - 1) * (n - 1); idx = min(int(u), n - 2); t = u - idx
        p0, p1, p2, p3 = vecs[max(0, idx - 1)], vecs[idx], vecs[idx + 1], vecs[min(n - 1, idx + 2)]
        out.append(0.5 * ((2*p1) + (-p0+p2)*t + (2*p0-5*p1+4*p2-p3)*t*t + (-p0+3*p1-3*p2+p3)*t*t*t))
    return out

def create_bridged_panel(name, cA, cB, i0, i1, ht, mat):
    bm = bmesh.new(); rings = []
    for i in range(i0, i1 + 1):
        pA, pB = cA[i], cB[i]
        tan = (cA[min(len(cA)-1, i+1)] - cA[max(0, i-1)]).normalized()
        norm = (pB - pA).normalized().cross(tan).normalized()
        if norm.y > 0: norm = -norm
        rings.append((bm.verts.new(pA+norm*ht), bm.verts.new(pB+norm*ht), bm.verts.new(pA-norm*ht), bm.verts.new(pB-norm*ht)))
    for k in range(len(rings) - 1):
        a0, b0, c0, d0 = rings[k]; a1, b1, c1, d1 = rings[k+1]
        bm.faces.new((a0, b0, b1, a1)); bm.faces.new((d0, c0, c1, d1)); bm.faces.new((c0, a0, a1, c1)); bm.faces.new((b0, d0, d1, b1))
    bm.faces.new((rings[0][2], rings[0][3], rings[0][1], rings[0][0]))
    bm.faces.new((rings[-1][0], rings[-1][1], rings[-1][3], rings[-1][2]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name); bm.to_mesh(mesh); bm.free()
    obj = bpy.data.objects.new(name, mesh); scene.collection.objects.link(obj)
    return finalize_hardsurface(obj, mat, bevel_w=0.009, bevel_segs=2)

# Dorsal Arc-Turbine Hub
create_extruded_plate("Hub_Main_Chassis", [(-0.78,-0.26),(0.78,-0.26),(0.92,0.08),(0.64,0.42),(-0.64,0.42),(-0.92,0.08)], 0.42, MAT_GUNMETAL, (0,0,0), (math.radians(90),0,0), 0.025)
create_extruded_plate("Hub_Crimson_Armor", [(-0.58,-0.18),(0.58,-0.18),(0.70,0.08),(0.48,0.34),(-0.48,0.34),(-0.70,0.08)], 0.12, MAT_CRIMSON, (0,-0.24,0.04), (math.radians(90),0,0), 0.020)
create_extruded_plate("Hub_Rear_Spine", [(-0.52,-0.28),(0.52,-0.28),(0.58,0.16),(0.36,0.46),(-0.36,0.46),(-0.58,0.16)], 0.16, MAT_CARBON, (0,0.24,0.02), (math.radians(90),0,0), 0.018)

bpy.ops.mesh.primitive_torus_add(major_radius=0.22, minor_radius=0.042, major_segments=40, minor_segments=16, location=(0,-0.32,0.06), rotation=(math.radians(90),0,0))
finalize_hardsurface(bpy.context.active_object, MAT_GOLD, 0).name = "ArcCore_Outer_GoldRing"
bpy.ops.mesh.primitive_torus_add(major_radius=0.145, minor_radius=0.022, major_segments=36, minor_segments=12, location=(0,-0.325,0.06), rotation=(math.radians(90),0,0))
finalize_hardsurface(bpy.context.active_object, MAT_PLASMA, 0).name = "ArcCore_Plasma_Ring"
bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.085, depth=0.05, location=(0,-0.315,0.06), rotation=(math.radians(90),0,0))
finalize_hardsurface(bpy.context.active_object, MAT_PLASMA, 0).name = "ArcCore_Plasma_Center"

for s in (-1, 1):
    tag = "R" if s > 0 else "L"
    bpy.ops.mesh.primitive_cone_add(vertices=28, radius1=0.125, radius2=0.082, depth=0.24, location=(s*0.36,0.04,-0.34), rotation=(0,s*math.radians(-10),0))
    finalize_hardsurface(bpy.context.active_object, MAT_CARBON, 0.008).name = f"Thruster_Nozzle_{tag}"
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.22, depth=0.50, location=(s*0.84,0,0.08), rotation=(math.radians(90),0,0))
    finalize_hardsurface(bpy.context.active_object, MAT_GUNMETAL, 0.015).name = f"Shoulder_Gimbal_{tag}"
    bpy.ops.mesh.primitive_torus_add(major_radius=0.21, minor_radius=0.026, major_segments=32, minor_segments=12, location=(s*0.84,-0.25,0.08), rotation=(math.radians(90),0,0))
    finalize_hardsurface(bpy.context.active_object, MAT_GOLD, 0).name = f"Gimbal_GoldRing_{tag}"

def build_wing(side):
    tag = "R" if side > 0 else "L"
    P = lambda x, z, y: (side * (0.84 + x), y, 0.08 + z)
    oP = catmull_rom([P(0,-0.04,0),P(0.92,0.34,0.12),P(1.88,1.16,0.32),P(2.64,2.34,0.56),P(2.98,3.70,0.80),P(2.76,5.20,1.02)], 40)
    iP = catmull_rom([P(0.02,0.10,-0.04),P(0.68,0.60,0.05),P(1.40,1.44,0.22),P(2.06,2.54,0.44),P(2.40,3.80,0.66),P(2.66,5.10,0.96)], 40)
    dP = catmull_rom([P(0.02,0.06,-0.06),P(0.62,0.94,-0.02),P(1.20,2.02,0.12),P(1.80,3.20,0.34),P(2.42,4.52,0.72),P(2.68,5.12,0.97)], 40)
    lP = catmull_rom([P(0.06,0.14,-0.08),P(0.42,1.02,-0.08),P(0.82,2.00,-0.01),P(1.32,2.98,0.18),P(1.92,3.92,0.44),P(2.54,4.86,0.82)], 40)

    create_curve_rail(f"Wing_OuterRail_{tag}", oP, 0.072, MAT_CRIMSON)
    create_curve_rail(f"Wing_InnerRail_{tag}", iP, 0.054, MAT_GOLD)
    create_curve_rail(f"Wing_DiagSpar_{tag}",  dP, 0.062, MAT_GOLD)
    create_curve_rail(f"Wing_LeadBeam_{tag}",  lP, 0.058, MAT_CRIMSON)
    create_bridged_panel(f"Wing_TipFairing_{tag}", oP, dP, 35, 39, 0.058, MAT_CRIMSON)

    for idx in range(7):
        k = 4 + idx * 5
        create_cylinder_between(f"Wing_LeadCollar_{tag}_{idx+1}", lP[max(0,k-1)], lP[min(39,k+1)], 0.082, MAT_GOLD, 16, 0.008)

    def mk_box(name, sz, loc, q, mat, bw=0.011):
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); bmesh.ops.scale(bm, vec=sz, verts=bm.verts)
        m = bpy.data.meshes.new(name); bm.to_mesh(m); bm.free()
        o = bpy.data.objects.new(name, m); scene.collection.objects.link(o)
        o.location = loc; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = q
        return finalize_hardsurface(o, mat, bw, 2)

    for i in range(13):
        k = int(5 + (i / 12.0) * 31); pO, pI = oP[k], iP[k]; mid = (pO + pI) * 0.5; span = pO - pI
        xA = span.normalized(); yA = Vector((0,-1,0)).cross(xA).normalized(); zA = xA.cross(yA).normalized()
        q = Quaternion(xA, math.radians(16 * side)) @ Matrix((xA, yA, zA)).transposed().to_quaternion()
        mk_box(f"Wing_Louver_{tag}_{i+1}", (span.length*0.94, 0.145, 0.056), mid, q, MAT_GOLD if i%3==0 else MAT_CRIMSON, 0.011)
        if i % 2 == 0:
            mk_box(f"Wing_ThermalSlit_{tag}_{i+1}", (span.length*0.66, 0.020, 0.064), mid + yA*0.026, q, MAT_PLASMA, 0.0)

    for idx, (a, b, mat) in enumerate([(2,10,MAT_CRIMSON),(11,19,MAT_CARBON),(20,28,MAT_CRIMSON),(29,36,MAT_GOLD)]):
        create_bridged_panel(f"Wing_HullBay_{tag}_{idx+1}", lP, dP, a, b, 0.038, mat)
    for idx, (a, b, mat) in enumerate([(3,8,MAT_CARBON),(17,22,MAT_CARBON),(30,35,MAT_GUNMETAL)]):
        create_bridged_panel(f"Wing_InnerWeb_{tag}_{idx+1}", dP, iP, a, b, 0.024, mat)

    rib_ks = [8, 13, 19, 25, 30, 35]
    for idx, k in enumerate(rib_ks):
        pL, pD, pF = iP[k], dP[min(38,k+1)], lP[min(38,k)]
        create_cylinder_between(f"Wing_Rib_{tag}_{idx+1}", pL, pD, 0.032, MAT_GUNMETAL, 12)
        create_cylinder_between(f"Wing_BayStrut_{tag}_{idx+1}", pD, pF, 0.024, MAT_CHROME, 12)
        if idx < len(rib_ks) - 1:
            pN = iP[rib_ks[idx+1]]; d = pN - pD; u = d.normalized()
            create_cylinder_between(f"Wing_HydroBarrel_{tag}_{idx+1}", pD, pD + u*(d.length*0.56), 0.044, MAT_CARBON, 16)
            create_cylinder_between(f"Wing_HydroRod_{tag}_{idx+1}", pD + u*(d.length*0.42), pN, 0.022, MAT_CHROME, 14)

build_wing(1); build_wing(-1)

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT_DIR, "aero_wings_mk5.blend"))
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT_DIR, "aero_wings_mk5.glb"), export_format='GLB', export_apply=True, export_materials='EXPORT', export_yup=True)
print("Exported aero_wings_mk5.blend and aero_wings_mk5.glb")
