pdflatex table.tex
pdfcrop --margins 10 table.pdf table.pdf
pdftoppm -png -r 600 table.pdf table
