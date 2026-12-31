# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (c) 2026 Pawel Soloducha / Pablo Salafurka
import bpy, sys, os, argparse, traceback, math, time, gc
from pathlib import Path
import numpy as np
from mathutils import Vector

LOG=[]
def log(msg):
    s=f"[{time.strftime('%H:%M:%S')}] {msg}"
    print(s, flush=True); LOG.append(s)

def parse_args():
    argv=sys.argv; argv=argv[argv.index('--')+1:] if '--' in argv else []
    p=argparse.ArgumentParser()
    p.add_argument('--input', required=True); p.add_argument('--output', required=True)
    p.add_argument('--density', choices=['high','balanced','aggressive','ultra'], default='balanced')
    p.add_argument('--size', type=int, default=4096)
    return p.parse_args(argv)

def clear_scene():
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)

def import_glb(path):
    bpy.ops.import_scene.gltf(filepath=str(path))
    meshes=[o for o in bpy.context.scene.objects if o.type=='MESH' and not o.hide_render]
    if not meshes: raise RuntimeError('Brak obiektow MESH w GLB.')
    return meshes

def select_only(objs, active=None):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    if active: bpy.context.view_layer.objects.active=active

def join_meshes(meshes,name):
    if len(meshes)==1:
        meshes[0].name=name; return meshes[0]
    select_only(meshes,meshes[0]); bpy.ops.object.join(); o=bpy.context.object; o.name=name; return o

def mesh_stats(o):
    me=o.data; return len(me.vertices),len(me.polygons),sum(max(1,len(p.vertices)-2) for p in me.polygons)

def find_base_source(mat):
    if not mat or not mat.use_nodes: return None, (0.8,0.8,0.8,1.0)
    nt=mat.node_tree
    bs=next((n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'),None)
    base=(0.8,0.8,0.8,1.0)
    if bs and bs.inputs.get('Base Color'):
        try: base=tuple(bs.inputs['Base Color'].default_value)
        except: pass
        stack=[l.from_node for l in bs.inputs['Base Color'].links]; seen=set()
        while stack:
            n=stack.pop(0)
            if not n or n.as_pointer() in seen: continue
            seen.add(n.as_pointer())
            if n.type=='TEX_IMAGE' and getattr(n,'image',None): return n.image, base
            for inp in n.inputs: stack.extend(l.from_node for l in inp.links)
    for n in nt.nodes:
        if n.type=='TEX_IMAGE' and getattr(n,'image',None): return n.image, base
    return None, base

def image_to_np_scaled(img, cell):
    tmp=img.copy(); tmp.name=img.name+'_ATLAS_TMP'
    try:
        if tmp.size[0] != cell or tmp.size[1] != cell: tmp.scale(cell,cell)
        arr=np.array(tmp.pixels[:], dtype=np.float32).reshape((cell,cell,4))
    finally:
        try: bpy.data.images.remove(tmp)
        except: pass
    return arr

def build_direct_atlas(obj,size,out_png):
    if not obj.data.uv_layers:
        raise RuntimeError('GLB nie ma UV - direct atlas wymaga oryginalnych UV.')
    uv_layer=obj.data.uv_layers.active
    uv_layer.name='SOURCE_ATLAS_UV'
    mats=[slot.material for slot in obj.material_slots]
    n=max(1,len(mats)); grid=math.ceil(math.sqrt(n)); cell=size//grid
    log(f'DIRECT ATLAS: {n} materialow -> grid {grid}x{grid}, cell {cell}px, atlas {size}px')

    atlas=np.zeros((size,size,4),dtype=np.float32); atlas[:,:,3]=1.0
    material_cells=[]
    for mi,mat in enumerate(mats):
        col=mi%grid; row=mi//grid; x0=col*cell; y0=row*cell
        img,base=find_base_source(mat)
        if img:
            try:
                tile=image_to_np_scaled(img,cell); atlas[y0:y0+cell,x0:x0+cell,:]=tile
            except Exception as e:
                log(f'WARN mat {mi:02d}: texture read failed ({e}); filling BaseColor')
                atlas[y0:y0+cell,x0:x0+cell,:]=np.array(base,dtype=np.float32)
        else: atlas[y0:y0+cell,x0:x0+cell,:]=np.array(base,dtype=np.float32)
        material_cells.append((col,row))

    out_img=bpy.data.images.new(obj.name+'_BaseColor_ATLAS',width=size,height=size,alpha=False,float_buffer=False)
    out_img.colorspace_settings.name='sRGB'; out_img.pixels.foreach_set(atlas.ravel())
    out_img.filepath_raw=str(out_png); out_img.file_format='PNG'; out_img.save(); del atlas; gc.collect()

    uvd=uv_layer.data
    for poly in obj.data.polygons:
        mi=min(max(poly.material_index,0),len(material_cells)-1); col,row=material_cells[mi]
        for li in poly.loop_indices:
            uv=uvd[li].uv; u=float(uv.x)%1.0; v=float(uv.y)%1.0
            uv.x=(col+u)/grid; uv.y=(row+v)/grid

    mat=bpy.data.materials.new(obj.name+'_VR_Atlas_Material'); mat.use_nodes=True
    nt=mat.node_tree; nt.nodes.clear()
    out=nt.nodes.new('ShaderNodeOutputMaterial'); bs=nt.nodes.new('ShaderNodeBsdfPrincipled'); tex=nt.nodes.new('ShaderNodeTexImage')
    tex.image=out_img; tex.interpolation='Linear'; tex.extension='EXTEND'
    nt.links.new(tex.outputs['Color'],bs.inputs['Base Color']); nt.links.new(bs.outputs['BSDF'],out.inputs['Surface'])
    bs.inputs['Roughness'].default_value=0.72; bs.inputs['Metallic'].default_value=0.0
    obj.data.materials.clear(); obj.data.materials.append(mat)
    for p in obj.data.polygons: p.material_index=0
    return out_img, mat

def world_bbox_diag(obj):
    pts=[obj.matrix_world @ Vector(c) for c in obj.bound_box]
    mn=Vector((min(p.x for p in pts),min(p.y for p in pts),min(p.z for p in pts)))
    mx=Vector((max(p.x for p in pts),max(p.y for p in pts),max(p.z for p in pts)))
    return max((mx-mn).length,1e-6)

def surface_area(obj):
    return max(sum(p.area for p in obj.data.polygons),1e-9)

def density_target(orig_tris, density):
    # These are approximate targets, not destructive collapse ratios.
    if density=='high': return min(orig_tris, 1800000), 0.08, 1
    if density=='balanced': return min(orig_tris, 900000), 0.14, 2
    if density=='aggressive': return min(orig_tris, 450000), 0.22, 3
    return min(orig_tris, 220000), 0.32, 4

def compute_voxel(obj,target_tris):
    # Estimate a useful voxel size from surface area and target triangle density.
    area=surface_area(obj); diag=world_bbox_diag(obj)
    voxel=math.sqrt(area/max(target_tris,1000))*0.72
    voxel=max(diag/2500.0, min(voxel, diag/120.0))
    return voxel

def apply_transforms(obj):
    select_only([obj],obj)
    try: bpy.ops.object.transform_apply(location=False,rotation=True,scale=True)
    except Exception as e: log(f'WARN transform apply: {e}')

def _configure_remesh(low, voxel, adapt):
    low.data.remesh_voxel_size=voxel
    low.data.remesh_voxel_adaptivity=adapt
    try: low.data.use_remesh_fix_poles=True
    except: pass
    try: low.data.use_remesh_preserve_volume=True
    except: pass
    try: low.data.use_remesh_preserve_attributes=False
    except: pass

def voxel_retopo(source,density):
    # Duplicate source; SOURCE stays untouched for UV projection.
    low=source.copy(); low.data=source.data.copy(); bpy.context.collection.objects.link(low); low.name=source.name+'_SMOOTH_LOW'
    while low.data.uv_layers: low.data.uv_layers.remove(low.data.uv_layers[0])

    _,_,orig_tris=mesh_stats(source); target,adapt,smooth_iter=density_target(orig_tris,density)
    voxel=compute_voxel(source,target)
    log(f'RETOPO TARGET: ~{target:,} tris | initial voxel={voxel:.6g} | adaptivity={adapt:.2f}')

    # Iterative voxel targeting. Voxel remesh creates a NEW continuous surface, so this
    # reduces density without the holes produced by Decimate. Triangle count roughly
    # scales with 1/voxel^2, therefore we can correct the voxel from measured output.
    max_passes=4
    for pass_i in range(1,max_passes+1):
        _configure_remesh(low,voxel,adapt)
        select_only([low],low)
        log(f'Remesh pass {pass_i}/{max_passes}: voxel={voxel:.6g} ...')
        bpy.ops.object.voxel_remesh()
        v,p,t=mesh_stats(low)
        log(f'  result: {v:,} verts | {p:,} faces | ~{t:,} tris')
        if t < 1000:
            raise RuntimeError('Voxel remesh dal zbyt malo geometrii. Uzyj wyzszej jakosci.')
        # Good range: do not over-process.
        if t <= target*1.25:
            break
        # Increase voxel aggressively enough to avoid multi-hour cleanup on millions of tris.
        factor=math.sqrt(t/max(target,1))*0.96
        factor=max(1.15,min(factor,4.0))
        voxel*=factor
        log(f'  Too dense ({t:,} > {int(target*1.25):,}). Auto-increasing voxel x{factor:.2f} -> {voxel:.6g}')

    v,p,t=mesh_stats(low)
    if t > target*1.6:
        log(f'WARN: still above target after remesh passes ({t:,} tris). Skipping expensive planar cleanup and continuing with current watertight mesh.')

    # Gentle volume-preserving smoothing AFTER density is under control.
    if smooth_iter>0:
        log(f'Smoothing {smooth_iter} iteration(s) on ~{t:,} tris ...')
        m=low.modifiers.new('VR_LAPLACIAN_SMOOTH','LAPLACIANSMOOTH'); m.iterations=smooth_iter
        m.lambda_factor=0.08 if density=='high' else 0.12
        try: m.use_volume_preserve=True
        except: pass
        select_only([low],low); bpy.ops.object.modifier_apply(modifier=m.name)

    # Planar cleanup only when mesh is reasonably sized; prevents hour-long operations.
    v,p,t=mesh_stats(low)
    if t <= target*1.6:
        log(f'Planar cleanup on ~{t:,} tris ...')
        select_only([low],low); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
        angle={'high':0.35,'balanced':0.7,'aggressive':1.2,'ultra':1.8}[density]
        try: bpy.ops.mesh.dissolve_limited(angle_limit=math.radians(angle), use_dissolve_boundaries=False)
        except Exception as e: log(f'WARN planar cleanup skipped: {e}')
        bpy.ops.object.mode_set(mode='OBJECT')
    else:
        log('Planar cleanup skipped: mesh still too dense for a safe/fast pass.')

    for poly in low.data.polygons: poly.use_smooth=True
    v,p,t=mesh_stats(low); log(f'FINAL RETOPO SHAPE: {v:,} verts | {p:,} faces | ~{t:,} tris (target ~{target:,})')
    return low

def make_low_uv(low):
    # Fresh non-overlapping atlas UV for the retopologized mesh.
    while low.data.uv_layers:
        low.data.uv_layers.remove(low.data.uv_layers[0])
    uv=low.data.uv_layers.new(name='ATLAS_UV'); low.data.uv_layers.active=uv
    select_only([low],low)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(66.0), island_margin=0.004, area_weight=0.0, correct_aspect=True, scale_to_bounds=True)
    bpy.ops.object.mode_set(mode='OBJECT')
    log('Low-poly UV atlas created.')


def bake_atlas_to_low(source, low, source_img, size, out_png):
    # Source already has ONE simple Direct-Atlas material, so selected-to-active bake
    # is stable and far faster than transferring UVs from ~5M source triangles.
    make_low_uv(low)

    bake_img=bpy.data.images.new(low.name+'_BaseColor_BAKED', width=size, height=size, alpha=False, float_buffer=False)
    bake_img.generated_color=(0.02,0.02,0.02,1.0)
    bake_img.colorspace_settings.name='sRGB'

    # Temporary target material + active Image Texture node.
    mat=bpy.data.materials.new(low.name+'_VR_BAKED_Material'); mat.use_nodes=True
    nt=mat.node_tree; nt.nodes.clear()
    out=nt.nodes.new('ShaderNodeOutputMaterial'); bs=nt.nodes.new('ShaderNodeBsdfPrincipled'); tex=nt.nodes.new('ShaderNodeTexImage')
    tex.image=bake_img; tex.name='BAKE_TARGET'; nt.nodes.active=tex; tex.select=True
    nt.links.new(tex.outputs['Color'],bs.inputs['Base Color']); nt.links.new(bs.outputs['BSDF'],out.inputs['Surface'])
    bs.inputs['Roughness'].default_value=0.72; bs.inputs['Metallic'].default_value=0.0
    low.data.materials.clear(); low.data.materials.append(mat)
    for p in low.data.polygons: p.material_index=0

    # Replace source shader with explicit texture -> emission, eliminating glTF shader ambiguity.
    src_mat = source.data.materials[0] if source.data.materials else None
    if not src_mat: raise RuntimeError('Brak materialu Direct Atlas na source.')
    src_mat.use_nodes=True; snt=src_mat.node_tree; snt.nodes.clear()
    sout=snt.nodes.new('ShaderNodeOutputMaterial'); emit=snt.nodes.new('ShaderNodeEmission'); stex=snt.nodes.new('ShaderNodeTexImage')
    stex.image=source_img; stex.interpolation='Linear'; stex.extension='EXTEND'
    snt.links.new(stex.outputs['Color'],emit.inputs['Color']); snt.links.new(emit.outputs['Emission'],sout.inputs['Surface'])

    scene=bpy.context.scene; scene.render.engine='BLENDER_EEVEE_NEXT'
    # Blender bake requires Cycles, but with one texture and no shader complexity this is deterministic.
    scene.render.engine='CYCLES'; scene.cycles.samples=1
    scene.render.bake.use_selected_to_active=True
    scene.render.bake.use_clear=True
    scene.render.bake.margin=8
    diag=world_bbox_diag(source)
    # Small cage distance relative to scene size. Large enough for voxel-remesh displacement,
    # not large enough to jump across nearby walls.
    scene.render.bake.cage_extrusion=max(diag*0.0025, 0.001)
    scene.render.bake.max_ray_distance=max(diag*0.01, 0.01)

    select_only([source,low],low)
    log(f'FAST BAKE high->low: {size}x{size} | cage={scene.render.bake.cage_extrusion:.5g} | ray={scene.render.bake.max_ray_distance:.5g}')
    bpy.ops.object.bake(type='EMIT')
    bake_img.filepath_raw=str(out_png); bake_img.file_format='PNG'; bake_img.save()
    log('BaseColor baked from single Direct Atlas source to low-poly.')
    return bake_img, mat

def export_glb(obj,path):
    select_only([obj],obj)
    bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',use_selection=True,export_apply=True,
        export_texcoords=True,export_normals=True,export_materials='EXPORT',export_image_format='AUTO')

def process_land(src,out_root,density,size):
    clear_scene(); land=src.stem; ld=out_root/land; ld.mkdir(parents=True,exist_ok=True)
    log(f'--- {land}: import {src.name}')
    source=join_meshes(import_glb(src),land+'_SOURCE_HIGH'); apply_transforms(source)
    v,p,t=mesh_stats(source); log(f'Original: {v:,} verts | {p:,} faces | ~{t:,} tris | {len(source.material_slots)} materials')
    atlas_path=ld/(land+'_BaseColor.png')
    source_img,atlas_mat=build_direct_atlas(source,size,atlas_path)
    log('Source Direct Atlas DONE (visual appearance preserved).')
    low=voxel_retopo(source,density)
    baked_path=ld/(land+'_BaseColor_VR.png')
    bake_atlas_to_low(source,low,source_img,size,baked_path)
    # Hide source; only low is exported.
    source.hide_render=True; source.hide_set(True)
    v,p,t=mesh_stats(low); log(f'FINAL smooth low: {v:,} verts | {p:,} faces | ~{t:,} tris | 1 material')
    out=ld/(land+'_VR_SMOOTH.glb'); export_glb(low,out)
    log(f'Saved {out.name} | {out.stat().st_size/1024/1024:.1f} MiB')
    gc.collect(); return out

def build_combined(outputs,out_root):
    clear_scene(); meshes=[]
    for p in outputs:
        bpy.ops.import_scene.gltf(filepath=str(p)); meshes += [o for o in bpy.context.selected_objects if o.type=='MESH']
    if not meshes: return
    select_only(meshes,meshes[0]); out=out_root/'ALL_LANDS_VR_SMOOTH_scene.glb'
    bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_apply=True,
        export_texcoords=True,export_normals=True,export_materials='EXPORT',export_image_format='AUTO')
    log(f'Saved combined scene: {out.name}')

def main():
    a=parse_args(); inp=Path(a.input); out=Path(a.output); out.mkdir(parents=True,exist_ok=True)
    files=sorted(list(inp.glob('*.glb'))+list(inp.glob('*.GLB')))
    if not files: raise RuntimeError(f'Brak plikow GLB w {inp}')
    log(f'Found {len(files)} GLB. density={a.density} atlas={a.size} TARGET_RETOPO=v7_FAST_BAKE')
    outputs=[]; failed=[]
    for f in files:
        try: outputs.append(process_land(f,out,a.density,a.size))
        except Exception as e:
            failed.append((f.name,str(e))); log(f'ERROR {f.name}: {e}'); traceback.print_exc()
    if outputs:
        try: build_combined(outputs,out)
        except Exception as e: log(f'Combined ERROR: {e}')
    with open(out/'optimizer.log','w',encoding='utf-8') as fp:
        fp.write('\n'.join(LOG)+'\n')
        if failed:
            fp.write('\nFAILED:\n'); [fp.write(f'{n}: {e}\n') for n,e in failed]
    if failed and not outputs: raise RuntimeError('Wszystkie landy nieudane.')

if __name__=='__main__': main()
