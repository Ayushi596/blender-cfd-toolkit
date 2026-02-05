bl_info = {
    "name": "CFD Geometry Toolkit",
    "author": "Ayushi",
    "version": (2, 0),
    "blender": (5, 0, 0),
    "location": "View3D > Sidebar > CFD",
    "description": "Mesh preprocessing tools for CFD/OpenFOAM",
    "category": "Object",
}

import bpy
import os
from mathutils import Vector


# ------------------------------------------------
# CLEAN MESH
# ------------------------------------------------
class CFD_OT_clean_mesh(bpy.types.Operator):
    bl_idname = "cfd.clean_mesh"
    bl_label = "Clean Mesh"
    bl_description = "Remove doubles, delete loose geometry, and fix normals for watertight CFD meshes"


    def execute(self, context):

        for obj in context.selected_objects:

            if obj.type != "MESH":
                continue

            context.view_layer.objects.active = obj
            bpy.ops.object.mode_set(mode='EDIT')

            bpy.ops.mesh.select_all(action='SELECT')
            bpy.ops.mesh.remove_doubles()
            bpy.ops.mesh.delete_loose()
            bpy.ops.mesh.normals_make_consistent()

            bpy.ops.object.mode_set(mode='OBJECT')

        self.report({'INFO'}, "Mesh cleaned")
        return {'FINISHED'}


# ------------------------------------------------
# APPLY TRANSFORMS
# ------------------------------------------------
class CFD_OT_apply_transforms(bpy.types.Operator):
    bl_idname = "cfd.apply_transforms"
    bl_label = "Apply Transforms"
    bl_description = "Apply location, rotation, and scale to avoid incorrect simulation dimensions"


    def execute(self, context):
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        return {'FINISHED'}


# ------------------------------------------------
# TRIANGULATE (VERY useful for CFD)
# ------------------------------------------------
class CFD_OT_triangulate(bpy.types.Operator):
    bl_idname = "cfd.triangulate"
    bl_label = "Triangulate Mesh"
    bl_description = "Convert quads/ngons to triangles for better CFD and STL compatibility"


    def execute(self, context):

        for obj in context.selected_objects:

            if obj.type != "MESH":
                continue

            context.view_layer.objects.active = obj
            bpy.ops.object.mode_set(mode='EDIT')

            bpy.ops.mesh.select_all(action='SELECT')
            bpy.ops.mesh.quads_convert_to_tris()

            bpy.ops.object.mode_set(mode='OBJECT')

        self.report({'INFO'}, "Converted to triangles")
        return {'FINISHED'}


# ------------------------------------------------
# MESH STATS
# ------------------------------------------------
class CFD_OT_stats(bpy.types.Operator):
    bl_idname = "cfd.stats"
    bl_label = "Mesh Statistics"
    bl_description = "Display vertex and face count of selected meshes"


    def execute(self, context):

        for obj in context.selected_objects:
            if obj.type == "MESH":
                m = obj.data
                self.report({'INFO'},
                            f"{obj.name} → V:{len(m.vertices)} F:{len(m.polygons)}")

        return {'FINISHED'}


# ------------------------------------------------
# CHECK NON-MANIFOLD (VERY important for CFD)
# ------------------------------------------------
class CFD_OT_check_nonmanifold(bpy.types.Operator):
    bl_idname = "cfd.check_nonmanifold"
    bl_label = "Highlight Non-Manifold"
    bl_description = "Highlight non-manifold edges that can break CFD meshing"


    def execute(self, context):

        for obj in context.selected_objects:

            if obj.type != "MESH":
                continue

            context.view_layer.objects.active = obj

            bpy.ops.object.mode_set(mode='EDIT')

            # force EDGE mode (Blender 5 safe)
            context.tool_settings.mesh_select_mode = (False, True, False)

            bpy.ops.mesh.select_all(action='DESELECT')
            bpy.ops.mesh.select_non_manifold()

            bpy.ops.object.mode_set(mode='OBJECT')

        self.report({'INFO'}, "Non-manifold parts highlighted")
        return {'FINISHED'}


# ------------------------------------------------
# AUTO FIX HOLES (CFD repair)
# ------------------------------------------------
class CFD_OT_fix_holes(bpy.types.Operator):
    bl_idname = "cfd.fix_holes"
    bl_label = "Auto Fix Holes"
    bl_description = "Automatically fill holes and repair open surfaces"


    def execute(self, context):

        for obj in context.selected_objects:

            if obj.type != "MESH":
                continue

            context.view_layer.objects.active = obj
            bpy.ops.object.mode_set(mode='EDIT')

            # edge mode
            context.tool_settings.mesh_select_mode = (False, True, False)

            bpy.ops.mesh.select_all(action='DESELECT')
            bpy.ops.mesh.select_non_manifold()

            # fill holes
            bpy.ops.mesh.fill()

            bpy.ops.object.mode_set(mode='OBJECT')

        self.report({'INFO'}, "Holes repaired automatically")
        return {'FINISHED'}


# ------------------------------------------------
# MESH VOLUME CALCULATOR (CFD important)
# ------------------------------------------------
import bmesh

class CFD_OT_volume(bpy.types.Operator):
    bl_idname = "cfd.volume"
    bl_label = "Compute Volume"
    bl_description = "Compute approximate mesh volume (useful for validation and scaling)"


    def execute(self, context):

        total_volume = 0

        for obj in context.selected_objects:

            if obj.type != "MESH":
                continue

            # create bmesh copy
            bm = bmesh.new()
            bm.from_mesh(obj.data)

            # must triangulate for volume calc
            bmesh.ops.triangulate(bm, faces=bm.faces)

            volume = bm.calc_volume()
            total_volume += volume

            bm.free()

        self.report({'INFO'}, f"Total Volume: {round(total_volume, 4)}")

        return {'FINISHED'}


# ------------------------------------------------
# BOUNDING BOX (for blockMesh)
# ------------------------------------------------
class CFD_OT_bbox(bpy.types.Operator):
    bl_idname = "cfd.bounding_box"
    bl_label = "Compute Bounding Box"
    bl_description = "Calculate bounding box limits for blockMesh generation"


    def execute(self, context):

        obj = context.active_object

        if obj.type != "MESH":
            self.report({'ERROR'}, "Select a mesh object")
            return {'CANCELLED'}

        coords = [obj.matrix_world @ v.co for v in obj.data.vertices]

        xs = [c.x for c in coords]
        ys = [c.y for c in coords]
        zs = [c.z for c in coords]

        xmin, xmax = min(xs), max(xs)
        ymin, ymax = min(ys), max(ys)
        zmin, zmax = min(zs), max(zs)

        self.report({'INFO'},
            f"X:{xmin:.3f}-{xmax:.3f}  Y:{ymin:.3f}-{ymax:.3f}  Z:{zmin:.3f}-{zmax:.3f}"
        )

        return {'FINISHED'}


# ------------------------------------------------
# GENERATE blockMeshDict (OpenFOAM)
# ------------------------------------------------
class CFD_OT_blockmesh(bpy.types.Operator):
    bl_idname = "cfd.blockmesh"
    bl_label = "Generate blockMeshDict"
    bl_description = "Generate OpenFOAM blockMeshDict using bounding box and cell resolution"


    def execute(self, context):

        scene = context.scene
        nx = scene.cfd_cells_x
        ny = scene.cfd_cells_y
        nz = scene.cfd_cells_z

        use_scale = scene.cfd_use_unit_scale
        scale = scene.cfd_scale_factor



        obj = context.active_object

        if not obj or obj.type != 'MESH':
            self.report({'ERROR'}, "Select a mesh")
            return {'CANCELLED'}

        bbox = [obj.matrix_world @ Vector(c) for c in obj.bound_box]

        xs = [v.x for v in bbox]
        ys = [v.y for v in bbox]
        zs = [v.z for v in bbox]

        xmin, xmax = min(xs), max(xs)
        ymin, ymax = min(ys), max(ys)
        zmin, zmax = min(zs), max(zs)

        # apply scaling if enabled
        if use_scale:
            xmin *= scale
            xmax *= scale
            ymin *= scale
            ymax *= scale
            zmin *= scale
            zmax *= scale  


        # -----------------------------
        # round for clean blockMeshDict
        # -----------------------------
        xmin, xmax = round(xmin, 6), round(xmax, 6)
        ymin, ymax = round(ymin, 6), round(ymax, 6)
        zmin, zmax = round(zmin, 6), round(zmax, 6)

        folder = bpy.path.abspath("//system/")
        os.makedirs(folder, exist_ok=True)

        filepath = os.path.join(folder, "blockMeshDict")

        content = f"""
FoamFile
{{
    version 2.0;
    format ascii;
    class dictionary;
    object blockMeshDict;
}}

convertToMeters 1;

vertices
(
    ({xmin} {ymin} {zmin})
    ({xmax} {ymin} {zmin})
    ({xmax} {ymax} {zmin})
    ({xmin} {ymax} {zmin})
    ({xmin} {ymin} {zmax})
    ({xmax} {ymin} {zmax})
    ({xmax} {ymax} {zmax})
    ({xmin} {ymax} {zmax})
);

blocks
(
    hex (0 1 2 3 4 5 6 7) ({nx} {ny} {nz}) simpleGrading (1 1 1)

);

edges ();
boundary
(
    inlet
    {{
        type patch;
        faces ((0 4 7 3));
    }}

    outlet
    {{
        type patch;
        faces ((1 2 6 5));
    }}

    walls
    {{
        type wall;
        faces
        (
            (0 1 5 4)
            (3 2 6 7)
            (0 3 2 1)
            (4 5 6 7)
        );
    }}
);
mergePatchPairs ();
"""

        with open(filepath, "w") as f:
            f.write(content)

        self.report({'INFO'}, "blockMeshDict generated in system/")
        return {'FINISHED'}



# ------------------------------------------------
# EXPORT STL (Blender 5 operator)
# ------------------------------------------------
class CFD_OT_export_selected(bpy.types.Operator):
    bl_idname = "cfd.export_selected"
    bl_label = "Export Selected STL"
    bl_description = "Export selected objects as STL for OpenFOAM triSurface"


    def execute(self, context):

        folder = bpy.path.abspath("//")

        bpy.ops.wm.stl_export(
            filepath=os.path.join(folder, "selected.stl"),
            export_selected_objects=True
        )

        self.report({'INFO'}, "selected.stl exported")
        return {'FINISHED'}


# ------------------------------------------------
# CREATE FULL OPENFOAM CASE (PRO FEATURE)
# ------------------------------------------------
class CFD_OT_create_case(bpy.types.Operator):
    bl_idname = "cfd.create_case"
    bl_label = "Create OpenFOAM Case"
    bl_description = "Create full OpenFOAM folder structure with controlDict, fvSchemes, and fvSolution"


    def execute(self, context):

        base = bpy.path.abspath("//")

        constant = os.path.join(base, "constant")
        trisurf = os.path.join(constant, "triSurface")
        system = os.path.join(base, "system")
        zero = os.path.join(base, "0")

        os.makedirs(trisurf, exist_ok=True)
        os.makedirs(system, exist_ok=True)
        os.makedirs(zero, exist_ok=True)

        # -----------------------------
        # Export STL
        # -----------------------------
        bpy.ops.wm.stl_export(
            filepath=os.path.join(trisurf, "selected.stl"),
            export_selected_objects=True
        )

        # -----------------------------
        # controlDict
        # -----------------------------
        controlDict = """FoamFile
{
    version 2.0;
    format ascii;
    class dictionary;
    object controlDict;
}

application simpleFoam;

startFrom startTime;
startTime 0;

stopAt endTime;
endTime 1000;

deltaT 1;

writeControl timeStep;
writeInterval 100;

runTimeModifiable true;
"""

        with open(os.path.join(system, "controlDict"), "w") as f:
            f.write(controlDict)

        # -----------------------------
        # fvSchemes
        # -----------------------------
        fvSchemes = """FoamFile
{
    version 2.0;
    format ascii;
    class dictionary;
    object fvSchemes;
}

ddtSchemes { default steadyState; }
divSchemes { default Gauss upwind; }
gradSchemes { default Gauss linear; }
laplacianSchemes { default Gauss linear corrected; }
interpolationSchemes { default linear; }
snGradSchemes { default corrected; }
"""

        with open(os.path.join(system, "fvSchemes"), "w") as f:
            f.write(fvSchemes)

        # -----------------------------
        # fvSolution
        # -----------------------------
        fvSolution = """FoamFile
{
    version 2.0;
    format ascii;
    class dictionary;
    object fvSolution;
}

solvers
{
    p { solver PCG; tolerance 1e-6; relTol 0; }
    U { solver smoothSolver; tolerance 1e-5; relTol 0; }
}

SIMPLE
{
    nNonOrthogonalCorrectors 0;
}
"""

        with open(os.path.join(system, "fvSolution"), "w") as f:
            f.write(fvSolution)

        self.report({'INFO'}, "Full OpenFOAM case created")

        return {'FINISHED'}


# ------------------------------------------------
# ONE CLICK FULL PIPELINE (PRO LEVEL FEATURE)
# ------------------------------------------------
class CFD_OT_prepare_all(bpy.types.Operator):
    bl_idname = "cfd.prepare_all"
    bl_label = "Prepare Full CFD Case"
    bl_description = "Run full automatic pipeline: clean → triangulate → export → case → blockMesh"


    def execute(self, context):

        # ensure something selected
        if not context.selected_objects:
            self.report({'ERROR'}, "Select at least one mesh object")
            return {'CANCELLED'}

        # -------------------------
        # Run full pipeline
        # -------------------------
        bpy.ops.cfd.clean_mesh()
        bpy.ops.cfd.apply_transforms()
        bpy.ops.cfd.triangulate()
        bpy.ops.cfd.create_case()
        bpy.ops.cfd.blockmesh()

        self.report({'INFO'}, "Full CFD case prepared automatically")

        return {'FINISHED'}


# ------------------------------------------------
# UI PANEL
# ------------------------------------------------
class CFD_PT_panel(bpy.types.Panel):
    bl_label = "CFD Toolkit"
    bl_idname = "CFD_PT_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "CFD"

    def draw(self, context):

        layout = self.layout
        scene = context.scene


        # =====================================
        # PREPARATION
        # =====================================
        box = layout.box()
        box.label(text="Preparation", icon="MODIFIER")

        col = box.column(align=True)
        col.operator("cfd.clean_mesh", icon="BRUSH_DATA")
        col.operator("cfd.apply_transforms", icon="OBJECT_ORIGIN")
        col.operator("cfd.triangulate", icon="MOD_TRIANGULATE")


        # =====================================
        # ANALYSIS
        # =====================================
        box = layout.box()
        box.label(text="Analysis", icon="VIEWZOOM")

        col = box.column(align=True)
        col.operator("cfd.stats", icon="INFO")
        col.operator("cfd.volume", icon="MESH_CUBE")
        col.operator("cfd.check_nonmanifold", icon="ERROR")
        col.operator("cfd.fix_holes", icon="TOOL_SETTINGS")
        col.operator("cfd.bounding_box", icon="SHADING_BBOX")


        # =====================================
        # MESH RESOLUTION
        # =====================================
        box = layout.box()
        box.label(text="Mesh Resolution (blockMesh)", icon="GRID")

        col = box.column(align=True)
        col.prop(scene, "cfd_cells_x")
        col.prop(scene, "cfd_cells_y")
        col.prop(scene, "cfd_cells_z")


        # =====================================
        # UNIT SCALING
        # =====================================
        box = layout.box()
        box.label(text="Units", icon="EMPTY_ARROWS")

        col = box.column(align=True)
        col.prop(scene, "cfd_use_unit_scale")
        col.prop(scene, "cfd_scale_factor")


        # =====================================
        # OPENFOAM CASE
        # =====================================
        box = layout.box()
        box.label(text="OpenFOAM Case", icon="CONSOLE")

        col = box.column(align=True)
        col.operator("cfd.prepare_all", icon="PLAY")
        col.operator("cfd.create_case", icon="NEWFOLDER")
        col.operator("cfd.blockmesh", icon="FILE_SCRIPT")


        # =====================================
        # EXPORT
        # =====================================
        box = layout.box()
        box.label(text="Export", icon="EXPORT")

        box.operator("cfd.export_selected", icon="MESH_DATA")



# ------------------------------------------------
# CELL COUNT PROPERTIES (OpenFOAM mesh resolution)
# ------------------------------------------------
def register_properties():

    bpy.types.Scene.cfd_cells_x = bpy.props.IntProperty(
        name="Cells X",
        default=20,
        min=1,
        description="Number of cells in X direction"
    )

    bpy.types.Scene.cfd_cells_y = bpy.props.IntProperty(
        name="Cells Y",
        default=20,
        min=1,
        description="Number of cells in Y direction"
    )

    bpy.types.Scene.cfd_cells_z = bpy.props.IntProperty(
        name="Cells Z",
        default=20,
        min=1,
        description="Number of cells in Z direction"
    )

    bpy.types.Scene.cfd_use_unit_scale = bpy.props.BoolProperty(
        name="Convert mm → meters",
        default=True,
        description="Scale geometry for OpenFOAM (recommended for mm models)"
    )

    bpy.types.Scene.cfd_scale_factor = bpy.props.FloatProperty(
        name="Scale Factor",
        default=0.001,
        min=0.000001,
        description="Multiply coordinates by this value"
    )



def unregister_properties():

    del bpy.types.Scene.cfd_cells_x
    del bpy.types.Scene.cfd_cells_y
    del bpy.types.Scene.cfd_cells_z
    del bpy.types.Scene.cfd_use_unit_scale
    del bpy.types.Scene.cfd_scale_factor



# ------------------------------------------------
# REGISTER
# ------------------------------------------------
classes = [
    CFD_OT_clean_mesh,
    CFD_OT_apply_transforms,
    CFD_OT_triangulate,                 
    CFD_OT_stats,
    CFD_OT_check_nonmanifold,
    CFD_OT_fix_holes,
    CFD_OT_volume,
    CFD_OT_bbox,
    CFD_OT_blockmesh,
    CFD_OT_export_selected,
    CFD_OT_create_case,
    CFD_OT_prepare_all,
    CFD_PT_panel,
]


def register():
    register_properties()
    for c in classes:
        bpy.utils.register_class(c)


def unregister():
    for c in reversed(classes):
        bpy.utils.unregister_class(c)
    unregister_properties()


if __name__ == "__main__":
    register()