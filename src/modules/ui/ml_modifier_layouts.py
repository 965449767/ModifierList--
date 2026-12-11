import bpy

# Check if the modifier layouts can be imported from Blender. If not,
# import the layouts included in this addon. This is needed for 2.90 and
# later because the modifier layouts have been moved from Python into C
# in Blender 2.90 since 5.6.2020.
from bl_ui import properties_data_modifier
if hasattr(properties_data_modifier.DATA_PT_modifiers, "ARRAY"):
    from bl_ui.properties_data_modifier import DATA_PT_modifiers
else:
    from .properties_data_modifier import DATA_PT_modifiers

from..utils import get_gizmo_object_from_modifier


def BOOLEAN(layout, ob, md):
    context = bpy.context
    mp = DATA_PT_modifiers(context)
    mp.BOOLEAN(layout, ob, md)

    if ((md.operand_type == 'OBJECT' and not md.object)
            or (md.operand_type == 'COLLECTION' and not md.collection)):
        return

    layout.separator()
    layout.separator()

    if md.operand_type == 'OBJECT':
        row = layout.row(align=True)
        row.label(text="布尔物体：")
        op = row.operator("object.ml_select", text="选择")
        op.object_name = md.object.name
        op.unhide_object = True

        is_hidden = md.object.hide_get()
        icon = 'HIDE_ON' if is_hidden else 'HIDE_OFF'
        text = "Hide"
        if is_hidden:
            text = "Show"
        row.operator("object.ml_toggle_visibility_on_view_layer",
                     text=text, icon=icon).object_name = md.object.name

        layout.separator()

        row = layout.row(align=True)
        row.label(text="显示为：")
        row.prop(md.object, "display_type", text="")

        layout.separator()

        row = layout.row(align=True)
        row.label(text="着色：")
        op = row.operator("object.ml_smooth_shading_set", text="平滑")
        op.object_name = md.object.name
        op.shade_smooth = True

        op = row.operator("object.ml_smooth_shading_set", text="自动平滑")
        op.object_name = md.object.name
        op.auto_smooth = True

        for mod in md.object.modifiers:
            if mod.name == 'Smooth by Angle':
                row = layout.row(align=True)
                row.label(text="按角度平滑：")  
                row.prop(mod, '["Input_1"]', text="角度")
                break
            
        op = row.operator("object.ml_smooth_shading_set", text="平面")
        op.object_name = md.object.name
        op.shade_smooth = False


    elif md.operand_type == 'COLLECTION':
        layout.label(text="布尔集合：")

        layout.separator()

        # some collections are nested in other collections, so we need to take that into account
        def find_layer_collection(layer_coll, coll_name):
            if layer_coll.name == coll_name:
                return layer_coll
            for child in layer_coll.children:
                found = find_layer_collection(child, coll_name)
                if found:
                    return found
            return None

        layer_collection = find_layer_collection(context.view_layer.layer_collection, md.collection.name)
        layout.prop(layer_collection, "hide_viewport", text="隐藏")

        layout.separator()

        layout.label(text="设置物体的显示方式：")

        row = layout.row(align=True)

        op = row.operator("collection.objects_display_type_set", text="纹理")
        op.collection_name = md.collection.name
        op.display_type = 'TEXTURED'

        op = row.operator("collection.objects_display_type_set", text="实体")
        op.collection_name = md.collection.name
        op.display_type = 'SOLID'

        op = row.operator("collection.objects_display_type_set", text="线框")
        op.collection_name = md.collection.name
        op.display_type = 'WIRE'

        op = row.operator("collection.objects_display_type_set", text="边界范围")
        op.collection_name = md.collection.name
        op.display_type = 'BOUNDS'

        layout.separator()

        op = layout.operator("collection.ml_objects_smooth_shading_set",
                             text="将物体设为平滑着色")
        op.collection_name = md.collection.name
        op.shade_smooth = True

        op = layout.operator("collection.ml_objects_smooth_shading_set", text="将物体设为平直着色")
        op.collection_name = md.collection.name
        op.shade_smooth = False

        layout.separator()

        op = layout.operator("collection.ml_select_objects", text="选择物体")
        op.collection_name = md.collection.name


def LATTICE(layout, ob, md):
    context = bpy.context
    gizmo_ob = get_gizmo_object_from_modifier(md)

    if gizmo_ob:
        lat = gizmo_ob.data

        row = layout.row()
        row.enabled = not gizmo_ob.hide_viewport
        depress = gizmo_ob.mode == 'EDIT'
        if context.area.type == 'PROPERTIES':
            row.operator("object.lattice_toggle_editmode_prop_editor", text="编辑晶格",
                         depress=depress)
        else:
            row.operator("object.lattice_toggle_editmode", text="编辑晶格", depress=depress)

        layout.separator()

        row = layout.row()

        sub = row.column(align=True)
        sub.prop(lat, "points_u")
        sub.prop(lat, "points_v")
        sub.prop(lat, "points_w")

        sub = row.column(align=True)
        sub.prop(lat, "interpolation_type_u", text="")
        sub.prop(lat, "interpolation_type_v", text="")
        sub.prop(lat, "interpolation_type_w", text="")

        layout.separator()

        layout.prop(lat, "use_outside", text="仅外部")

        layout.separator()

    mp = DATA_PT_modifiers(context)
    mp.LATTICE(layout, ob, md)
