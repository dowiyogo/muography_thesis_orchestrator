PDF := main.pdf
AUX := *.aux *.log *.nav *.snm *.out *.toc *.vrb *.fls *.fdb_latexmk *.synctex.gz sections/*.aux

.PHONY: pdf notes clean view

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

clean:
	rm -f $(AUX) main_with_notes.pdf main_with_notes.aux main_with_notes.log main_with_notes.nav main_with_notes.snm main_with_notes.out main_with_notes.toc main_with_notes.vrb

view: pdf
	xdg-open $(PDF) >/dev/null 2>&1 &
