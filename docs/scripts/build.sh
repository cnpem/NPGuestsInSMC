#! /bin/bash

if [ -z "$1" ]; then
	echo "[Error] Usage: ./build file.tex yes|no [optional flag to use makeindex, default: no]"
	exit
fi

if [ ! -z "$2" ] && [ "" != "$(echo $2 | sed 's/\(yes\|no\)//g')" ]; then
	echo "[Error] Usage: ./build file.tex yes|no [optional flag to use makeindex, default: no]"
	exit
fi

filename=$(echo "$1" | sed 's/\.[tT]\?[eE]\?[xX]\?//')
tex=$filename".tex"

echo "Compiling..."
echo ""
pdflatex="pdflatex -interaction=nonstopmode -shell-escape $tex"
echo "$pdflatex"
eval "$pdflatex" 1>texer.out 2>texer.err
thereisbib=$(grep -nH '\\bibliography' "$tex")

if [ ! -z "$thereisbib" ]; then
	bibtex="bibtex $filename"
	echo "$bibtex"
	eval "$bibtex" 1>>texer.out 2>>texer.err
fi
if [ "yes" == "$(echo $2)" ]; then
	makeglossaries="makeindex -s \"$filename.ist\" -t \"$filename.glg\" -o \"$filename.gls\" \"$filename.glo\""
	echo "$makeglossaries"
	eval "$makeglossaries" 1>>texer.out 2>>texer.err
	makeindex="makeindex \"$filename.idx\""
	echo "$makeindex"
	eval "$makeindex" 1>>texer.out 2>>texer.err
fi
echo "$pdflatex"
eval "$pdflatex" 1>>texer.out 2>>texer.err
echo "$pdflatex"
eval "$pdflatex" 1>>texer.out 2>>texer.err
echo ""
echo "Finished!"

err=$(cat texer.out | grep '[eE][rR][rR][oO][rR]')
if [ ! -z "$err" ]; then
	echo "There would be errors, please check."
else
	err=$(cat texer.err | grep '[eE][rR][rR][oO][rR]')
	if [ ! -z "$err" ]; then
		echo "There would be errors, please check."
	fi
fi
