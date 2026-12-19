# Orion’s windows and exterior cameras

[Watch the interior trial](../references/Orion-Habitat-Tour.mp4) · [H2 baseline](habitat-h2.md) · [Validation tasks](roadmap.md#crew-views-and-exterior-maintenance)

The crew should be able to lose the view without losing control of the ship. The trial separates the computers that fly Orion, the cameras that inspect it and the panels that give the rooms a horizon. It assumes no new viewing ports through the pressure shell, fluid sleeve or shelter.

![Three desks overlooking a simulated lake on D1](evidence/habitat-h2/focus.jpg)

## A workday aboard

On D1 three crew can concentrate at separate desks. A fourth can work from a cabin. Personal computers connect wirelessly for routine work and plug into a wired dock for critical commands. Flight computers run the ship independently. If the crew network fails, a covered terminal gives direct access to essential functions. Test separate power and data routes to terminals on D1, D4 and D6. The tour shows only the D1 cover.

A recessed display can show a **live** camera with its location and image age, an **enhanced** view with processing identified, a **simulated** landscape or nothing. If a feed stalls, mark it stale immediately on detection and show the last capture time. Never silently substitute scenery for a lost feed. Keep emergency lighting and alarms independent of the panels.

The [tour set](../film/shots/habitat_fit.py) uses two static, procedurally drawn scenes marked SIM. The lake spans the D1 desks, hangs above each D2 bunk and fills the wall above the D3 sofa. D5 faces an orbital horizon. D4 keeps its medical equipment clear. On D6 the bench holds three sample camera cartridges and an optics tester. A display can share a feed with other rooms, so the number of windows does not determine the camera count.

## What must the cameras see?

Start with **48 fixed cameras** on the [115 m reference hull](r5-split-layout.md). This is a placement experiment. The tour does not model the exterior installation.

| Region | Trial count | What to resolve |
|---|---:|---|
| Shield perimeter | 8 | Rear seams, sector attachments and crawler access inside the protected envelope |
| Habitat | 8 | Hatches, docks and overlapping outward views |
| Tank bays and frame | 12 | Connections, rail junctions and leaks on both sides of the frame |
| Radiators | 8 | Panel roots and thermal anomalies with a panel deployed or isolated |
| Aft machinery | 8 | Mounts and service interfaces from outside the exhaust keep-out zone |
| Astronomy | 4 | Unobstructed sky fields away from hot machinery |
| **Total** | **48** | **44 service and general views plus four science instruments** |

Use a common grapple, latch, power and data interface for service cartridges. Optical covers, shutters and sensors may differ. Budget science instruments separately. Neither the sky cameras nor a stitched panorama establishes forward hazard detection at 0.50c.

## A camera fails

Route the neighboring view to the operator. Send a rail-mounted inspector to distinguish a dirty cover from a failed camera or bus. A service robot anchors beside the socket, isolates power, retains the old cartridge, fits the spare and checks its view against a known target. Return the failed unit to D6 through a proposed transfer lock. The lock, external docks, spare caches and rail network still need space and mass allocations.

Try **14 robots** for the first maintenance simulation. Six inspectors (four available, two reserve), five manipulators (three plus two) and three heavy units (two plus one) allow a two-machine lift with one heavy unit unavailable. Keep one inspector on patrol initially. Compare this with dispatch on demand while fixed sensors monitor continuously. A count of available robots says little about how quickly they can reach an isolated bay.

During powered flight use positive attachments for travel and tool reactions. At cruise keep the entire robot, payload and path inside the protected envelope. Investigate shield sector replacement from behind with a second layer covering the opening. Until a protected exchange is demonstrated, count exposed front-face damage as inaccessible. Do not credit the fleet with restoring that protection.
