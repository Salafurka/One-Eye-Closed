# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (c) 2026 Pawel Soloducha / Pablo Salafurka
"""Blender 5.3: import generated GLB and set emissive texture material like source splat.
Run from Scripting. File picker opens. The active Blender scene remains untouched except the imported model.
"""
import bpy
from bpy.props import StringProperty
from bpy_extras.io_utils import ImportHelper

class WM_OT_import_splat2mesh(bpy.types.Operator, ImportHelper):
    bl_idname = 'wm.import_splat2mesh_glb'
    bl_label = 'Import Splat2Mesh GLB'
    bl_description = 'Import approximate low-poly textured GLB and preview its base colors without scene lighting'
    filename_ext = '.glb'
    filter_glob: StringProperty(default='*.glb', options={'HIDDEN'})

    def execute(self, context):
        before = set(bpy.data.objects)
        try:
            bpy.ops.import_scene.gltf(filepath=self.filepath)
        except Exception as exc:
            self.report({'ERROR'}, f'GLB import failed: {exc}')
            return {'CANCELLED'}
        imported = set(bpy.data.objects) - before
        mats = {slot.material for ob in imported if ob.type == 'MESH' for slot in ob.material_slots if slot.material}
        for mat in mats:
            mat.use_nodes = True
            nodes=mat.node_tree.nodes
            links=mat.node_tree.links
            tex=next((n for n in nodes if n.type=='TEX_IMAGE' and n.image), None)
            if not tex: continue
            img=tex.image
            nodes.clear()
            out=nodes.new('ShaderNodeOutputMaterial'); out.location=(360,0)
            emit=nodes.new('ShaderNodeEmission'); emit.location=(100,0)
            tex=nodes.new('ShaderNodeTexImage'); tex.location=(-180,0)
            tex.image=img
            links.new(tex.outputs['Color'],emit.inputs['Color'])
            links.new(emit.outputs['Emission'],out.inputs['Surface'])
            mat.diffuse_color=(1,1,1,1)
        self.report({'INFO'}, f'Imported {len(imported)} objects / {len(mats)} material(s)')
        return {'FINISHED'}

# Re-register safely after editing script and running again
try:
    bpy.utils.unregister_class(WM_OT_import_splat2mesh)
except Exception:
    pass
bpy.utils.register_class(WM_OT_import_splat2mesh)
bpy.ops.wm.import_splat2mesh_glb('INVOKE_DEFAULT')
