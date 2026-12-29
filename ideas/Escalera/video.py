import bpy as b
from pathlib import Path
s=b.context.scene
s.render.resolution_x=832;s.render.resolution_y=468
s.render.threads_mode='FIXED';s.render.threads=16
s.cycles.samples=4;s.cycles.use_denoising=True;s.cycles.max_bounces=3
s.render.use_persistent_data=True
s.render.filepath=str(Path(b.data.filepath).parent/'EscaleraFrames'/'gt_')
dest=Path(s.render.filepath).parent
dest.mkdir(parents=True,exist_ok=True)
if list(dest.glob('gt_*.png')):raise FileExistsError(dest)
s.render.use_overwrite=False
b.ops.render.render(animation=True)
