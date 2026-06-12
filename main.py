import argparse
import numpy as np
import trimesh
import os

def sample_points_from_mesh(mesh_path, num_points=100000, surface_ratio=0.8):
    print(f"Loading mesh: {mesh_path}")
    try:
        scene = trimesh.load(mesh_path, force='mesh')
        
        # In case the file has multiple meshes, trimesh might load it as a scene
        if isinstance(scene, trimesh.Scene):
            print("Loaded a scene, combining meshes...")
            # Combine all meshes into one
            mesh = trimesh.util.concatenate(
                [geom for geom in scene.geometry.values() if isinstance(geom, trimesh.Trimesh)]
            )
        elif isinstance(scene, trimesh.Trimesh):
            mesh = scene
        else:
            raise ValueError(f"Unsupported geometry type: {type(scene)}")
            
        print(f"Mesh has {len(mesh.vertices)} vertices and {len(mesh.faces)} faces.")
        
        # Center the mesh
        mesh.apply_translation(-mesh.centroid)
        
        # Scale mesh to fit within a unit sphere (radius 1)
        max_distance = np.max(np.linalg.norm(mesh.vertices, axis=1))
        if max_distance > 0:
            mesh.apply_scale(1.0 / max_distance)
            
        num_surface = int(num_points * surface_ratio)
        num_volume = num_points - num_surface
        
        points_list = []
        if num_surface > 0:
            print(f"Sampling {num_surface} points from the surface...")
            surface_points, _ = trimesh.sample.sample_surface(mesh, num_surface)
            points_list.append(surface_points)
            
        if num_volume > 0:
            print(f"Sampling {num_volume} points from the volume...")
            volume_points_list = []
            collected = 0
            while collected < num_volume:
                pts = trimesh.sample.volume_mesh(mesh, num_volume - collected + 100)
                if len(pts) > 0:
                    volume_points_list.append(pts)
                    collected += len(pts)
                else:
                    # Fallback if volume sampling fails to find inside points
                    print("Warning: Volume sampling yielded 0 points, adding points at centroid.")
                    volume_points_list.append(np.array([mesh.centroid] * (num_volume - collected)))
                    collected = num_volume
            
            volume_points = np.vstack(volume_points_list)[:num_volume]
            points_list.append(volume_points)
            
        points = np.vstack(points_list).astype(np.float32)
        np.random.shuffle(points)
        return points
        
    except Exception as e:
        print(f"Error processing mesh: {e}")
        return None

def main():
    parser = argparse.ArgumentParser(description="Convert 3D Model to Binary Point Cloud")
    parser.add_argument("--input", type=str, help="Path to input .glb/.obj file", default="")
    parser.add_argument("--output", type=str, help="Path to output .bin file", default="output.bin")
    parser.add_argument("--num_points", type=int, default=100000, help="Number of points to sample")
    parser.add_argument("--surface_ratio", type=float, default=0.8, help="Ratio of points on the surface vs volume (e.g. 0.8)")
    
    args = parser.parse_args()
    
    if not args.input:
        print("No input provided. Generating a dummy sphere for testing...")
        mesh = trimesh.creation.icosphere(subdivisions=4, radius=1.0)
        num_surface = int(args.num_points * args.surface_ratio)
        num_volume = args.num_points - num_surface
        
        points_list = []
        if num_surface > 0:
            surface_points, _ = trimesh.sample.sample_surface(mesh, num_surface)
            points_list.append(surface_points)
            
        if num_volume > 0:
            volume_points_list = []
            collected = 0
            while collected < num_volume:
                pts = trimesh.sample.volume_mesh(mesh, num_volume - collected + 100)
                if len(pts) > 0:
                    volume_points_list.append(pts)
                    collected += len(pts)
            volume_points = np.vstack(volume_points_list)[:num_volume]
            points_list.append(volume_points)
            
        points = np.vstack(points_list).astype(np.float32)
        np.random.shuffle(points)
    else:
        if not os.path.exists(args.input):
            print(f"Error: Input file {args.input} does not exist.")
            return
            
        points = sample_points_from_mesh(args.input, args.num_points, args.surface_ratio)
        
    if points is not None:
        print(f"Saving {len(points)} points to {args.output}...")
        # Write flat binary floats
        with open(args.output, 'wb') as f:
            f.write(points.tobytes())
            
        file_size_kb = os.path.getsize(args.output) / 1024
        print(f"Successfully generated {args.output} (Size: {file_size_kb:.2f} KB)")
        
        # Also print bounding box min/max for debugging
        print(f"Point cloud bounding box: Min {points.min(axis=0)}, Max {points.max(axis=0)}")

if __name__ == "__main__":
    main()
