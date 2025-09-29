- Funzionalità principali
Lettura di immagini NIfTI da una cartella di input.

Applicazione automatica di tre trasformazioni indipendenti:

Zoom

Shift (traslazione)

Rotazione (attualmente sull'asse Z, configurabile)

Conversione automatica di immagini NIfTI 4D (con dimensione (x, y, z, 1)) in immagini 3D.

Salvataggio delle immagini trasformate in sottocartelle dedicate.

Generazione di un file di log in formato JSON che descrive le trasformazioni applicate.



- Struttura dei file

DataAug3trans.py --->	Script principale che esegue la data augmentation.
ConfigB.yaml --->	    File di configurazione: percorsi delle cartelle e parametri di trasformazione.
matrixNiitest.py --->	Script di supporto per identificare e correggere immagini NIfTI 4D.
requirements.txt --->	Elenco delle librerie Python richieste per eseguire il progetto.

- Requisiti
Python >= 3.8
Le librerie indicate in requirements.txt

- Installazione e utilizzo

Creazione di un ambiente virtuale

python -m venv .venv

Attivare l’ambiente virtuale:

.\.venv\Scripts\activate

Installazione delle dipendenze

pip install -r requirements.txt


- Configurazione
Modificare il file ConfigB.yaml per impostare:

La cartella di input contenente le immagini NIfTI originali.

La cartella di output dove verranno salvati i risultati.

La cartella per eventuali immagini "fixate" (convertite da 4D a 3D).

I parametri per zoom, shift e rotazione.

- Esecuzione

python DataAug3trans.py

Al termine, verranno create le seguenti sottocartelle nella output_folder:

zoom
shift
rotation

transform_logs → contiene il log delle trasformazioni in formato JSON.


- Se necessario, è possibile utilizzare lo script matrixNiitest.py per correggere immagini 4D:

Le immagini corrette verranno salvate in una sottocartella dedicata (Fixati_Corrected).