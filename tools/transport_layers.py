"""Run one stack per fresh interpreter with geant4-pybind 0.1.3."""

from collections import Counter
import json, sys, math
from shield_layers import STACKS, SOURCES, spectrum_sampler
import geant4_pybind as g


def simulate(name, n, solar, ions=False):
    if ions and solar:
        raise ValueError("choose a single source")
    fluence, sample = spectrum_sampler()
    layers = STACKS[name]
    depth = sum(t for _, t in layers)
    densities = {}

    class Detector(g.G4VUserDetectorConstruction):
        def Construct(self):
            nist = g.G4NistManager.Instance()

            def box(label, material, width, length, z, parent=None):
                m = nist.FindOrBuildMaterial("G4_" + material)
                densities[material] = m.GetDensity() / (g.g / g.cm3)
                solid = g.G4Box(
                    label, width * g.cm / 2, width * g.cm / 2, length * g.cm / 2
                )
                logical = g.G4LogicalVolume(solid, m, label)
                pv = g.G4PVPlacement(
                    None,
                    g.G4ThreeVector(0, 0, z * g.cm),
                    logical,
                    label,
                    parent,
                    False,
                    0,
                    True,
                )
                return logical, pv

            world, pv = box("world", "Galactic", 220, 200, 0)
            z = -depth - 1
            for i, (m, t) in enumerate(layers):
                box(str(i), m, 200, t, z + t / 2, world)
                z += t
            box("target", "TISSUE_SOFT_ICRP", 30, 15, 7.5, world)
            return pv

    class Beam(g.G4VUserPrimaryGeneratorAction):
        def __init__(self):
            super().__init__()
            self.gun = g.G4ParticleGun(1)
            self.gun.SetParticleMomentumDirection(g.G4ThreeVector(0, 0, 1))

        def GeneratePrimaries(self, event):
            if solar:
                self.gun.SetParticleEnergy(sample(g.G4UniformRand()) * g.MeV)
            x, y = [30 * (g.G4UniformRand() - 0.5) for _ in range(2)]
            self.gun.SetParticlePosition(
                g.G4ThreeVector(x * g.cm, y * g.cm, (-depth - 1.1) * g.cm)
            )
            self.gun.GeneratePrimaryVertex(event)

    current = Counter()
    seen = set()
    samples = []

    class Events(g.G4UserEventAction):
        def BeginOfEventAction(self, event):
            current.clear()
            seen.clear()

        def EndOfEventAction(self, event):
            samples.append(current.copy())

    class Steps(g.G4UserSteppingAction):
        def UserSteppingAction(self, step):
            pre = step.GetPreStepPoint()
            if pre.GetMaterial().GetName() != "G4_TISSUE_SOFT_ICRP":
                return
            current["MeV"] += step.GetTotalEnergyDeposit() / g.MeV
            if (
                pre.GetStepStatus() != g.G4StepStatus.fGeomBoundary
                or abs(pre.GetPosition().z) > 1e-6 * g.cm
            ):
                return
            tr = step.GetTrack()
            if tr.GetTrackID() in seen:
                return
            seen.add(tr.GetTrackID())
            if tr.GetParentID() == 0:
                current["primary"] += 1
            elif tr.GetParticleDefinition().GetParticleName() == "neutron":
                current["secondary_n"] += 1

    seed = (64800 if ions else 53800 if solar else 42800) + list(STACKS).index(name)
    g.HepRandom.setTheSeed(seed)
    run = g.G4RunManager()
    run.SetUserInitialization(Detector())
    run.SetUserInitialization(g.QGSP_BIC_HP())
    run.Initialize()
    beam = Beam()
    run.SetUserAction(beam)
    run.SetUserAction(Events())
    run.SetUserAction(Steps())
    rows = []
    sources = [("proton", None)] if solar else SOURCES
    if ions:
        sources = [("alpha", 4000), ("Fe56", 56000)]
    for particle, energy in sources:
        samples.clear()
        beam.gun.SetParticleDefinition(
            g.G4IonTable.GetIonTable().GetIon(26, 56, 0.0)
            if particle == "Fe56"
            else g.G4ParticleTable.GetParticleTable().FindParticle(particle)
        )
        if ions:
            beam.gun.SetParticleCharge((26 if particle == "Fe56" else 2) * g.eplus)
        if not solar:
            beam.gun.SetParticleEnergy(energy * g.MeV)
        run.BeamOn(n)
        assert len(samples) == n
        row = dict(particle=particle, energy_MeV=energy)
        for key in ("MeV", "primary", "secondary_n"):
            mean = sum(s[key] for s in samples) / n
            se = math.sqrt(sum((s[key] - mean) ** 2 for s in samples) / (n * (n - 1)))
            row[key] = mean
            row[key + "_se"] = se
        rows.append(row)
        print("DONE", particle, energy, flush=True)
    return dict(
        fluence_cm2=fluence if solar else 1e6,
        name=name,
        layers=layers,
        densities=densities,
        seed=seed,
        histories=n,
        version=g.G4Version,
        rows=rows,
    )


if __name__ == "__main__":
    result = simulate(
        sys.argv[1], int(sys.argv[2]), "--solar" in sys.argv, "--ions" in sys.argv
    )
    with open(sys.argv[3], "w") as f:
        json.dump(result, f)
