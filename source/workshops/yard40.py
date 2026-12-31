"""Adds the new scripts and types of Yard 0.4.0.0 to a copy of the Yard's folder. Argument: that folder."""
import sys, shutil, os, re
Y = os.path.abspath(sys.argv[1]) + "/"; H = os.path.dirname(os.path.abspath(__file__)) + "/"; m = open(Y + "modDesc.xml", encoding="utf-8").read(); SP, TY = "    </placeableSpecializations>\n", "    </placeableTypes>\n"
SPECS = dict(yardWorkshop="PlaceableYardWorkshop", yardDelivery="PlaceableYardDelivery", yardStandingSpot="PlaceableYardStandingSpot", yardUpgrades="PlaceableYardUpgrades", yardLift="PlaceableYardLift", yardCrane="PlaceableYardCrane")
for k, c in SPECS.items():
    if os.path.exists(H + c + ".lua"):
        shutil.copy(H + c + ".lua", Y + "scripts/")
        if f'name="{k}" className' not in m: m = m.replace(SP, f'        <specialization name="{k}" className="{c}" filename="scripts/{c}.lua"/>\n' + SP)
BASE = ("yardColour", "yardLogo", "yardAward", "yardFurnished", "yardMap", "yardPrompts", "yardUpgrades")      # a parent is only found among the game's own types, so all are named
TYPES = dict(yardWorkshop=("workshop", "yardWorkshop", "yardLift", "yardCrane", "yardDelivery"), yardSupplies=("silo", "objectStorage", "yardStandingSpot", "yardDelivery"), yardWorkshopSupplies=("workshop", "yardWorkshop", "yardLift", "yardCrane", "silo", "objectStorage", "yardStandingSpot", "yardDelivery"))
m = re.sub(r'        <type name="(?:' + '|'.join(TYPES) + r')" .*?</type>\n', '', m)
for k, v in TYPES.items():
    if f'<type name="{k}"' not in m: m = m.replace(TY, f'        <type name="{k}" parent="simplePlaceable" className="Placeable" filename="$dataS/scripts/placeables/Placeable.lua">' + "".join(f'<specialization name="{q}"/>' for q in BASE + v) + "</type>\n" + TY)
DESC = "a modern head office, a stone farmhouse office and a chill-out building."
if DESC in m: m = m.replace(DESC, "two offices, two engineers' workshops and a chill-out building. New machines can be delivered straight to a workshop, and shelves take in the supplies of Advanced Damage System.")
if "YARD_CRANE_SIDE" not in m:
    AX = dict(SIDE=("left / right", "KEY_KP_6", "KEY_KP_4", "right", "left"), FORWARD=("away / towards you", "KEY_KP_8", "KEY_KP_2", "away from you", "towards you"), HOIST=("hook up / down", "KEY_KP_9", "KEY_KP_3", "hook up", "hook down"))
    A = "".join(f'        <action name="YARD_CRANE_{k}" category="ONFOOT" axisType="FULL"/>\n' for k in AX) + '        <action name="YARD_CRANE_HOOK" category="ONFOOT" axisType="HALF"/>\n'
    B = "".join(f'        <actionBinding action="YARD_CRANE_{k}"><binding device="KB_MOUSE_DEFAULT" input="{p}" axisComponent="+"/><binding device="KB_MOUSE_DEFAULT" input="{n}" axisComponent="-"/></actionBinding>\n' for k, (_, p, n, *_) in AX.items()) + '        <actionBinding action="YARD_CRANE_HOOK"><binding device="KB_MOUSE_DEFAULT" input="KEY_KP_5"/></actionBinding>\n'
    T = "".join(f'        <text name="input_YARD_CRANE_{k}{e}"><en>Workshop crane: {t}</en></text>\n' for k, (t, _, _, p, n) in AX.items() for e, t in (("", t), ("_1", p), ("_2", n))) + '        <text name="input_YARD_CRANE_HOOK"><en>Workshop crane: hook up or unhook</en></text>\n'
    assert "<actions>" not in m and "<l10n>" not in m; m = m.replace("</modDesc>", f"    <actions>\n{A}    </actions>\n    <inputBinding>\n{B}    </inputBinding>\n    <l10n>\n{T}    </l10n>\n</modDesc>")
open(Y + "modDesc.xml", "w", encoding="utf-8", newline="\n").write(m)
