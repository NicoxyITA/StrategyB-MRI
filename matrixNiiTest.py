import nibabel as nib
import os
import numpy as np

"""
matrixNiitest.py
================
Tool per diagnosticare e correggere immagini NIfTI con dimensione 4D "vuota" (shape: x, y, z, 1).
- Stampa informazioni su ogni file NIfTI.
- Rimuove la 4ª dimensione se presente e salva il file corretto con prefisso "FIXED_".

Configurazione: modificare il percorso 'folder' in base alla cartella da analizzare.
"""

# Percorso della cartella contenente i file problematici
#folder = r"C:\Users\nicolo.petruzzella\OneDrive - LUTECH SPA\Desktop\nattimo\Con problemi"
folder = r"C:\Users\nicolo.petruzzella\OneDrive - LUTECH SPA\Desktop\nattimo\Con problemi\Fixati"


# Cartella di output per i file corretti (crea se non esiste)
output_folder = os.path.join(folder, "Fixati")
os.makedirs(output_folder, exist_ok=True)

for filename in os.listdir(folder):
    if filename.endswith(".nii") or filename.endswith(".nii.gz"):
        filepath = os.path.join(folder, filename)
        try:
            img = nib.load(filepath)
            data = img.get_fdata()
            affine = img.affine

            print(f" File: {filename}")
            print(f"   - Data shape: {data.shape}")
            print(f"   - Affine shape: {affine.shape}")
            print(f"   - Data ndim: {data.ndim}")

            # 👇 FIX: Rimuovi 4ª dimensione se è un singleton (es. shape: 208x256x256x1)
            if data.ndim == 4 and data.shape[-1] == 1:
                data = data[..., 0]
                print("   ✅ Rimossa la quarta dimensione")

                # Salva il file corretto
                fixed_img = nib.Nifti1Image(data, affine)
                output_path = os.path.join(output_folder, f"FIXED_{filename}")
                nib.save(fixed_img, output_path)
                print(f"    Salvato in: {output_path}")

            print("---------------------------------------------------")

        except Exception as e:
            print(f"[✗] Errore su {filename}: {str(e)}")
