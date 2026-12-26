"""Puente opcional a Bullet. Blender corre aislado y no renderiza."""
from pathlib import Path
import os, json, subprocess, sys, struct, math

def simulate(shader,meta,start,frames):
    exe=Path(os.getenv('GT_BLENDER',r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'))
    if not exe.is_file():
        raise ValueError('Definí GT_BLENDER con la ruta a blender.exe')
    job=shader.with_suffix('.json')
    job.write_text(json.dumps(dict(meta['physics'],start=start,frames=frames,fps=meta['fps'])))
    dst=Path(str(shader)+'.poses')
    subprocess.run([exe,'--background','--factory-startup','--disable-autoexec','--python-exit-code','1',
                    '--python',Path(__file__).resolve(),'--',job,dst],check=True)
    return dst

def bake(job,dst):
    import bpy
    from mathutils import Euler,Matrix
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.gravity=(0,-job['gravity'],0)
    scene.render.fps=job['fps']
    scene.render.fps_base=1
    scene.frame_end=max(2,job['start']+job['frames'])
    def add(kind,size,pos,rot,mass,friction,bounce):
        correction=Matrix.Identity(3)
        if kind=='esfera':
            bpy.ops.mesh.primitive_uv_sphere_add(radius=size[0])
            shape='SPHERE'
        elif kind in ('cilindro','capsula'):
            correction=Matrix.Rotation(-math.pi/2,3,'X')
            shape='CYLINDER' if kind=='cilindro' else 'CAPSULE'
            bpy.ops.mesh.primitive_cylinder_add(radius=size[0],depth=size[1]+(2*size[0] if kind=='capsula' else 0))
        else:
            bpy.ops.mesh.primitive_cube_add(size=1)
            bpy.context.object.scale=size
            bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
            shape='BOX'
        ob=bpy.context.object
        ob.location=pos
        ob.rotation_mode='QUATERNION'
        ob.rotation_quaternion=(Euler([math.radians(v) for v in rot],'XYZ').to_matrix()@correction).to_quaternion()
        bpy.ops.rigidbody.object_add()
        body=ob.rigid_body
        body.type='ACTIVE' if mass else 'PASSIVE'
        if mass:body.mass=mass
        body.collision_shape=shape
        body.use_margin=True
        body.collision_margin=.001
        body.friction=friction
        body.restitution=bounce
        return ob,correction.transposed()
    if job['edge'] is not None:
        add('caja',[2000,1,2000],[0,-.5,job['edge']+1000],[0]*3,0,job['friction'],job['bounce'])
    bodies=[add(**spec) for spec in job['bodies']]
    world=scene.rigidbody_world
    world.substeps_per_frame=job['steps']
    world.solver_iterations=25
    world.point_cache.frame_start=1
    world.point_cache.frame_end=scene.frame_end
    with open(dst,'wb') as out:
        out.write(struct.pack('<I',len(bodies)))
        for frame in range(job['start']+job['frames']):
            scene.frame_set(frame+1)
            if frame<job['start']:continue
            for ob,inv in bodies:
                m=ob.matrix_world
                r=m.to_3x3()@inv
                values=[*m.translation,*r.col[0],*r.col[1],*r.col[2]]
                if not all(map(math.isfinite,values)):raise ValueError('Simulación inestable')
                out.write(struct.pack('<12f',*values))

if __name__=='__main__':
    bake(json.loads(Path(sys.argv[-2]).read_text()),sys.argv[-1])
