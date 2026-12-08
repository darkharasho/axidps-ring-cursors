# Ring cursors

A cursor pack for AxiDPS that turns every game cursor into a ring, so you can always find your cursor in a busy fight. Each ring has a thick coloured edge, a tinted see-through fill, a tiny white point in the middle, a thin dark outline and a soft glow, so it shows on bright and dark ground alike.

The ring colour tells you what the cursor does:

- **Red:** Attack, Target.
- **Green:** Friendly, Rotate friendly.
- **Gold:** Interact, Talk, Inspect, Hand, Grab, Split, Spirit.
- **Blue:** Spirit blue.
- **Grey and dimmed:** Interact off, Grab off, Target off.
- **White:** Text, the four resize cursors, Rotate, Brush, Dropper.

Text has a small I-beam in the ring, and each resize cursor has a small double arrow pointing the way it resizes.

The pointer comes in six colours you can pick between: white, yellow, cyan, red, green and magenta.

## Use it

1. Get **Ring cursors** from the Marketplace in the AxiDPS hub (Marketplace → Cursors) and turn it on.
2. Open the **Cursors** page in the hub and choose the Ring cursors set. Every cursor it covers changes at once.
3. Pick a pointer colour and a size.

The click point is the centre of the ring. Each cursor has sharp images at 32, 48, 64, 96 and 128 pixels.

This pack runs no code: it only brings cursor images.

## Make your own colours

`tools/make-cursors.py` draws every cursor (Python 3, nothing to install). Add a colour to `POINTERS` for another pointer colour, or change the colour of a cursor in `CURSORS`, run it, and list any new file in `axidps-plugin.json`.
