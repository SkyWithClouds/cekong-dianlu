"""Rebuild everything in the output tree; source paths are read-only."""
from pathlib import Path
import subprocess,sys
B=Path(__file__).resolve().parent
for step in ['extract.py','model.py','prepare_images.py','scan_topics.py','assemble.py','render.py','validate.py']:
    print('\nSTEP',step,flush=True)
    subprocess.run([sys.executable,str(B/step)],check=True)
