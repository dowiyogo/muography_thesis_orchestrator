PDF := main.pdf
AUX := *.aux *.log *.nav *.snm *.out *.toc *.vrb *.fls *.fdb_latexmk *.synctex.gz sections/*.aux

.PHONY: pdf notes explanatory_notes clean view all

all: pdf explanatory_notes

pdf:
	@if command -v latexmk >/dev/null 2>&1; then \
		latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex; \
	else \
		pdflatex -interaction=nonstopmode -halt-on-error main.tex && \
		pdflatex -interaction=nonstopmode -halt-on-error main.tex; \
	fi

notes:
	pdflatex -jobname=main_with_notes -interaction=nonstopmode -halt-on-error "\\def\\shownotes{1}\\input{main.tex}"
	pdflatex -jobname=main_with_notes -interaction=nonstopmode -halt-on-error "\\def\\shownotes{1}\\input{main.tex}"

# PDF con notas explicativas en espanol (para el expositor)
explanatory_notes:
	pdflatex -jobname=main_with_explanatory_notes -interaction=nonstopmode -halt-on-error "\\def\\shownotes{1}\\input{main.tex}"
	pdflatex -jobname=main_with_explanatory_notes -interaction=nonstopmode -halt-on-error "\\def\\shownotes{1}\\input{main.tex}"

clean:
	rm -f $(AUX) \
	  main_with_notes.pdf main_with_notes.aux main_with_notes.log \
	  main_with_notes.nav main_with_notes.snm main_with_notes.out \
	  main_with_notes.toc main_with_notes.vrb \
	  main_with_explanatory_notes.pdf main_with_explanatory_notes.aux \
	  main_with_explanatory_notes.log main_with_explanatory_notes.nav \
	  main_with_explanatory_notes.snm main_with_explanatory_notes.out \
	  main_with_explanatory_notes.toc main_with_explanatory_notes.vrb

view: pdf
	xdg-open $(PDF) >/dev/null 2>&1 &
