pdflatex cavity.tex
pdfcrop cavity.pdf cavity.pdf
pdftoppm -png -r 600 cavity.pdf cavity

pdflatex openings.tex
pdfcrop openings.pdf openings.pdf
pdftoppm -png -r 600 openings.pdf openings

pdflatex packings.tex
pdfcrop packings.pdf packings.pdf
pdftoppm -png -r 600 packings.pdf packings
