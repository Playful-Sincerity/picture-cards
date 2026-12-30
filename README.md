<p align="center"><img src="images/hero.svg" alt="Three cheerful robots named Claude Code, Codex and Antigravity, drawing. Antigravity has let go of its crayon, and it floats." width="100%"></p>

Your coding agent does its work and thinking as usual. Then, instead of a wall of text, it hands you one small picture with the answer in it.

One Python file. No dependencies, and it sends nothing anywhere.

<table>
<tr>
<td width="50%"><img width="420" src="images/before-after.svg" alt="A tired page of text on the left. On the right, a happy sun saying: It was a typo."></td>
<td width="50%"><img width="420" src="images/bug.svg" alt="A ladybug holding a steaming mug. Found the bug. Lovely fellow, actually. He's been living in the date picker since March."></td>
</tr>
<tr>
<td width="50%"><img width="420" src="images/octopus.svg" alt="An octopus holding up six green ticks. 6 of 8 pass. The other two are holding each other. Give them a minute."></td>
<td width="50%"><img width="420" src="images/die.svg" alt="A sad die walking away with a suitcase. No dice, then. He gave two weeks' notice. We rolled him for it."></td>
</tr>
<tr>
<td width="50%"><img width="420" src="images/peas.svg" alt="Four peas in a pod. Peas: updated. The third one is the sincere one."></td>
<td width="50%"><img width="420" src="images/quiet.svg" alt="A single candle in the dark. That sounds hard. No joke in this one. I'm here."></td>
</tr>
</table>

Those are drawn for this page to show the range. This one is real. We asked Codex why cats knock things off tables, and it answered:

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
