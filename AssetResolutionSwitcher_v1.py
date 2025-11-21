bl_info = {
    "name": "Texture Resolution Switcher",
    "author": "Arthur Vanholder",
    "version": (1, 0),
    "blender": (4, 5, 0,),
    "description": "Adds a panel to quickly change texture resolution of selected asset",
    "category":"Node"
}


import bpy
import os


class ResSwitchSettings(bpy.types.PropertyGroup):
    resolution_enum: bpy.props.EnumProperty(
        name="Resolution",
        description="Resolution to switch to",
        items=[
            ('1k',"1k", "1K resolution"),
            ('2k', "2k", "2k resolution"),
            ('4k',"4k", "4K resolution"),
            ('8k', "8k", "8k resolution")
        ]
    )
    
    
class ResSwitchOperator(bpy.types.Operator):
    bl_idname = "resswitch.switchresolution"
    bl_label = "Switch Resolution"
    
    def execute(self, context):
        newres = bpy.context.scene.res_switch_settings.resolution_enum
        try :
            nodes = bpy.context.selected_objects[0].active_material.node_tree.nodes
        except IndexError:
            self.report({'ERROR'}, "No selected object")
            nodes = None
            
        if(nodes != None):
            for node in nodes :
                if node.type == "TEX_IMAGE":
                    path = node.image.filepath
                    colorspace = node.image.colorspace_settings.name
                    mode = node.image.source
                    #detect current resolution
                    elements = path.split("\\")
                    current_res = elements[-2]
                    
                    #compare and build new path
                    if newres != current_res.lower:
                        newpath =""
                        for i in range(0, len(elements)-2):
                            newpath += elements[i]+'\\'
                            
                        newpath += newres +"\\"
                        newpath += elements[-1].replace(current_res.upper(), newres.upper())  
                        print(mode)  
                        
                        if mode == 'TILED':
                            newpath = newpath.replace("<UDIM>", "1001")
                            
                        #load new image
                        if os.path.isfile(newpath):
                            new_image = bpy.data.images.load(newpath)
                            new_image.colorspace_settings.name = colorspace
                            new_image.source = mode
                            node.image = new_image
                        else:
                            self.report({'ERROR'}, "File does not exist. : "+newpath)
        return {'FINISHED'}

    
class ResSwitchUI(bpy.types.Panel):
    bl_idname = "RES_SWITCH_PT_switcher_ui"
    bl_label = "Resolution Switcher"
    bl_space_type = 'NODE_EDITOR'
    bl_region_type = 'UI'
    bl_category = "Asset Management"

    def draw(self, context):
        layout = self.layout
        scene_settings = context.scene.res_switch_settings
        props = layout.prop(scene_settings, "resolution_enum")
        layout.operator("resswitch.switchresolution")
        layout.operator("outliner.orphans_purge")
    

def register():
    bpy.utils.register_class(ResSwitchOperator)
    bpy.utils.register_class(ResSwitchSettings)
    bpy.utils.register_class(ResSwitchUI)
    bpy.types.Scene.res_switch_settings = bpy.props.PointerProperty(type=ResSwitchSettings)


def unregister():
    bpy.utils.unregister_class(ResSwitchOperator)
    bpy.utils.unregister_class(ResSwitchSettings)
    bpy.utils.unregister_class(ResSwitchUI)
    
if __name__ == "__main__":
    register()