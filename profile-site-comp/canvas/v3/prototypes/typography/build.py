"""Build the private typography editor inside the existing local preview."""
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[3]
OUT = PROJECT / 'output/editorial-concept/site/__review/typography'

def build():
    OUT.mkdir(parents=True, exist_ok=True)
    for name in ('index.html', 'typography.css', 'typography.mjs', 'scales.mjs'):
        shutil.copyfile(HERE / name, OUT / name)
    print(OUT / 'index.html')

if __name__ == '__main__':
    build()
