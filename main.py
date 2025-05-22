import barcode
import bpy


bpy.context.preferences.view.show_splash = False
bpy.data.objects.remove(bpy.data.objects["Cube"])
default_collection = bpy.data.collections["Collection"]

def make_band_holes():
    delete_holes = bpy.data.collections.new("delete_holes")
    bpy.context.scene.collection.children.link(delete_holes)
    for ud in (-1, 0, 1):
        for n in (-1, 1):
            for h in range(0, 80, 10):
                bpy.ops.mesh.primitive_cylinder_add()
                c = bpy.context.object
                delete_holes.objects.link(c)
                default_collection.objects.unlink(c)
                c.location = (
                    (35 + h) * n + (abs(ud) * 5 * -n),
                    ud * 7,
                    0
                )
                c.dimensions = (7, 7, 5)

    return delete_holes

def make_band(length=200, width=23, height=1.5):
    col = bpy.data.collections.new("band")
    bpy.context.scene.collection.children.link(col)

    bpy.ops.mesh.primitive_cube_add()
    c = bpy.context.object
    col.objects.link(c)
    default_collection.objects.unlink(c)
    c.name = "band"
    c.dimensions = (length, width, height)
    c.location = (0,0,height * 0.5)

    for (x,n) in ((1, "left"),(-1, "right")):
        bpy.ops.mesh.primitive_cylinder_add()
        c = bpy.context.object
        col.objects.link(c)
        default_collection.objects.unlink(c)
        c.name = f"rounded_{n}"
        c.dimensions = (width, width, height)
        c.location = (x * length / 2,0, height * 0.5)

    return col

def make_barcode(d2encode="A9436613", line_len=12, line_width=0.45):
    col = bpy.data.collections.new("barcode_lines")
    bpy.context.scene.collection.children.link(col)

    bc = barcode.Code128(d2encode)
    r = bc.build()[0]
    for i, c in enumerate(r):
        if c == "1":
            bpy.ops.mesh.primitive_cube_add()
            c = bpy.context.object
            col.objects.link(c)
            default_collection.objects.unlink(c)
            c.name = f"line_{i}"
            c.dimensions = (line_width, line_len, 1)
            c.location = ((line_width * (i - (len(r)/2) )), 3, 1.5)

    return col

def add_text(name="A9436613 - BRAD"):
    bpy.ops.object.text_add()
    t = bpy.context.object
    t.name = "text_username"
    t.data.body = name

    bpy.ops.object.modifier_add(type='SOLIDIFY')
    bpy.ops.object.modifier_apply(modifier="Solidify_")
    bpy.context.object.modifiers["Solidify"].thickness = 1

    t.scale = (5, 5, 1)
    bpy.context.view_layer.update()

    t.location.x = t.dimensions.x * -0.5
    t.location.y = -9
    t.location.z = 2
    bpy.ops.object.convert(target="MESH")
    return t

def main():
    band_collection = make_band()
    bpy.ops.object.select_all(action="DESELECT")
    o = band_collection.objects["band"]

    o.select_set(True)
    mod = o.modifiers.new(name=f"diff_{o.name}_band", type="BOOLEAN")
    mod.operation = "UNION"
    mod.operand_type = "COLLECTION"
    mod.collection = band_collection

    band_collection.objects["rounded_right"].hide_viewport = True
    band_collection.objects["rounded_left"].hide_viewport = True

    band_holes = make_band_holes()

    for o in band_collection.objects:
        bpy.ops.object.select_all(action="DESELECT")
        o.select_set(True)

        mod = o.modifiers.new(name=f"diff_{o.name}_holes", type="BOOLEAN")
        mod.operation = "DIFFERENCE"
        mod.operand_type = "COLLECTION"
        mod.collection = band_holes
    band_holes.hide_viewport = True

    barcode_collection = make_barcode()
    bpy.ops.object.select_all(action="DESELECT")
    o = band_collection.objects["band"]
    o.select_set(True)

    mod = o.modifiers.new(name=f"diff_{o.name}_lines", type="BOOLEAN")
    mod.operation = "DIFFERENCE"
    mod.operand_type = "COLLECTION"
    mod.collection = barcode_collection
    barcode_collection.hide_viewport = True

    text_object = add_text()
    bpy.ops.object.select_all(action="DESELECT")
    o = band_collection.objects["band"]
    o.select_set(True)

    mod = o.modifiers.new(name=f"diff_{o.name}_text", type="BOOLEAN")
    mod.operation = "DIFFERENCE"
    mod.object = text_object
    text_object.hide_viewport = True

    bpy.ops.object.select_all(action="DESELECT")
    o = band_collection.objects["band"]
    o.select_set(True)
    bpy.ops.wm.stl_export(filepath=f"./{o.name}.stl", export_selected_objects=True)
    #bpy.ops.export_mesh.stl(filepath=f"./{o.name}.stl", use_selection=True)


if __name__ == "__main__":
    main()
