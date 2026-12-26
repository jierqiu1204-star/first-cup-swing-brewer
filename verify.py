"""Offline Blender 5.3 audit. Reads the named file, never saves a Blender document."""
from pathlib import Path
import math, hashlib, sys, collections, platform
import bpy, bmesh
import numpy as np
from mathutils.bvhtree import BVHTree

HERE=Path(__file__).resolve().parent
PI=math.pi
DOM='GT_23274.blend'

def require(condition,tag):
    if not condition:
        raise ValueError('FAIL: '+str(tag))

def emit(*args):
    print('CHECK',*args,flush=True)

def near(actual,expected,tol,label):
    dist=float(np.max(np.abs(np.asarray(actual,dtype=float)-np.asarray(expected,dtype=float))))
    require(math.isfinite(dist) and dist<=tol,f'{label}  measured={actual}  expected={expected}  tolerance={tol}')
    return dist

def hashof(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def obj(n):
    return bpy.context.scene.objects[n]

def centre(n):
    return np.array(obj(n).matrix_world.translation,dtype=np.float64)

def transformed(vertices,o):
    m=np.array(o.matrix_world,dtype=np.float64)
    return vertices@m[:3,:3].T + m[:3,3]

def coords(me):
    a=np.empty((len(me.vertices),3),np.float32)
    me.vertices.foreach_get('co',a.ravel())
    return a.astype(np.float64)

def evaluated(n):
    ev=obj(n).evaluated_get(bpy.context.evaluated_depsgraph_get())
    return transformed(coords(ev.data),ev)

def bounds(x):
    return np.array([x.min(axis=0),x.max(axis=0)])

def descendants(o):
    return {o.name}|{x.name for x in o.children_recursive}

def pose(a=0.,s=0.,lid=0.,cut=False):
    c=obj('Control');q=obj('Inspection')
    for k,v in [('setting',a),('serve',s),('lid',lid)]:
        c[k]=float(v)
    c.update_tag()
    if bool(q['section'])!=bool(cut):
        q['section']=bool(cut);q.update_tag()
    bpy.context.view_layer.update()

def check_asset(path):
    require(bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)=={'FINISHED'},'cannot open')
    scene=bpy.context.scene
    require(not bpy.data.libraries,'linked library')
    require(not list(bpy.utils.blend_paths(absolute=True,packed=False,local=False)),'external paths')
    require(not any(t.use_module for t in bpy.data.texts),'automatic text module')
    require(not bpy.data.actions and not bpy.data.armatures,'unexpected animation or skeleton')
    require(scene.unit_settings.system=='METRIC' and scene.unit_settings.length_unit=='MILLIMETERS','unit system')
    near(scene.unit_settings.scale_length,.001,1e-8,'one unit in metres')
    require(scene.render.engine=='CYCLES' and scene.camera.name.startswith('01'),'default camera')
    require(all(x in scene.objects for x in ('Control','Inspection','Swivel','Pin','Bearing','Basket','Basket axis','Tip','Carafe','Rim','Heater','Outlet','Plunger','Follower','Receiver','Spring','Cistern','Lid')),'component missing')
    require(all(not scene.objects[n].hide_render for n in ('Basket','Bearing','Carafe','Follower','Receiver','Outlet','Heater')),'hidden mechanism')
    for prop,top in [('setting',90.),('serve',260.),('lid',100.)]:
        d=obj('Control').id_properties_ui(prop).as_dict()
        near((d['min'],d['max']),(0.,top),.001,'limits '+prop)
    require(not obj('Inspection')['section'],'close section before testing')
    mods=collections.Counter(m.type for o in scene.objects for m in o.modifiers)
    drivers=[f for o in scene.objects if o.animation_data for f in o.animation_data.drivers]
    require(mods['ARRAY']>=6 and mods['BEVEL']>=30 and mods['BOOLEAN']>=20 and mods['SOLIDIFY']>=2,'native modifiers')
    require(all(f.driver.is_valid and f.driver.is_simple_expression for f in drivers),'invalid or unsafe driver')
    require(len([o for o in scene.objects if o.type=='CAMERA'])==5,'five cameras')
    require(len(bpy.data.materials)>=20 and all(m.node_tree for m in bpy.data.materials),'material trees')
    for m in bpy.data.materials:
        outputs=[n for n in m.node_tree.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output]
        require(any(n.inputs['Surface'].is_linked for n in outputs),m.name+' shader output disconnected')
    require(len(bpy.data.scenes)==1 and len(scene.collection.children)==14,'scene groups')
    require(not any(m.type=='NODES' for o in scene.objects for m in o.modifiers),'unexpected nodes modifier')
    require(not any(im.source!='GENERATED' and im.type!='RENDER_RESULT' for im in bpy.data.images),'unexpected raster resource')
    require(not any(o.type in {'FONT','VOLUME','ARMATURE'} for o in scene.objects),'unexpected dependency')
    require(all(not g.hide_render for g in scene.collection.children),'invisible collection')
    require(all(getattr(m,'object',True) is not None for o in scene.objects for m in o.modifiers if m.type=='BOOLEAN'),'missing Boolean operand')
    return scene,mods,drivers

class Body:
    """Evaluated mesh in local space, plus a cached world-space triangle tree."""
    def __init__(self,o,dg):
        self.name=o.name
        ev=o.evaluated_get(dg)
        me=ev.to_mesh()
        require(me is not None and len(me.vertices)>0,o.name+' evaluated mesh empty')
        self.local=coords(me)
        lt=me.loop_triangles
        self.tri=np.empty((len(lt),3),np.int32)
        lt.foreach_get('vertices',self.tri.ravel())
        ev.to_mesh_clear()
        self.update()
    def update(self):
        self.v=transformed(self.local,obj(self.name))
        self.bb=bounds(self.v)
        self._tree=None
    def tree(self):
        if self._tree is None:
            self._tree=BVHTree.FromPolygons(self.v.tolist(),self.tri.tolist(),all_triangles=True)
        return self._tree

class Collision:
    def __init__(self,n):
        scene=bpy.context.scene
        dg=bpy.context.evaluated_depsgraph_get()
        movers=descendants(obj(n))
        self.moving=[];self.fixed=[]
        self.tests=0;self.total=0;self.history=[]
        for o in sorted(scene.objects,key=lambda x:x.name):
            if o.type not in ('MESH','CURVE') or o.hide_render:continue
            if any(c.name[:2]in('12','13','14')for c in o.users_collection):continue
            (self.moving if o.name in movers else self.fixed).append(Body(o,dg))
        self.followers=[o for o in self.fixed if o.name in descendants(obj('Plunger')) or o.name=='Spring']
        self.bb=np.stack([o.bb for o in self.fixed])
    def evaluate(self,tag,allowed):
        hits=[];contacts=[]
        if self.followers:
            for o in self.followers:o.update()
            self.bb=np.stack([o.bb for o in self.fixed])
        for body in self.moving:
            body.update();self.total+=len(self.fixed)
            lo,hi=body.bb
            indexes=np.flatnonzero(((self.bb[:,1]>=lo-1e-5)&(self.bb[:,0]<=hi+1e-5)).all(axis=1))
            for i in indexes:
                other=self.fixed[i]
                self.tests+=1
                if body.tree().overlap(other.tree()):
                    names=(body.name,other.name)
                    if names in allowed:contacts.append(names)
                    else:hits.append(names)
        self.history.append((tag,hits,contacts))
        return hits

def geometry(a,serve=0.):
    """Measurements use actual evaluated surfaces, not just helper transforms."""
    phi=math.radians(a)
    exp=np.array([130.*math.cos(phi)-130.,-130.*math.sin(phi)])
    pin=centre('Pin');br=centre('Swivel')
    near(pin[:2],[-130.,0.],.1,'pin XY')
    near(br[:2],pin[:2],.1,'pivot and spindle')
    bkt=bounds(evaluated('Basket'))
    nozzle=bounds(evaluated('Outlet'))
    jar=bounds(evaluated('Carafe'))
    base=(bkt[0,:2]+bkt[1,:2])/2
    out=(nozzle[0,:2]+nozzle[1,:2])/2
    # The asymmetric pouring lip makes the jar bounding box unsuitable as a centre.
    shell=evaluated('Carafe')
    middle=shell[np.abs(shell[:,2]-101.1)<.08,:2]
    require(len(middle)>100,'glass reference circle')
    rim=middle.mean(axis=0)
    xy_error=float(np.linalg.norm(base-exp))
    require(xy_error<=.1,'basket centre XY')
    near(centre('Basket axis')[:2],base,.1,'axis marker')
    near(centre('Tip'),[*exp,242],.1,'lower marker')
    near(centre('Rim'),[0,-serve,207],.1,'rim marker')
    near(out,(0.,0.),.1,'nozzle XY')
    near(rim,(0.,-serve),.1,'glass XY')
    r=float(np.linalg.norm(base-pin[:2]));near(r,130.,.1,'radius')
    gaps=(float(bkt[0,2]-jar[1,2]),float(nozzle[0,2]-bkt[1,2]))
    near((bkt[0,2],bkt[1,2],jar[1,2],nozzle[0,2]),(242.,302.,207.,316.),.05,'surface heights')
    near(gaps,(35.,14.),.05,'body gaps')
    distance=float(np.linalg.norm(base-rim))
    low=bounds(evaluated('Follower'))[0,2]
    lift=float(low-227)
    model=max(0.,min(5.,(33.-distance)*5./11.))
    near(lift,model,.03,'follower travel')
    near(centre('Plunger')[2],low,.03,'follower underside')
    near(float(obj('Spring').scale.z),1.-model/10.54,.002,'return spring')
    cap=bounds(evaluated('Receiver'))
    near(cap[1,2],232.,.02,'carafe cam height')
    near(cap.mean(axis=0)[:2],rim,.03,'carafe cam XY')
    near(bounds(evaluated('Poppet | seal'))[0,2],247.+lift,.03,'valve opening')
    return (a,*base,r,*gaps,low,lift,xy_error)

def product_geometry():
    dg=bpy.context.evaluated_depsgraph_get()
    n=tris=verts=0
    for o in bpy.context.scene.objects:
        if o.type!='MESH' or o.hide_render or any(g.name.startswith(('12','13','14'))for g in o.users_collection):continue
        ev=o.evaluated_get(dg);me=ev.data
        require(len(me.vertices)>2 and len(me.polygons)>2,o.name+' has empty geometry')
        require(len(me.materials)>0 and all(m is not None for m in me.materials),o.name+' materials')
        ds=bmesh.new()
        try:
            ds.from_mesh(me)
            require(all(ed.is_manifold for ed in ds.edges),o.name+' nonmanifold edge')
            require(ds.calc_volume(signed=True)>1e-7,o.name+' face winding or volume')
        finally:
            ds.free()
        n+=1;verts+=len(me.vertices);tris+=len(me.loop_triangles)
    require(n>=190 and tris>=190000,'product detail')
    return n,verts,tris

def feature_tests():
    """Check the bore and radial array on evaluated geometry; actual empty space is required."""
    jets=Body(obj('Outlet'),bpy.context.evaluated_depsgraph_get()).tree()
    paths=[(0,0)]+[(r*math.cos(2*PI*j/n+off),r*math.sin(2*PI*j/n+off)) for r,n,off in ((14.75,8,PI/8),(32.55,16,PI/16))for j in range(n)]
    for x,y in paths:
        require(jets.ray_cast((x,y,310.),(0.,0.,1.),14.)[0] is None,'blocked spray port')
        require(jets.ray_cast((x+2.25,y,310.),(0.,0.,1.),14.)[0] is not None,'spray wall missing')
    for name in ('Weave | warp','Weave | weft'):
        mo=next(m for m in obj(name).modifiers if m.type=='ARRAY')
        require(mo.count==144 and mo.use_object_offset,'wire repetition')
    radial=np.linalg.norm((evaluated('Bearing')-centre('Pin'))[:,:2],axis=1).min()
    spindle=np.linalg.norm((evaluated('Pin')-centre('Pin'))[:,:2],axis=1).max()
    lower=radial*math.cos(PI/96.)-spindle
    require(lower>.20,'bearing clearance')
    require(len([o for o in bpy.context.scene.objects if o.name.startswith('Filter | rib ')])==18,'support ribs')
    liner=evaluated('Carafe')
    crosses=liner[abs(liner[:,2]-101.1)<.005,:2]
    r2=np.linalg.norm(crosses,axis=1)
    near(r2.max()-r2.min(),3.48,.02,'glass wall section')
    return float(lower)

def negative_test():
    carrier=obj('Swivel');home=carrier.location.copy()
    carrier.location.x+=2.0
    bpy.context.view_layer.update()
    try:
        geometry(0.)
    except ValueError as exc:
        require('pivot and spindle' in str(exc) or 'basket centre' in str(exc),'unrelated failure')
    else:
        raise AssertionError('2 mm pivot offset was not detected')
    finally:
        carrier.location=home;bpy.context.view_layer.update()
    geometry(0.)

def check_zero_controls(a):
    near((obj('Control')['setting'],obj('Control')['serve'],obj('Control')['lid']),(a,0.,0.),.001,'saved settings')
    require(not obj('Inspection')['section'],'section disabled')

def grade(path):
    before=hashof(path)
    check_asset(path)
    check_zero_controls(90.)
    geometry(90.)
    product_geometry()
    pose();geometry(0.);feature_tests();passages()
    collision_pass('arm','Swivel',range(0,91,5),{('Follower','Receiver')},False)
    pose(90.);geometry(90.)
    require(before==hashof(path),'source modified')
    emit('ANSWER PASS | 90 deg saved, 19 positions and reset rechecked | file unchanged')

def passages():
    dg=bpy.context.evaluated_depsgraph_get()
    cup=Body(obj('Filter | basal cup'),dg).tree()
    for radius,count in ((13,30),(16.8,36),(20.3,42)):
        for j in range(count):
            for gap in (0,1):
                t=(j+gap*.5)*2*PI/count+.035
                start=(radius*math.cos(t),radius*math.sin(t),248.)
                free=cup.ray_cast(start,(0,0,1.),6.)[0] is None
                require(free==(gap==0),'filter hole or web missing')
    grommet=Body(obj('Spray | annular grommets'),dg).tree()
    for r,n,offset in ((0.,1,0.),(14.75,8,PI/8),(32.55,16,PI/16)):
        for j in range(n):
            x,y=r*math.cos(2*PI*j/n+offset),r*math.sin(2*PI*j/n+offset)
            require(grommet.ray_cast((x,y,314.),(0,0,1.),6.)[0] is None,'blocked grommet')
    stem=Body(obj('Follower'),dg).tree()
    z=centre('Plunger')[2]+17.32
    for direction in ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0)):
        require(stem.ray_cast((0.,0.,z),direction,7.)[0] is None,'closed side port')
        require(stem.ray_cast((0.,0.,z-2),direction,7.)[0] is not None,'missing shaft')
    wall=Body(obj('Cistern | 2.4 mm wall'),dg).tree()
    require(wall.ray_cast((-31,124,331),(0,1,0),22.)[0] is None,'tank outlet')
    require(wall.ray_cast((-20,124,331),(0,1,0),22.)[0] is not None,'tank wall')

def access_at_90():
    scene=bpy.context.scene
    dg=bpy.context.evaluated_depsgraph_get()
    centre_xy=centre('Basket axis')[:2]
    rays=[(0.,0.)]+[(r*math.cos(2*PI*j/32),r*math.sin(2*PI*j/32))for r in (25.,45.,65.)for j in range(32)]
    for xy in rays:
        point=(*list(centre_xy+xy),302.1)
        result=scene.ray_cast(dg,point,(0.,0.,1.),distance=183.)
        require(not result[0],'blocked fill position: '+str(result[4]))
    return len(rays)

def surface_guards(kind,a,s):
    # The three designed bearings are not merely exempted. Check their seats and cam envelope.
    if kind=='pot':
        z_glass=bounds(evaluated('Carafe'))[0,2]
        z_hot=bounds(evaluated('Heater'))[1,2]
        near(z_glass-z_hot,0.,.01,'carafe and plate planes')
    if kind=='lid':
        z_seal=bounds(evaluated('Lid | water seal'))[0,2]
        z_ring=bounds(evaluated('Cistern | O ring'))[1,2]
        require(z_seal>=z_ring-.003,'tank seal interference')
        return
    cam=evaluated('Receiver')
    r_cam=np.linalg.norm(cam[:,:2]-[0.,-s],axis=1)
    near(r_cam.max(),24.,.01,'cam radius')
    require(np.all(cam[:,2]<=np.clip(227.+(24.-r_cam)*5./11.,227.,232.)+.003),'cam envelope')
    foot=evaluated('Follower')
    axis=centre('Basket axis')[:2]
    radius=np.linalg.norm(foot[:,:2]-axis,axis=1).max()
    near(radius,9.,.003,'follower radius')
    nearest=max(0.,float(np.linalg.norm(axis-[0.,-s]))-radius)
    envelope=227.+min(5.,max(0.,(24.-nearest)*5./11.))
    require(foot[:,2].min()>=envelope-.003,'cam penetration')

def check_section():
    names=['Outlet','Basket','Carafe','Receiver','Follower','Filter | basal cup']
    full={n:bounds(evaluated(n)) for n in names}
    pose(cut=True)
    for n in names:
        part=bounds(evaluated(n))
        near(part[0,1],-.37,.025,n+' cut surface')
        near(part[1,1],full[n][1,1],.05,n+' back surface')
        require(len(evaluated(n))>3 and len(set(p.material_index for p in obj(n).evaluated_get(bpy.context.evaluated_depsgraph_get()).data.polygons))>=2,n+' section color')
    require(obj('Weave | warp').hide_render,'section visibility')
    pose()
    for n in names:near(bounds(evaluated(n)),full[n],.001,n+' cut reset')
    require(not obj('Weave | warp').hide_render,'filter reset')
    emit('SECTION PASS | 6 cut surfaces and reset | y=-0.37 mm')

def collision_pass(kind,root,positions,allowed,table):
    pose()
    scan=Collision(root)
    rows=[]
    for current in positions:
        a=current if kind=='arm' else 0.
        s=current if kind=='pot' else 0.
        lid=current if kind=='lid' else 0.
        pose(a,s,lid)
        row=geometry(a,s)
        if kind=='lid':
            near(float(obj('Lid').rotation_euler.x),-math.radians(lid),.0001,'lid angle')
        if kind=='arm' and current==90:
            rays=access_at_90()
            emit('ACCESS PASS |',rays,'clear vertical rays | radius 65 mm')
        surface_guards(kind,a,s)
        bad=scan.evaluate(current,allowed)
        require(not bad,f'{root} at {current}: {bad}')
        rows.append(row)
    pose()
    reset=geometry(0.)
    near(reset,rows[0],.001,'reset')
    if kind=='arm':
        if table:
            print('ROW phase,deg,x_mm,y_mm,r_mm,lower_mm,upper_mm,follower_mm,lift_mm,xy_error_mm,result',flush=True)
            for row in [i for i in rows if i[0]%5==0]+[reset]:
                label='reset' if row is reset else ('home' if row[0]==0 else 'sweep')
                print('ROW '+label+','+','.join([str(int(row[0]))]+[f'{v:.6f}' for v in row[1:]])+',PASS',flush=True)
        emit('AXIS PASS | 19 positions (step 5 deg) + reset | largest XY error %.6f mm'%(max(i[-1] for i in rows)))
        for x in (0,45,90):
            r=next(t for t in rows if t[0]==x)
            emit('deg %2d | XY %9.4f %9.4f | R %.4f | dz %.4f %.4f | lift %.4f mm'%(x,*r[1:6],r[7]))
    emit('SWEEP PASS |',root,'| poses',len(rows),'| moving',len(scan.moving),'fixed',len(scan.fixed),
         '| candidates',scan.total,'BVH',scan.tests,'| unexpected hits 0')
    return rows

def audit(path,table=False):
    before=hashof(path)
    sc,mods,drivers=check_asset(path)
    check_zero_controls(0.)
    geometry(0.)
    emit('Blender',bpy.app.version_string,'| Python',platform.python_version(),'|',platform.system(),platform.machine())
    emit('SHA256',before)
    emit('OPEN PASS | libraries 0 | external files 0 | automatic modules 0')
    constraints=[c for o in sc.objects for c in o.constraints]
    require(sum(c.type=='LIMIT_ROTATION' for c in constraints)>=2,'joint limit')
    emit('DATA | objects',len(sc.objects),'collections',len(sc.collection.children),'materials',len(bpy.data.materials),'drivers',len(drivers),'constraints',len(constraints))
    emit('RESOURCES PASS | scenes 1 | linked shader outputs',len(bpy.data.materials),'| external images 0')
    emit('MODS |',' '.join(f'{n}={mods[n]}'for n in sorted(mods)))
    meshes,v,t=product_geometry()
    emit('GEOMETRY PASS | closed product meshes',meshes,'| vertices',v,'| triangles',t)
    lower=feature_tests()
    passages()
    emit('DETAIL PASS | spray 25 | filter 108 | side ports 4 | glass wall 3.48 mm | pin gap >= %.3f mm'%lower)
    negative_test()
    emit('NEGATIVE PASS | 2 mm offset rejected, original restored')
    check_section()
    arm=sorted(set(range(91))|{9.69,9.71,10.5,11.5,12.5,13.5,14.5,14.58,14.60})
    pot=sorted(set(range(0,261,5))|set(range(20,36)))
    lid=sorted(set(range(0,101,5))|set(range(1,11))|{54})
    collision_pass('arm','Swivel',arm,{('Follower','Receiver')},table)
    collision_pass('pot','Carriage',pot,{('Carafe','Heater'),('Receiver','Follower')},False)
    collision_pass('lid','Lid',lid,{('Lid | water seal','Cistern | O ring')},False)
    for a,s,l in [(5,10,30),(11.3,26,42),(25,56,90),(50.5,140,40),(90,260,100)]:
        pose(a,s,l);geometry(a,s)
    pose()
    check_zero_controls(0.)
    geometry(0.)
    require(hashof(path)==before,'changed input file')
    emit('PASS | controls restored | source file unchanged')

def main():
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    if len(args)==2 and args[0]=='grade':
        answer=Path(args[1]).resolve()
        require(answer.is_file() and answer.suffix.lower()=='.blend','answer path')
        grade(answer)
        return
    require(args in ([],['table']),'usage: -- [table]  or  -- grade answer.blend')
    audit(HERE/DOM,bool(args))

if __name__=='__main__':
    main()
