import bpy
from bpy.props import *
from bpy.types import Operator


class COLLECTION_OT_ml_objects_display_type_set(Operator):
    bl_idname = "collection.objects_display_type_set"
    bl_label = "设置集合中物体的显示类型"
    bl_description = "设置集合中物体的显示类型"
    bl_options = {'REGISTER', 'UNDO', 'INTERNAL'}

    collection_name: StringProperty(options={'HIDDEN'})
    display_type: StringProperty(options={'HIDDEN'})

    def execute(self, context):
        collection = bpy.data.collections[self.collection_name]

        for ob in collection.all_objects:
            ob.display_type = self.display_type

        return {'FINISHED'}
