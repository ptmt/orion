# Visual storytelling · How a prop takes on a second meaning

[Handbook](README.md) · [Camera](camera.md) · [Sound](sound.md)

On a first viewing, you might see a bolt in perfect detail and still have no idea what it holds together. As you storyboard, ask yourself, **“Which two things does the audience need to see together at least once?”**

## Give viewers enough clues to work it out

In [Helen Walters’s account of Andrew Stanton’s TED talk](https://blog.ted.com/my-life-in-story-backwards-andrew-stanton-at-ted2012/), Stanton describes how the opening makes a promise that keeps the audience watching. Part of the pleasure comes from putting the clues together yourself. As Stanton puts it, “Don’t give them 4. Give them 2+2.”

Write down what you want the viewer to conclude, then cover it with a finger. Are there enough clues left on the page?

### The A07 shield sector · The first ten seconds

[V11 excerpt](../../references/Orion-shield-v11.mp4) · [Four stages of the move](../../renders/voyage11/sector.jpg) · [Engineering section](../../renders/voyage11/A07.png)

| What the viewer can say | What to put in frame | What stays hidden |
|---|---|---|
| “They’re assembling a huge shield.” | A wide shot with people for scale | Which part comes off |
| “They’re working on one of those plates.” | The seam between A07 and A06, a row of identical fasteners, and one tool | Where the threads engage |
| “The tool pulls away and the bolt stays put.” | The tool’s path as it withdraws, then the exposed bolt head and washer | What lies behind the opaque plate |

**Try this in the next setup.** Before the tool makes contact, show the edge of the neighboring seat while it’s still empty. Find an angle that shows both the end face of the installed sector and the carrier extending beyond it to the exposed seat. Lead the eye along the row of fasteners toward A07. Let the approaching socket finish the move. This requires a version of the assembly model with one seat exposed. Check the installation order first.

If the story only needs us to know that the sector can be replaced, a wide view of the joint will do. If we need to see what the bolt threads into, show the carrier. Moving closer to the bolt head still leaves the threads hidden.

In the [model](../emergency/sector.py), one turn advances the bolt 3.5 mm along its axis. The tool and bolt turn together on Blender frames 17–49. The tool withdraws on frames 54–79. Keep the single turn even if the sound effect runs longer. [Strength and preload calculations remain open](../emergency/README.md).

## Keep one detail and change its context

In his [analysis of *Die Hard*](https://www.davidbordwell.net/blog/2023/12/04/die-hard-revived-an-entry-revisited/), David Bordwell traces connections between details in different scenes. An ordinary item from a holiday celebration, for instance, comes in handy in the climax. When choosing a prop, ask what the character needed it for **before** the writer needed it.

### Two Taps · An alternate screenplay

In [*Two Taps*](../../plot/screenplay.md), Ilya has an everyday way of answering Mara at the table. He taps his spoon twice. Later, a recording shows the same moment from a different angle. Try developing this in three stages.

- **Recognition.** The first time, keep the edge of the tray, the spoon, and the movement of Ilya’s wrist in frame. Give the audience a chance to connect the sound to him.
- **Discovery.** In the recording, keep the rhythm of the taps and reveal the whole table. Now we can see who else had time to react. For an exact repeat, shoot one take with two cameras.
- **Absence.** When Mara eats alone, let her gesture hang for exactly as long as Ilya’s reply used to take. Give viewers time to remember the sound themselves before you consider cutting back to the recording.

In this version all four crew members sit at the table. In V11 they’re on different decks. We can reuse the idea of repetition. Footage of everyone collapsing together would contradict the events of V11.

### The med bay · Using repetition in V11

Mara wears a distinctive orange sleeve. In the workshop we see it as she tries to straighten up. At berth B1 we see machinery working beside it. Keep part of the sleeve in the shot with the tube, then cut to her face. That gives the audience a chance to recognize Mara before she opens her eyes.

**Check the result.** Pause on `lineB1`. Ask whose arm it is and how the viewer knows. If it’s just a guess, make the familiar clothing or the position of the berth easier to see in the wide shot. If the viewer is sure all four have woken up, find the shot that made that promise.
