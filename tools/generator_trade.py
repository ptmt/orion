"""Orion primary generator trade. See docs/generator-trade.md for boundaries."""

import json
from math import ceil, pi

if __package__:
    from . import electrical, mission, thermal_graphics as graphics
else:
    import electrical, mission, thermal_graphics as graphics

RATING = 100.0  # net kW after plant auxiliaries, before Orion distribution
YEARS = 15
HOURS = YEARS * mission.model.YEAR / 3600
FISSION_J_KG = 82e12
# Mason, JIMO Table 4. Retain the electronics and shunt radiators in PMAD.
PMAD_KG = 684
MAIN_LOOP_KG = 854
JIMO_KG = 4115
BRAYTON_KG = 1280
ELECTRONICS_KW = 5
# Trial mass targets, including both converter channels. No credit for crew dose.
AM_KG = dict(converters=2 * 450, cartridges_and_feeds=300, local_shield=600, mounts=200)
FISSION_KG = dict(
    converters=BRAYTON_KG,
    reactor_shield_and_exchanger=JIMO_KG - BRAYTON_KG - PMAD_KG - MAIN_LOOP_KG,
)
PANELS = 8
WIDTH = 2.0
LOOP_KG_M2 = 5.0


def radiator(duty_kW, temperature_K=400, sky=0.60, lost=2):
    """Two active faces per strip. Round each installed length up to 0.1 m."""
    if temperature_K <= 200 or not 0 < sky <= 1 or not 0 <= lost < PANELS:
        raise ValueError("invalid radiator conditions")
    flux = mission.SIGMA * (temperature_K**4 - 200**4) * 0.9 * 0.92 * sky / 1000
    available = flux * (1 - 0.005 * YEARS) * (1 - lost / PANELS)
    length = ceil(10 * duty_kW / (available * PANELS * WIDTH * 2)) / 10
    area = length * PANELS * WIDTH * 2
    return dict(
        surface_K=temperature_K, sky_fraction=sky, lost_panels=lost,
        panel_count=PANELS, width_m=WIDTH, length_m=length,
        total_emitting_m2=area, mass_kg=area * LOOP_KG_M2,
        remaining_capacity_kW=area * available,
    )


def fuel(source_kW, antimatter):
    joules = source_kW * HOURS * 3600 * 1000
    if antimatter:
        grams = joules / (2 * mission.model.C**2) * 1000
        return dict(antimatter_g=grams, ordinary_matter_g=grams)
    return dict(u235_equivalent_fissioned_kg=joules / FISSION_J_KG)


def plant(source_kW, antimatter):
    waste = source_kW - RATING
    main = waste - ELECTRONICS_KW
    if main <= 0:
        raise ValueError("insufficient heat for assumed electronics load")
    module = AM_KG if antimatter else FISSION_KG
    diameter, length = (2.0, 3.0) if antimatter else (2.4, 6.0)
    loop = radiator(main)
    fixed = sum(module.values()) + PMAD_KG
    return dict(
        source_kW=source_kW, net_kW=RATING, efficiency=RATING / source_kW,
        waste_kW=waste, main_loop_kW=main, local_losses_kW=ELECTRONICS_KW,
        fuel_consumed=fuel(source_kW, antimatter),
        module_kg=module, conditioning_and_switchgear_kg=PMAD_KG,
        diameter_m=diameter, length_m=length, envelope_m3=pi * diameter**2 * length / 4,
        radiator=loop, subtotal_kg=fixed + loop["mass_kg"],
        extra_crew_shield_kg=None, loaded_fuel_inventory_kg=None,
        alternatives=[
            radiator(main, temperature_K=350), radiator(main, temperature_K=450),
            radiator(main, sky=0.45), radiator(main, lost=0),
        ],
    )


def study():
    loads = electrical.study()
    coast = sum(loads[name]["Generator output required"] * hours for name, hours in
                (("Coast day", 16), ("Coast night", 8))) / 24
    cases = {
        "antimatter": plant(RATING / 0.60, True),
        "fission_dual": plant(554, False),
        "fission_one_running": plant(496, False),
    }
    # The one-running case is an alternative sizing, not a mass change in flight.
    for name in ("antimatter", "fission_dual"):
        case = cases[name]
        # At fixed output during coast the unused electricity must go somewhere.
        case["coast_shunt_kW"] = RATING - coast
        case["coast_plant_plus_shunt_kW"] = case["waste_kW"] + RATING - coast
    rating_at_end = RATING * (1 - 0.005 * YEARS)
    return dict(
        years=YEARS, full_output_GWh=RATING * HOURS / 1e6,
        coast_mean_kW=coast, end_rating_kW=rating_at_end,
        end_margin_over_overlap_kW=rating_at_end - loads["Overlap"]["Generator output required"],
        cases=cases, antimatter_efficiency_sweep=[
            plant(RATING / efficiency, True) for efficiency in (0.30, 0.80)
        ],
    )


def draw(result):
    p = graphics.Plate(
        3, "The radiator sets the scale",
        "100 kW delivered by either plant. Each drawing uses the same scale and shows all eight two-sided panels.",
    )
    for x, name, title, color in (
        (60, "antimatter", "Fictional direct converter", graphics.COOL),
        (746, "fission_dual", "Fission with two Brayton units", graphics.HEAT),
    ):
        c = result["cases"][name]
        loop = c["radiator"]
        p.text(x, 252, title, 30, color, 650)
        p.text(x, 292, f'{c["source_kW"]:.1f} kW input    /    {c["waste_kW"]:.1f} kW waste heat', 22)
        scale = 16
        dx = x + 136
        for i in range(PANELS):
            y = 328 + i * 36
            p.rect(dx, y, loop["length_m"] * scale, WIDTH * scale, color, 2)
        p.text(x, 360, "Module", 19, graphics.DIM)
        p.rect(x, 380, c["length_m"] * scale, c["diameter_m"] * scale, graphics.SKY, 5)
        p.text(x, 453, f'Ø{c["diameter_m"]:.1f} m', 20)
        p.text(x, 482, f'× {c["length_m"]:.1f} m', 20)
        p.line(x, 575, x + 5 * scale, 575, graphics.DIM)
        for end in (x, x + 5 * scale):
            p.line(end, 569, end, 581, graphics.DIM)
        p.text(x, 610, "5 m", 18, graphics.DIM)
        p.text(x, 669, f'{loop["length_m"]:.1f} × {WIDTH:.1f} m each    /    {loop["total_emitting_m2"]:.1f} m² both faces', 23)
        p.line(x, 698, x + 615, 698)
        p.text(x, 751, f'{c["subtotal_kg"] / 1000:.2f} t hardware subtotal', 30, graphics.INK, 650)
        base = c["subtotal_kg"] - loop["mass_kg"]
        p.rect(x, 781, base * 0.073, 28, graphics.SKY)
        p.rect(x + base * 0.073, 781, loop["mass_kg"] * 0.073, 28, color)
        p.text(x, 853, f'{base:,.0f} kg plant and controls', 20, graphics.SKY)
        p.text(x + 318, 853, f'{loop["mass_kg"]:,.0f} kg cooling loop', 20, color)
    p.save("generator-trade", "Trial envelopes and 400 K panels laid flat. Additional crew shielding, service clearance and independent backup remain open.")


if __name__ == "__main__":
    result = study()
    draw(result)
    (mission.OUT / "generator-trade.json").write_text(json.dumps(result, indent=2) + "\n")
    for label, item in result["cases"].items():
        print(label, item["subtotal_kg"], "kg,", item["waste_kW"], "kW waste")
