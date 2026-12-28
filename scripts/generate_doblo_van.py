import bpy, math, os, json, argparse, sys
from mathutils import Vector

def get_args():
    av=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    p=argparse.ArgumentParser()
    p.add_argument("--out",default="out")
    p.add_argument("--body",default="#AEB4B8")
    return p.parse_args(av)

def material(name, hx, metallic=0.0, rough=.45):
    h=hx.lstrip("#"); rgb=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    rgb=[v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in rgb]
    m=bpy.data.materials.new(name); m.diffuse_color=(*rgb,1); m.use_nodes=True
    b=m.node_tree.nodes.get("Principled BSDF"); b.inputs["Base Color"].default_value=(*rgb,1)
    b.inputs["Metallic"].default_value=metallic; b.inputs["Roughness"].default_value=rough
    return m

def cube(name, loc, dims, mat, bevel=.025, rot=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o=bpy.context.object; o.name=name; o.dimensions=dims
    if rot: o.rotation_euler=rot
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        b=o.modifiers.new("Manufactured edge radii","BEVEL"); b.width=bevel; b.segments=3
        o.modifiers.new("Weighted corner normals","WEIGHTED_NORMAL")
    o.data.materials.append(mat); return o

def cyl(name, loc, radius, depth, mat, rot=(math.pi/2,0,0), verts=48):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth, location=loc, rotation=rot)
    o=bpy.context.object; o.name=name; o.data.materials.append(mat)
    for f in o.data.polygons: f.use_smooth=True
    b=o.modifiers.new("Soft rim edges","BEVEL"); b.width=.012; b.segments=2
    o.modifiers.new("Weighted normals","WEIGHTED_NORMAL")
    return o

def main():
    a=get_args(); os.makedirs(a.out,exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True)
    paint=material("Body | metallic silver grey",a.body,.72,.27)
    black=material("Exterior | textured black","#171A1D",.05,.72)
    glass=material("Glass | deep blue tint","#263B48",.35,.16)
    lens=material("Headlamp | clear glass","#E8F0F1",.2,.16)
    red=material("Tail lamp | red","#B51F25",.12,.28)
    chrome=material("Trim | brushed aluminium","#AEB9C0",.8,.23)
    tyre=material("Tyres | rubber","#101112",0,.88)
    alloy=material("Wheels | silver steel","#AEB5BA",.78,.28)
    amber=material("Indicators | amber","#E58A28",.12,.3)
    cabin=material("Cabin | dark polymer","#252A2E",.04,.78)
    fabric=material("Seats | charcoal fabric","#41484D",0,.9)
    # Approximate production dimensions: 4.403 x 1.921 x 1.796 m.
    # Front is -Y; Z is up. Van cargo body is deliberately windowless.
    cube("Chassis and floor",(0,0,.49),(1.78,4.05,.30),black,.09)
    cube("Lower painted body",(0,0,.72),(1.82,4.16,.55),paint,.14)
    cube("Cargo body shell",(0,.40,1.25),(1.78,2.70,1.13),paint,.12)
    cube("Roof panel",(0,.43,1.79),(1.75,2.68,.10),paint,.045)
    cube("Cab roof",(0,-1.18,1.78),(1.76,1.30,.12),paint,.055)
    cube("Hood",(0,-1.77,1.25),(1.70,.72,.20),paint,.09)
    cube("Front bumper",(0,-2.105,.48),(1.90,.20,.31),black,.075)
    cube("Rear bumper",(0,2.105,.48),(1.90,.20,.31),black,.075)
    # Front fascia
    cube("Upper grille surround",(0,-2.035,1.02),(.91,.075,.23),black,.045)
    cube("Grille insert",(0,-2.078,1.02),(.76,.025,.145),black,.018)
    for z in (.975,1.005,1.035,1.065):
        cube("Grille chrome slat",(0,-2.096,z),(.69,.012,.009),chrome,.003)
    cyl("Round FIAT emblem",(0,-2.11,1.025),.075,.025,chrome,rot=(math.pi/2,0,0),verts=48)
    for x in (-.69,.69):
        cube("Headlamp housing",(x,-2.04,1.30),(.43,.09,.24),black,.065)
        cube("Headlamp lens",(x,-2.092,1.30),(.35,.025,.16),lens,.045)
        cube("LED signature",(x,-2.11,1.25),(.25,.012,.018),chrome,.007)
        cube("Amber indicator",(x+(.13 if x<0 else -.13),-2.11,1.34),(.045,.014,.07),amber,.01)
        cube("Fog lamp",(x,-2.115,.52),(.13,.025,.09),lens,.025)
    cube("Lower air intake",(0,-2.115,.78),(.72,.025,.11),black,.025)
    # Windshield and front cabin glazing
    cube("Windshield",(0,-1.49,1.52),(1.48,.035,.46),glass,.055,rot=(math.radians(-12),0,0))
    # Side panels, cab windows, sliding door outline and handles
    for side in (-1,1):
        x=side*.91
        cube("Front door outer skin",(x,-.82,.99),(.055,.91,.76),paint,.025)
        cube("Front side window",(side*.916,-.91,1.49),(.028,.64,.39),glass,.035)
        cube("A pillar",(side*.925,-1.25,1.50),(.045,.055,.48),black,.012)
        cube("B pillar",(side*.925,-.54,1.49),(.05,.055,.44),black,.012)
        cube("Door handle",(side*.95,-.47,1.08),(.035,.16,.045),black,.012)
        cube("Sliding door handle",(side*.95,.55,1.17),(.035,.16,.045),black,.012)
        cube("Sliding door front seam",(side*.904,-.13,1.20),(.014,.018,.94),black,.004)
        cube("Sliding door rear seam",(side*.904,1.18,1.20),(.014,.018,.94),black,.004)
        cube("Side protective moulding",(side*.925,.52,.68),(.05,2.05,.14),black,.025)
        cube("Side sill trim",(side*.925,-.05,.51),(.06,2.7,.10),black,.025)
        cube("Mirror arm",(side*1.00,-1.02,1.43),(.20,.07,.055),black,.02)
        cube("Mirror housing",(side*1.12,-1.02,1.49),(.19,.25,.19),black,.05)
        cube("Mirror glass",(side*1.22,-1.02,1.49),(.018,.17,.12),glass,.02)
        cube("Front wheel arch trim",(side*.92,-1.38,.58),(.045,.92,.76),black,.18)
        cube("Rear wheel arch trim",(side*.92,1.35,.58),(.045,.92,.76),black,.18)
        cube("Fuel filler flap",(side*.915,1.68,1.34),(.018,.19,.20),paint,.02)
    # Rear double doors and vertical lamps
    cube("Rear left door",(-.445,2.105,1.25),(.87,.045,1.08),paint,.045)
    cube("Rear right door",(.445,2.105,1.25),(.87,.045,1.08),paint,.045)
    cube("Rear door centre seam",(0,2.134,1.25),(.016,.012,1.02),black,.003)
    for x in (-.77,.77):
        cube("Vertical tail light",(x,2.14,1.25),(.15,.075,.67),red,.04)
        cube("Reverse light",(x,2.185,1.04),(.085,.016,.12),lens,.015)
    for x in (-.24,.24):
        cube("Rear door handle",(x,2.145,1.42),(.12,.035,.05),black,.012)
    # Wheels, steel rims and lug pattern. Four separate wheel assemblies.
    for x in (-.91,.91):
        for y in (-1.38,1.35):
            cyl("Tyre",(x,y,.55),.355,.22,tyre)
            cyl("Steel rim",(x+(.116 if x>0 else -.116),y,.55),.235,.035,alloy)
            cyl("Hub centre",(x+(.138 if x>0 else -.138),y,.55),.085,.04,black)
            for k in range(8):
                t=2*math.pi*k/8
                cyl("Wheel lug",(x+(.142 if x>0 else -.142),y+math.sin(t)*.16,.55+math.cos(t)*.16),.014,.028,chrome,verts=12)
    # Wipers and roof details
    for x in (-.40,.40):
        cube("Windscreen wiper",(x,-1.84,1.31),(.47,.022,.018),black,.008,rot=(0,0,math.radians(-8)))
    cube("Roof antenna",(0,-.78,1.87),(.025,.025,.22),black,.01,rot=(0,math.radians(12),0))
    # Interior visible through windscreen
    cube("Dashboard",(0,-1.10,1.16),(1.43,.34,.19),cabin,.06)
    cube("Instrument binnacle",(-.43,-1.25,1.27),(.43,.15,.14),black,.04)
    for x in (-.47,.47):
        cube("Front seat cushion",(x,-.48,.91),(.43,.46,.16),fabric,.065)
        cube("Front seat back",(x,-.28,1.18),(.43,.16,.50),fabric,.065,rot=(math.radians(-7),0,0))
    cyl("Steering column",(-.47,-1.02,1.22),.035,.27,black,rot=(0,math.pi/2,0),verts=24)
    bpy.ops.mesh.primitive_torus_add(major_radius=.18,minor_radius=.018,major_segments=40,minor_segments=10,location=(-.47,-1.17,1.24),rotation=(math.pi/2,0,0))
    bpy.context.object.name="Steering wheel"; bpy.context.object.data.materials.append(black)
    cube("Centre console",(0,-1.00,1.02),(.27,.30,.31),cabin,.04)
    cube("Gear lever",(0,-1.02,1.20),(.055,.055,.18),black,.02)
    # Neutral studio floor and camera/lighting
    floor=material("Studio floor","#D8DDE0",0,.85)
    cube("Studio floor",(0,0,-.11),(200,200,.10),floor,0)
    bpy.ops.object.camera_add(location=(6.6,-7.4,4.3)); cam=bpy.context.object
    cam.rotation_euler=(Vector((0,0,.95))-cam.location).to_track_quat("-Z","Y").to_euler()
    cam.data.lens=55; bpy.context.scene.camera=cam
    for loc,power,size in [((4,-4,7),1900,5),((-5,-1,5),1450,4),((0,5,6),1750,4)]:
        bpy.ops.object.light_add(type="AREA",location=loc); l=bpy.context.object
        l.data.energy=power; l.data.shape="DISK"; l.data.size=size
        l.rotation_euler=(Vector((0,0,.8))-l.location).to_track_quat("-Z","Y").to_euler()
    sc=bpy.context.scene; sc.render.engine="BLENDER_EEVEE_NEXT"
    sc.eevee.taa_render_samples=32; sc.render.resolution_x=1200; sc.render.resolution_y=900
    sc.render.resolution_percentage=100; sc.view_settings.view_transform="Standard"
    sc.view_settings.look="AgX - Medium High Contrast"
    slug="fiat-doblo-van-2026"
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(a.out,slug+".blend"))
    sc.render.image_settings.file_format="PNG"; sc.render.filepath=os.path.join(a.out,slug+"-preview.png")
    bpy.ops.render.render(write_still=True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(a.out,slug+".glb"),export_format="GLB",export_apply=True)
    info={"name":"Fiat Doblò Van 2026","slug":slug,"generator":"procedural-van-v1","target_dimensions_m":[1.921,4.403,1.796],"mesh_objects":sum(o.type=="MESH" for o in bpy.data.objects),"note":"Procedural approximation for game prototyping; not OEM CAD or photogrammetry."}
    with open(os.path.join(a.out,"generation.json"),"w") as f: json.dump(info,f,indent=2)
    print(json.dumps(info,indent=2))
if __name__=="__main__": main()
