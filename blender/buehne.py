"""Licht, Kamera und Cycles-Einstellungen fuer die Standbilder."""
import bpy, math
from mathutils import Vector
def szene(sc,cam,ziel,mm,w,h,samples=48,himmel=(.62,.82,.95),sonne=3.2,farbe=(1,.93,.8),winkel=(50,8,35),hell=.9,transparent=False):
    sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=samples; sc.cycles.use_denoising=True; sc.cycles.max_bounces=5
    sc.render.resolution_x=w; sc.render.resolution_y=h; sc.render.film_transparent=transparent
    sc.view_settings.view_transform='Standard'; sc.view_settings.look='None'
    wo=bpy.data.worlds.new('w'); sc.world=wo; wo.use_nodes=True; bg=wo.node_tree.nodes['Background']; bg.inputs[0].default_value=(*himmel,1); bg.inputs[1].default_value=hell
    l=bpy.data.lights.new('s','SUN'); l.energy=sonne; l.color=farbe; l.angle=.12; o=bpy.data.objects.new('s',l); o.rotation_euler=[math.radians(a) for a in winkel]; sc.collection.objects.link(o)
    c=bpy.data.cameras.new('c'); c.lens=mm; k=bpy.data.objects.new('c',c); k.location=cam; k.rotation_euler=(Vector(ziel)-Vector(cam)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(k); sc.camera=k
