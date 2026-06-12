import trimesh
import numpy as np

mesh = trimesh.creation.icosphere(subdivisions=2)
# Assign random face colors
mesh.visual.face_colors = np.random.randint(0, 255, (len(mesh.faces), 4))

points, face_indices = trimesh.sample.sample_surface(mesh, 10)
colors = mesh.visual.face_colors[face_indices]
print("Surface colors shape:", colors.shape)

vol_points = trimesh.sample.volume_mesh(mesh, 5)
if len(vol_points) > 0:
    closest, distances, face_id = mesh.nearest.on_surface(vol_points)
    vol_colors = mesh.visual.face_colors[face_id]
    print("Volume colors shape:", vol_colors.shape)
