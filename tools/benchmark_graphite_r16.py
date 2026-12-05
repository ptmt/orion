"""Exploratory Geant4 benchmark: 113 MeV protons on a stopping-length C cylinder.

Use geant4-pybind 0.1.3 and its official Geant4 datasets. See docs.
"""
import argparse
from bisect import bisect_right
from collections import Counter
import json
import math
from pathlib import Path

ANGLES = (7.5, 30., 60., 150.)
EDGES = (0., .65, 1., 2., 5., 10., 20., 40., 60., 80., 100., 120., 150.)
RADIUS_CM, LENGTH_CM, SAMPLE_MASS_G = 3.65, 5.83, 394.8


def mean_se(total, squares, n):
    return total / n, math.sqrt(max(0., squares - total**2 / n) / (n * (n - 1)))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--events", type=int, default=100_000)
    p.add_argument("--seed", type=int, default=94811)
    p.add_argument("--density", choices=("g4med", "sample"), required=True)
    p.add_argument("--physics", choices=("QGSP_BIC_HP", "QGSP_BERT_HP"), default="QGSP_BIC_HP")
    p.add_argument("--beam", choices=("disk", "pencil"), default="disk")
    p.add_argument("--half-angle", type=float, default=3.)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    if args.events < 2 or not (0 < args.half_angle <= 7.5) or args.seed <= 0:
        p.error("Expected >=2 events, positive seed, and polar half-width in (0,7.5] degrees")
    density = (1.867 if args.density == "g4med" else
               SAMPLE_MASS_G / (math.pi * RADIUS_CM**2 * LENGTH_CM))
    import geant4_pybind as g4

    class Detector(g4.G4VUserDetectorConstruction):
        def Construct(self):
            nist = g4.G4NistManager.Instance()
            vacuum = nist.FindOrBuildMaterial("G4_Galactic")
            carbon = g4.G4Material("BenchmarkCarbon", density*g4.g/g4.cm3, 1)
            carbon.AddElement(nist.FindOrBuildElement("C"), 1)
            world_s = g4.G4Box("World", *([50*g4.cm]*3))
            world = g4.G4LogicalVolume(world_s, vacuum, "World")
            physical = g4.G4PVPlacement(None, g4.G4ThreeVector(), world, "World", None, False, 0, True)
            target_s = g4.G4Tubs("Carbon", 0., RADIUS_CM*g4.cm, LENGTH_CM*g4.cm/2, 0., 2*math.pi)
            target = g4.G4LogicalVolume(target_s, carbon, "Carbon")
            g4.G4PVPlacement(None, g4.G4ThreeVector(), target, "Carbon", world, False, 0, True)
            return physical

    class Beam(g4.G4VUserPrimaryGeneratorAction):
        def __init__(self):
            super().__init__()
            self.gun = g4.G4ParticleGun(1)
            self.gun.SetParticleDefinition(g4.G4Proton.ProtonDefinition())
            self.gun.SetParticleEnergy(113*g4.MeV)
            self.gun.SetParticlePosition(g4.G4ThreeVector(0, 0, -(LENGTH_CM/2 + .01)*g4.cm))
            self.gun.SetParticleMomentumDirection(g4.G4ThreeVector(0, 0, 1))

        def GeneratePrimaries(self, event):
            if args.beam == "disk":
                radius = RADIUS_CM*g4.cm*math.sqrt(g4.G4UniformRand())
                phi = 2*math.pi*g4.G4UniformRand()
                self.gun.SetParticlePosition(g4.G4ThreeVector(radius*math.cos(phi), radius*math.sin(phi),
                                                             -(LENGTH_CM/2 + .01)*g4.cm))
            self.gun.GeneratePrimaryVertex(event)

    class Accumulator(g4.G4UserEventAction):
        def __init__(self):
            super().__init__()
            self.events = 0
            self.sums = Counter()
            self.squares = Counter()
            self.current = Counter()
            self.seen_tracks = set()
            self.escape = Counter()

        def BeginOfEventAction(self, event):
            self.current.clear()
            self.seen_tracks.clear()

        def EndOfEventAction(self, event):
            self.events += 1
            self.sums.update(self.current)
            self.squares.update({k: v*v for k, v in self.current.items()})

    class Steps(g4.G4UserSteppingAction):
        def __init__(self, acc):
            super().__init__()
            self.acc = acc

        def UserSteppingAction(self, step):
            pre, post = step.GetPreStepPoint(), step.GetPostStepPoint()
            if pre.GetMaterial().GetName() != "BenchmarkCarbon":
                return
            self.acc.current["edep_mev"] += step.GetTotalEnergyDeposit()/g4.MeV
            if post.GetStepStatus() != g4.G4StepStatus.fGeomBoundary:
                return
            track = step.GetTrack()
            tid = track.GetTrackID()
            if tid in self.acc.seen_tracks:
                return
            self.acc.seen_tracks.add(tid)  # first escape; the surrounding world is vacuum
            energy = post.GetKineticEnergy()/g4.MeV
            particle = track.GetParticleDefinition().GetParticleName()
            z = post.GetPosition().z / g4.cm
            half = LENGTH_CM/2
            exit_face = "back" if z >= half-1e-6 else "front" if z <= -half+1e-6 else "side"
            key = (exit_face, "primary" if track.GetParentID() == 0 else "secondary", particle)
            self.acc.escape[*key, "count"] += 1
            self.acc.escape[*key, "kinetic_mev"] += energy
            if particle != "neutron":
                return
            self.acc.current["all_escaping_neutrons"] += 1
            self.acc.current["escaping_neutron_kinetic_mev"] += energy
            theta = math.degrees(math.acos(max(-1., min(1., post.GetMomentumDirection().z))))
            b = bisect_right(EDGES, energy) - 1
            if not (0 <= b < len(EDGES) - 1):
                self.acc.current["out_of_energy_grid"] += 1
                return
            for i, angle in enumerate(ANGLES):
                if abs(theta - angle) < args.half_angle:
                    self.acc.current[i, b] += 1
                    break

    g4.HepRandom.setTheSeed(args.seed)
    run = g4.G4RunManager()
    run.SetVerboseLevel(0)
    run.SetUserInitialization(Detector())
    physics = getattr(g4, args.physics)()
    run.SetUserInitialization(physics)
    run.Initialize()
    acc = Accumulator()
    run.SetUserAction(Beam())
    run.SetUserAction(acc)
    run.SetUserAction(Steps(acc))
    run.BeamOn(args.events)
    if acc.events != args.events:
        raise RuntimeError(f"Only {acc.events} primaries finished")
    spectra = []
    for i, angle in enumerate(ANGLES):
        sa = 2*math.pi*(math.cos(math.radians(angle-args.half_angle))
                        - math.cos(math.radians(angle+args.half_angle)))
        for b, (low, high) in enumerate(zip(EDGES, EDGES[1:])):
            n = acc.sums[i, b]
            m, err = mean_se(n, acc.squares[i, b], args.events)
            spectra.append(dict(theta_deg=angle, solid_angle_sr=sa, low_mev=low, high_mev=high,
                                neutrons=n, yield_per_primary_sr_mev=m/(sa*(high-low)),
                                sample_se_per_primary_sr_mev=err/(sa*(high-low))))
    scalars = {}
    for key in ("edep_mev", "all_escaping_neutrons", "escaping_neutron_kinetic_mev", "out_of_energy_grid"):
        m, err = mean_se(acc.sums[key], acc.squares[key], args.events)
        scalars[key] = {"per_primary": m, "sample_se": err}
    version = getattr(g4, "G4Version", None)
    if not version:
        version = str(run.GetVersionString()) if hasattr(run, "GetVersionString") else "see run banner"
    escapes = [dict(face=a, origin=b, particle=c, quantity=d, per_primary=v/args.events)
               for (a,b,c,d),v in sorted(acc.escape.items())]
    out = dict(escape=escapes, events=args.events, seed=args.seed, geant4=str(version), physics=args.physics,
               source="113 MeV monoenergetic, parallel proton beam; vacuum world", beam=args.beam,
               beam_radius_cm=RADIUS_CM if args.beam == "disk" else 0.,
               radius_cm=RADIUS_CM, length_cm=LENGTH_CM, density_g_cm3=density,
               density_case=args.density, polar_half_angle_deg=args.half_angle, scalars=scalars, spectra=spectra)
    args.output.write_text(json.dumps(out, indent=2, allow_nan=False, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
