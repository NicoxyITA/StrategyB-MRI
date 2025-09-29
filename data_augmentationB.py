import os
import random
import yaml
import numpy as np
import nibabel as nib
from scipy.ndimage import affine_transform
from concurrent.futures import ProcessPoolExecutor
from itertools import chain
import json

"""
data_augmentationB.py
================
Script per applicare data augmentation (zoom, shift, rotazione) a immagini NIfTI 3D.
- Legge immagini da una cartella di input.
- Applica le trasformazioni.
- Salva i risultati in sottocartelle.
- Logga i parametri di trasformazione in un file JSON.

Configurazione dei parametri in 'ConfigB.yaml'.
"""

# === CARICA CONFIGURAZIONE YAML ===
with open("ConfigB.yaml", "r") as f:
    config = yaml.safe_load(f)

input_folder = config["input_folder"]
output_folder = config["output_folder"]
fix_folder = config["fix_folder"]
log_folder = os.path.join(output_folder, "transform_logs")
zoom_folder = os.path.join(output_folder, "zoom")
shift_folder = os.path.join(output_folder, "shift")
rotation_folder = os.path.join(output_folder, "rotation")

# Preleva i parametri di augmentazione dal blocco augmentation_params di ConfigB.yaml
aug = config["augmentation_params"]

# Crea cartelle se non esistono 
os.makedirs(output_folder, exist_ok=True)
os.makedirs(fix_folder, exist_ok=True)
os.makedirs(log_folder, exist_ok=True)
os.makedirs(zoom_folder, exist_ok=True)
os.makedirs(shift_folder, exist_ok=True)
os.makedirs(rotation_folder, exist_ok=True)

# LOG FILE PATH 
from datetime import datetime
timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
log_file_path = os.path.join(log_folder, f"transform_log_{timestamp}.json")


# FUNZIONI DI TRASFORMAZIONE
def apply_zoom(image, zoom_range):
    zoom_factor = random.uniform(*zoom_range)
    zoom_matrix = np.diag([1 / zoom_factor] * 3)
    offset = np.array(image.shape) / 2 * (1 - 1 / zoom_factor)
    transformed = affine_transform(image, zoom_matrix, offset=offset, order=1, mode='nearest')
    return transformed, zoom_factor

def apply_shift(image, shift_range):
    shift_voxels = [random.uniform(-r, r) for r in shift_range]
    transformed = affine_transform(image, np.eye(3), offset=shift_voxels, order=1, mode='nearest')
    return transformed, shift_voxels

def apply_rotation(image, angle_range, axis='z'):
    angle_deg = random.uniform(*angle_range)
    angle_rad = np.deg2rad(angle_deg)
    cos, sin = np.cos(angle_rad), np.sin(angle_rad)

    if axis == 'z':
        rotation_matrix = np.array([[cos, -sin, 0], [sin, cos, 0], [0, 0, 1]])
    elif axis == 'y':
        rotation_matrix = np.array([[cos, 0, sin], [0, 1, 0], [-sin, 0, cos]])
    elif axis == 'x':
        rotation_matrix = np.array([[1, 0, 0], [0, cos, -sin], [0, sin, cos]])
    else:
        raise ValueError("Asse di rotazione non valido")

    offset = np.dot(rotation_matrix, -np.array(image.shape) / 2) + np.array(image.shape) / 2
    transformed = affine_transform(image, rotation_matrix, offset=offset, order=1, mode='nearest')
    return transformed, angle_deg

# FUNZIONE PRINCIPALE DI PROCESSO PER OGNI FILE 
def process_nifti_file(args):
    filename, input_folder, fix_folder, aug, rotation_axis = args

    if not (filename.endswith(".nii") or filename.endswith(".nii.gz")):
        return []

    filepath = os.path.join(input_folder, filename)
    log_entries = []

    try:
        img = nib.load(filepath)
        data = img.get_fdata()
        affine = img.affine if img.affine.shape == (4, 4) else np.eye(4)

        # === Fix se l'immagine è in 4D ===
        if data.ndim == 4 and data.shape[-1] == 1:
            print(f"[Fixing] {filename} ha shape {data.shape}, viene convertito in 3D.")
            data = np.squeeze(data, axis=-1)
            img = nib.Nifti1Image(data, affine)
            fixed_path = os.path.join(fix_folder, filename)
            nib.save(img, fixed_path)
            filepath = fixed_path
            img = nib.load(filepath)
            data = img.get_fdata()
            affine = img.affine
        else:
            print(f"[OK] {filename} è già in 3D.")

        base_name = filename.replace(".nii.gz", "").replace(".nii", "")

        # === ZOOM ===
        zoomed, zoom_factor = apply_zoom(data, aug["zoom_range"])
        zoom_name = f"{base_name}_aug_zoom{round(zoom_factor,2)}.nii.gz"
        zoom_path = os.path.join(zoom_folder, zoom_name)
        nib.save(nib.Nifti1Image(zoomed, affine), zoom_path)
        log_entries.append({
            "original_file": filename,
            "output_file": zoom_name,
            "transformation": "zoom",
            "parameters": {"zoom_factor": round(zoom_factor, 2)}
        })
        print(f"[✓] Salvato: {zoom_path}")

        # === SHIFT ===
        shifted, shift_voxels = apply_shift(data, aug["shift_range"])
        shift_name = f"{base_name}_aug_shiftX{round(shift_voxels[0],2)}_Y{round(shift_voxels[1],2)}_Z{round(shift_voxels[2],2)}.nii.gz"
        shift_path = os.path.join(shift_folder, shift_name)
        nib.save(nib.Nifti1Image(shifted, affine), shift_path)
        log_entries.append({
            "original_file": filename,
            "output_file": shift_name,
            "transformation": "shift",
            "parameters": {"shift_voxels": [round(v, 2) for v in shift_voxels]}
        })
        print(f"[✓] Salvato: {shift_path}")

        # === ROTAZIONE ===
        rotated, angle_deg = apply_rotation(data, aug["rotation_range_deg"], axis=rotation_axis)
        rot_name = f"{base_name}_aug_rot{('+' if angle_deg >= 0 else '')}{round(angle_deg)}deg.nii.gz"
        rot_path = os.path.join(rotation_folder, rot_name)
        nib.save(nib.Nifti1Image(rotated, affine), rot_path)
        log_entries.append({
            "original_file": filename,
            "output_file": rot_name,
            "transformation": "rotation",
            "parameters": {
                "rotation_angle": round(angle_deg, 2),
                "rotation_axis": rotation_axis
            }
        })
        print(f"[✓] Salvato: {rot_path}")

    except Exception as e:
        print(f"[✗] Errore su {filename}: {e}")

    return log_entries

# AVVIO PARALLELO 
if __name__ == "__main__":
    files = os.listdir(input_folder)
    rotation_axis = config.get("rotation_axis", "z")
    args_list = [(file, input_folder, fix_folder, aug, rotation_axis) for file in files]

    with ProcessPoolExecutor() as executor:
        results = list(executor.map(process_nifti_file, args_list))

    # Unisci tutti i log
    transform_log = list(chain.from_iterable(results))

    # SALVA LOG 
    with open(log_file_path, 'w') as log_file:
        json.dump(transform_log, log_file, indent=4)
    print(f"\nLog delle trasformazioni salvato in: {log_file_path}")

#.\.venv\Scripts\activate
#python DataAug3Trans.py

#python -m venv .venv
#.\.venv\Scripts\activate
#pip install -r requirements.txt
