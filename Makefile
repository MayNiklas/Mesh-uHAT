project_path = Mesh-uHAT.kicad_pro
pcb_path = Mesh-uHAT.kicad_pcb

kicad_path := $(shell which kicad)
ifeq ($(kicad_path),)
    kicad_path = /Applications/KiCad/KiCad.app/Contents/MacOS/kicad
endif

help:
	@echo "Use the following commands:"
	@echo "  make edit - Open the project in KiCad"

edit:
	$(kicad_path) $(project_path) &
