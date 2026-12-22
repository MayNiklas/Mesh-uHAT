project_path = Mesh-uHAT.kicad_pro
pcb_path = Mesh-uHAT.kicad_pcb
kibot_path = config.kibot.yaml

kibot_image = ghcr.io/inti-cmnb/kicad9_auto_full:dev
kibot_platform ?= linux/amd64

render_dir ?= renders/v3
render_width ?= 2400
render_height ?= 1800
render_options = --width $(render_width) --height $(render_height) --background transparent --quality high --preset follow_pcb_editor --zoom 0.9 --light-camera 0.65 --light-top 0.55 --light-bottom 0.35 --light-side 0.45

kicad_path := $(shell which kicad)
ifeq ($(kicad_path),)
    kicad_path = /Applications/KiCad\ 9/KiCad.app/Contents/MacOS/kicad
endif

help:
	@echo "Use the following commands:"
	@echo "  make edit - Open the project in KiCad"
	@echo "  make kibot - Generate fabrication and assembly outputs"
	@echo "  make renders - Generate assembly renders in $(render_dir)"
	@echo "  make renders-v2 - Generate assembly renders from v2.0.0"

edit:
	$(kicad_path) $(project_path) &

kibot:
	docker run --rm --platform $(kibot_platform) -v "$(CURDIR):/workdir" --workdir /workdir $(kibot_image) kibot -c $(kibot_path) -b $(pcb_path) -d ./output

.PHONY: renders renders-v2
renders:
	mkdir -p "$(render_dir)"
	$(kicad_path)-cli pcb render $(render_options) --side top --rotate 305,0,25 --output "$(render_dir)/assembly.png" "$(pcb_path)"
	$(kicad_path)-cli pcb render $(render_options) --side front --rotate 15,0,352 --output "$(render_dir)/side.png" "$(pcb_path)"

renders-v2:
	@set -e; \
	checkout=$$(mktemp -d); \
	trap 'rm -rf "$$checkout"' EXIT; \
	git archive v2.0.0 Mesh-uHAT.kicad_pcb Mesh-uHAT.kicad_pro CustomLibrary.pretty | tar -x -C "$$checkout"; \
	python3 scripts/prepare-v2-render.py "$$checkout"; \
	$(MAKE) renders pcb_path="$$checkout/Mesh-uHAT.kicad_pcb" render_dir=renders/v2
