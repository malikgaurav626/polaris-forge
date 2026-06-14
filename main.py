import argparse
import numpy as np
import trimesh
import os
import builtins

PINK = '\033[38;2;255;51;102m'
TEAL = '\033[38;2;0;255;204m'
DIM_TEAL = '\033[38;2;0;100;100m'
NC = '\033[0m'

_original_print = builtins.print
def retro_print(*args, **kwargs):
    text = " ".join(str(a) for a in args)
    if "Error" in text or "FAILURE" in text:
        _original_print(f"{PINK}» {text}{NC}", **kwargs)
    elif "Successfully" in text or "Saving" in text or "Found" in text:
        _original_print(f"{TEAL}» {text}{NC}", **kwargs)
    else:
        _original_print(f"{DIM_TEAL}  {text}{NC}", **kwargs)
builtins.print = retro_print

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
        
        # Convert texture to vertex/face colors if needed
        if hasattr(mesh.visual, 'to_color'):
            print("Converting textures to colors...")
            mesh.visual = mesh.visual.to_color()
            
        # Center the mesh
        mesh.apply_translation(-mesh.centroid)
        
        # Scale mesh to fit within a unit sphere (radius 1)
        max_distance = np.max(np.linalg.norm(mesh.vertices, axis=1))
        if max_distance > 0:
            mesh.apply_scale(1.0 / max_distance)
            
        num_surface = int(num_points * surface_ratio)
        num_volume = num_points - num_surface
        
        points_list = []
        colors_list = []
        
        # Helper to safely get face colors
        def get_face_colors(indices):
            # face_colors shape (F, 4)
            # return RGB [0, 1]
            try:
                rgba = mesh.visual.face_colors[indices]
                return (rgba[:, :3] / 255.0).astype(np.float32)
            except:
                # Fallback to white if no colors
                return np.ones((len(indices), 3), dtype=np.float32)

        if num_surface > 0:
            print(f"Sampling {num_surface} points from the surface...")
            surface_points, face_idx = trimesh.sample.sample_surface(mesh, num_surface)
            points_list.append(surface_points)
            colors_list.append(get_face_colors(face_idx))
            
        if num_volume > 0:
            print(f"Sampling {num_volume} points from the volume (Fast Method)...")
            if num_surface > 0:
                # Fast volume sampling: scale random surface points towards the centroid
                # Using cube root of a uniform distribution ensures uniform volume density for sphere-like objects
                random_indices = np.random.choice(len(surface_points), num_volume)
                vol_pts = surface_points[random_indices].copy()
                
                scale_factors = np.cbrt(np.random.uniform(0.001, 0.99, (num_volume, 1)))
                vol_pts = mesh.centroid + (vol_pts - mesh.centroid) * scale_factors
                
                points_list.append(vol_pts)
                
                # The volume points inherit the color of the surface point they were scaled from
                print("Mapping volume points to surface colors...")
                vol_colors = colors_list[0][random_indices].copy()
                vol_colors *= 0.5 # Darken for depth
                colors_list.append(vol_colors)
            else:
                # Fallback if no surface points
                points_list.append(np.array([mesh.centroid] * num_volume))
                colors_list.append(np.ones((num_volume, 3), dtype=np.float32) * 0.5)
            
        points = np.vstack(points_list).astype(np.float32)
        colors = np.vstack(colors_list).astype(np.float32)
        
        # Combine into [x, y, z, r, g, b]
        combined = np.hstack((points, colors))
        
        # We no longer shuffle, so surface points (first 80%) and volume points (last 20%) remain split!
        # np.random.shuffle(combined)
        return combined
        
    except Exception as e:
        print(f"Error processing mesh: {e}")
        return None

def main():
    parser = argparse.ArgumentParser(description="Convert 3D Model to Binary Point Cloud")
    parser.add_argument("--input", type=str, help="Path to input .glb/.obj file or directory", default="")
    parser.add_argument("--output", type=str, help="Path to output .bin file or directory", default="")
    parser.add_argument("--num_points", type=int, default=50000, help="Number of points to sample")
    parser.add_argument("--surface_ratio", type=float, default=1.0, help="Ratio of points on the surface vs volume (e.g. 0.8)")
    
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
        # np.random.shuffle(points)
        
        out_file = args.output if args.output else "output.bin"
        print(f"Saving {len(points)} points to {out_file}...")
        with open(out_file, 'wb') as f:
            f.write(points.tobytes())
        print(f"Successfully generated {out_file} (Size: {os.path.getsize(out_file) / 1024:.2f} KB)")
        
    elif os.path.isdir(args.input):
        import glob
        out_dir = args.output if args.output else os.path.join(args.input, "output_bins")
        
        # If user provided the exact same directory for input and output, force a subfolder
        if os.path.abspath(out_dir) == os.path.abspath(args.input):
            out_dir = os.path.join(args.input, "output_bins")
            
        os.makedirs(out_dir, exist_ok=True)
        
        files = []
        for ext in ('*.glb', '*.obj', '*.gltf', '*.GLB', '*.OBJ'):
            files.extend(glob.glob(os.path.join(args.input, ext)))
            
        if not files:
            print(f"No 3D models found in directory {args.input}")
            return
            
        print(f"Found {len(files)} models in {args.input}. Batch processing...")
        total_files = len(files)
        for i, f in enumerate(files):
            basename = os.path.splitext(os.path.basename(f))[0]
            out_file = os.path.join(out_dir, f"{basename}.bin")
            print(f"\n[{i+1}/{total_files}] --- Processing {basename} ---")
            points = sample_points_from_mesh(f, args.num_points, args.surface_ratio)
            if points is not None:
                with open(out_file, 'wb') as out_f:
                    out_f.write(points.tobytes())
                print(f"Successfully generated {out_file} (Size: {os.path.getsize(out_file) / 1024:.2f} KB)")
                
    elif os.path.isfile(args.input):
        points = sample_points_from_mesh(args.input, args.num_points, args.surface_ratio)
        if points is not None:
            out_file = args.output if args.output else "output.bin"
            print(f"Saving {len(points)} points to {out_file}...")
            with open(out_file, 'wb') as f:
                f.write(points.tobytes())
            file_size_kb = os.path.getsize(out_file) / 1024
            print(f"Successfully generated {out_file} (Size: {file_size_kb:.2f} KB)")
            pts_only = points[:, :3]
            print(f"Point cloud bounding box: Min {pts_only.min(axis=0)}, Max {pts_only.max(axis=0)}")
    else:
        print(f"Error: Input path {args.input} does not exist.")

if __name__ == "__main__":
    main()
