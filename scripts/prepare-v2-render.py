"""Add render-only mounting hardware and a coin cell to a v2.0.0 board."""

import re
import shutil
import sys
from pathlib import Path


repository = Path(__file__).resolve().parents[1]
checkout = Path(sys.argv[1])
board = checkout / "Mesh-uHAT.kicad_pcb"
text = board.read_text()

# KiCad 9 ships the standard socket model in STEP format.
socket = "PinSocket_2x20_P2.54mm_Vertical"
assert text.count(socket + ".wrl") == 1
text = text.replace(socket + ".wrl", socket + ".step")

# Seat the Pi below the 8.5 mm socket, leaving an 11 mm board-to-board gap.
assert text.count("(xyz 10.25 -24.1 12)") == 1
text = text.replace("(xyz 10.25 -24.1 12)", "(xyz 10.23 -24.13 11.8)")

hardware = [
    ("Standoff_M2.5_MaleFemale_H11.step", 11),
    ("Screw_M2.5x5_SocketHead.step", 12.6),
    ("Nut_M2.5_Hex.step", -1.6),
]
for filename, _ in hardware:
    shutil.copyfile(repository / "CustomLibrary.pretty" / filename,
                    checkout / "CustomLibrary.pretty" / filename)

# J1 is on B.Cu at (108.37, 74.77), rotated -90 degrees. The offsets
# below transform the four mounting hole centers into its model coordinates.
# Flip each fastener upright because the socket is on the bottom side.
models = ""
for x in (-1.27, 21.73):
    for y in (4.87, -53.13):
        for filename, z in hardware:
            models += (
                f'\t\t(model "${{KIPRJMOD}}/CustomLibrary.pretty/{filename}"\n'
                f"\t\t\t(offset (xyz {x} {y} {z}))\n"
                "\t\t\t(scale (xyz 1 1 1))\n"
                "\t\t\t(rotate (xyz 180 0 0))\n"
                "\t\t)\n"
            )

pattern = r'^\t\(footprint "Connector_PinSocket_2\.54mm:PinSocket_2x20_P2\.54mm_Vertical"\n.*?^\t\)$'
text, count = re.subn(pattern, lambda match: match[0][:-2] + models + "\t)",
                      text, flags=re.MULTILINE | re.DOTALL)
assert count == 1, f"Expected one GPIO socket, found {count}"

# Reuse the coin cell placement from the current battery-holder footprint.
holder = repository / "CustomLibrary.pretty" / "BAT-SMD_MY-1220-03.kicad_mod"
battery = "Battery_CR1220.step"
battery_pattern = rf'^\t\(model "\$\{{KIPRJMOD\}}/CustomLibrary\.pretty/{re.escape(battery)}"\n.*?^\t\)$'
battery_model = re.search(battery_pattern, holder.read_text(), re.MULTILINE | re.DOTALL)
assert battery_model is not None, "Missing CR1220 model in the battery-holder footprint"
battery_block = "\n".join("\t" + line for line in battery_model[0].splitlines()) + "\n"
anchor = '\t\t(model "${KIPRJMOD}/CustomLibrary.pretty/BAT-SMD_MY-1220-03.wrl"'
assert text.count(anchor) == 1
text = text.replace(anchor, battery_block + anchor)
shutil.copyfile(repository / "CustomLibrary.pretty" / battery,
                checkout / "CustomLibrary.pretty" / battery)

board.write_text(text)
