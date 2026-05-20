PDF := main.pdf
AUX := *.aux *.log *.nav *.snm *.out *.toc *.vrb *.fls *.fdb_latexmk *.synctex.gz sections/*.aux

.PHONY: pdf clean view

pdf:
	@if command -v latexmk >/dev/null 2>&1; then \
		latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex; \
	else \
		pdflatex -interaction=nonstopmode -halt-on-error main.tex && \
		pdflatex -interaction=nonstopmode -halt-on-error main.tex; \
	fi

clean:
	rm -f $(AUX)

view: pdf
	xdg-open $(PDF) >/dev/null 2>&1 &
