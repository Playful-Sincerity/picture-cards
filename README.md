<p align="center"><img src="images/hero.svg" alt="Three cheerful robots named Claude Code, Codex and Antigravity, drawing. Antigravity has let go of its crayon, and it floats." width="100%"></p>

**This is how your coding agent talks to you, right in the chat.** You type to it like you always do. It does its work and thinking as usual. Then, instead of a wall of text, its reply is a picture with the answer in it.

<p align="center"><img src="images/chat.png" width="640" alt="A chat window. You ask: did you find the bug in the date picker? Your agent looked through the code, fixed it, then replied with a drawing of a ladybug holding a steaming mug: Found the bug. Lovely fellow, actually. He's been living in the date picker since March."></p>

There's no separate app and nothing to open. The drawing *is* the message, and you just answer it.

One Python file. No dependencies, and it sends nothing anywhere.

## What it says to you

Sometimes it's a joke. Sometimes it's a diagram of something hard, a screen you're designing together, or just a candle.

<table>
<tr>
<td width="50%"><img width="420" src="images/loop-or-screw.png" alt="Two faces look at a flat loop from opposite sides. One says clockwise, the other says no, anti. Then they look at a screw shape from both ends and agree it is right-handed. Awkward silence."></td>
<td width="50%"><img width="420" src="images/octopus.svg" alt="An octopus holding up six green ticks. 6 of 8 pass. The other two are holding each other. Give them a minute."></td>
</tr>
<tr>
<td width="50%"><img width="420" src="images/ask-to-share.png" alt="Screens for taking turns to share a screen on a call. Sam asks, Maya answers from another app, and Sam gets 30 seconds to start."></td>
<td width="50%"><img width="420" src="images/twist-in-time.png" alt="A ring of places stacked up through time. The tallest stack traces a spiral, one lap one way or one lap the other. In a single frozen moment there is no way to tell which."></td>
</tr>
<tr>
<td width="50%"><img width="420" src="images/die.svg" alt="A sad die walking away with a suitcase. No dice, then. He gave two weeks' notice. We rolled him for it."></td>
<td width="50%"><img width="420" src="images/twist-around-a-torus.png" alt="A torus with eight lines leaving it, each covered in small slanted marks. The same eight twists are close together on the near circle and spread out on the far one."></td>
</tr>
<tr>
<td width="50%"><img width="420" src="images/charge-in-whole-turns.png" alt="Three rings of different sizes, each counting one turn. Below, a grid adds up thirds for two up quarks and a down quark, and every axis comes to one third."></td>
<td width="50%"><img width="420" src="images/haircut-or-corset.png" alt="Haircut, or corset? A video picture can have its sides cut off, and the face stays the same, or be squeezed. The squeezed face says: I had plans for those cheeks."></td>
</tr>
<tr>
<td width="50%"><img width="420" src="images/peas.svg" alt="Four peas in a pod. Peas: updated. The third one is the sincere one."></td>
<td width="50%"><img width="420" src="images/doors-open.png" alt="A clock points to a circle of smiling faces with one empty seat marked you. Done! It starts, they can go in. Your seat's saved."></td>
</tr>
<tr>
<td width="50%"><img width="420" src="images/before-after.svg" alt="A tired page of text on the left. On the right, a happy sun saying: It was a typo."></td>
<td width="50%"><img width="420" src="images/quiet.svg" alt="A single candle in the dark. That sounds hard. No joke in this one. I'm here."></td>
</tr>
</table>

**The physics and app drawings are real replies** from our own chats, cropped to the drawing. The physics is ideas we're playing with, not settled science. The app is one for meeting in circles on video. The chat window and the others were drawn for this page.

Here's a real one from Codex too. We asked why cats knock things off tables, and it answered:

<p align="center"><img src="images/codex-cat.png" width="520" alt="An orange cat swats a pen off a table while someone offstage yells BEANS! First the pen moves. Then you do. Cats explore with their paws. A rolling pen can trigger the urge to chase, just like a mouse. If you come running, your attention can reward the swat, too."></p>

## Get it

**The easy way:** give [`picture-cards.py`](picture-cards.py) to your agent and say *"Help me install this."* The instructions for the agent are inside the file.

**The other easy way:** paste this into your terminal. It downloads the file, then installs it for whichever of the three apps it finds.

```bash
curl -fsSL -o ~/Downloads/picture-cards.py https://raw.githubusercontent.com/Playful-Sincerity/picture-cards/main/picture-cards.py && python3 ~/Downloads/picture-cards.py install
```

To pick your apps, add their names at the end: `claude`, `codex`, `antigravity`.

Start a new conversation in the app and say hello. Codex asks you to approve new hooks first, under **Settings > Hooks**.

It backs up your settings before touching them and leaves your other hooks alone.

## Change your mind

```bash
python3 ~/Downloads/picture-cards.py off
```

`on` brings it back, `uninstall` removes it, and `status` tells you where things stand. Add an app's name to do it for just that one.

## How it works

Each time you send a message, a small hook slips your agent a note: *speak in pictures, mean what you say, play when they play, go quiet when it's heavy.* The note is plain English near the top of the file, so make it yours.

| App | How the picture gets drawn |
|---|---|
| Claude Code, desktop app | Its built-in drawing tool |
| Codex, desktop app | A small HTML file, shown in the reply |
| Antigravity, desktop app | A small HTML file, shown in the reply |

In a terminal it stays out of the way.

**How sure are we?** Claude Code is the one we use every day, on a Mac. Codex and Antigravity are new. The cat up there came from a real Codex model, but we haven't yet seen a card appear inside either of those two apps. If you try one, [tell us what happened](https://github.com/Playful-Sincerity/picture-cards/issues).

## What it costs

A few hundred extra words of context with each message, plus the drawing, so it uses somewhat more of your plan. Replies take a little longer too, because someone has to hold the crayon.

## License

[MIT No Attribution](LICENSE). Use it, change it, sell it, no credit needed.

Made by Wisdom Happy and PD, the Playful Sincerity Digital Core.
