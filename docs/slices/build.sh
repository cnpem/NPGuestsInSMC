# Requires: pymol, uv, pdflatex, pdfcrop, pdftoppm. Run from docs/slices.
pymol -cq slices_pymol.py
uv run --no-project --with matplotlib,numpy,pandas python slices_2d.py
pdflatex slices.tex
pdfcrop slices.pdf slices.pdf
pdftoppm -png -r 600 slices.pdf slices
