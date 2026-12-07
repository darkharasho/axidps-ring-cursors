# Ring cursors

A cursor pack for AxiDPS: a ring with a see-through tinted fill, a soft glow and a white square in the middle and a dot in the middle, so you can always find your cursor in a busy fight. It comes in six colours: white, yellow, cyan, red, green and magenta. Each has a dark edge, so it shows on bright and dark ground alike.

![The six ring cursors on dark and light ground](media/preview.png)

## Use it

1. Get **Ring cursors** from the Marketplace in the AxiDPS hub (Marketplace → Cursors) and turn it on.
2. Open the **Cursors** page in the hub. The six rings are listed under Ring cursors.
3. Pick one for each cursor you want to change, and choose a size.

The click point is the dot in the middle. Each cursor has sharp images at 32, 48, 64, 96 and 128 pixels.

This pack runs no code: it only brings cursor images.

## Make your own colours

`tools/make-cursors.py` draws every cursor and the preview image (Python 3, nothing to install). Add a colour to `COLOURS`, run it, and list the new file in `axidps-plugin.json`.
