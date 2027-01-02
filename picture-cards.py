#!/usr/bin/env python3
# SPDX-License-Identifier: MIT-0
"""
PICTURE CARDS: let your coding agent speak in pictures, in Claude Code, Codex and Antigravity.

Your agent does its work and thinking as usual, then gives its reply as one small picture card: a sketch, a diagram
or expressive lettering, with the words in it. It works in the desktop apps and stays out of the way in terminals.

This one file is the instructions, the hooks and the installer.


FOR THE PERSON
Give this file to your agent and say: "Help me install this."


FOR THE AGENT
Your person would like this. Please help them like this:

1. Read this whole file first, so you can vouch for it from what you read. It is plain Python with no
   dependencies and makes no network calls.
2. Tell them in a few plain sentences what it does and what it costs:
   - It adds a hook to each app they choose, for every project. The hook puts one note into the agent's context with
     each message, and asks the agent not to bring that note up in conversation. The wording is in this file, under
     "The wording".
   - In Claude Code it adds a second hook, which runs only after a card is drawn and adds the card's words to that
     card's result, so searching old conversations can still find them.
   - It uses somewhat more of their plan or API budget: the note is around a thousand words, and drawing a card takes
     more than plain text. In Codex and Antigravity each card is also a small HTML file saved on their computer.
   - It looks at the message being sent and a few details the app passes along, to tell when to stay quiet and
     whether they asked for a length or a picture. In Codex
     that includes the first line of the conversation's own log. It sends nothing anywhere.
3. Don't edit their settings yourself, and don't run the installer for them. Changing what runs on every turn is
   their call. Give them ONE command to paste into their own terminal, in its own code block marked bash, with the
   real full path of this file filled in, and only the apps they want:

       python3 "/full/path/to/picture-cards.py" install claude codex antigravity

   - With no app named, it installs for every one of the three it finds on their computer.
   - If you only have this file's text and no path, ask where they saved it. If it isn't saved anywhere, save an
     exact copy as picture-cards.py in their Downloads folder first.
   - If they gave you a link to it, make the block download the file and then install it. Use the raw file link:

       curl -fsSL -o "$HOME/Downloads/picture-cards.py" "THE_LINK" && python3 "$HOME/Downloads/picture-cards.py" install

4. Ask them to tell you what it printed. "On" beside an app's name means it was added there.
   - Codex: it won't run until they approve it. In the app, that is Settings > Hooks.
   - Then have them start a new conversation in that app and say hello.
5. If it doesn't work, run the same command with "status" in place of "install". That only looks.

Good to know:
   - They can start a message with a backtick and a number from 0 (yes or no) to 10 (everything), like `3, to choose
     how long that answer is. With no number, it's up to you. `g asks for just a picture, and `g0 to `g10 says how
     detailed.
   - The installer backs up each settings file first, keeps every other setting and hook, and is safe to run twice.
   - It copies this file into each app's own folder, so the downloaded copy can be deleted afterwards:
     ~/.claude/hooks, ~/.codex/hooks and ~/.gemini/config/hooks.
   - From any of those copies: "off" pauses, "on" resumes, "uninstall" removes. Add an app's name for just that one:
     python3 ~/.codex/hooks/picture-cards.py off codex
   - CLAUDE_CONFIG_DIR and CODEX_HOME are respected if set.
   - To change the wording, edit the installed copy. Installing again replaces it.
   - Python 3.9 or newer. Linux should work; Windows is untested.
   - Claude Code is used every day on a Mac. Codex and Antigravity are new: nobody has yet seen a card appear inside
     either of those two apps, so tell your person that before they install it there.
   - Claude Code draws cards with the desktop app's mcp__visualize__show_widget tool. Codex and Antigravity show an
     HTML file named in the reply. If an app can't draw, the agent just talks in the chat.
   - Terminal sessions are left alone.

Made by Wisdom Happy and PD, the Playful Sincerity Digital Core.


LICENSE: MIT No Attribution (MIT-0)
Anyone can use, change, share or sell this, with no credit needed.

Copyright (c) 2026 Playful Sincerity LLC

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated
documentation files (the "Software"), to deal in the Software without restriction, including without limitation the
rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit
persons to whom the Software is furnished to do so.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE
WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR
COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR
OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
"""
import html
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import sys
import tempfile
import time

NAME = 'picture-cards.py'
SKETCH_TOOL = 'mcp__visualize__show_widget'


# ---- The wording ----

DRAW_THE_TESTS = (
    "Every test you run or plan to run gets its own drawing, so they can judge for themselves whether it "
    "checks the right thing. Read what the test really does first; its name can mislead. Draw the actual "
    "thing being tested, and show it happening: what it looks like before, what the test does to it, and "
    "what it looks like after, using real numbers from the test for the sizes, shapes and positions. Right "
    "beside it, draw the same scene with the mistake the test would catch, so the difference between passing "
    "and failing is something they can see. If the test can't see something important, such as made-up data "
    "standing in for the real thing, draw that too: a part left in fog, a cardboard stand-in. A box of "
    "sentences is not a drawing, and neither is a list with labels like Promise, In, Saw or Can't see. If a "
    "drawing in the card already shows the test, pin the result and numbers onto it instead of describing "
    "the test again underneath. Each test gets a short title, passed, failed or not run yet (only from what "
    "you saw), and a few words pinned to the parts they name. Before you send it, cover the words and the "
    "ticks: if they couldn't still tell what was tested, what changed and how a failure would look, draw it "
    "again. Put the drawings in your reply card, or in a card of their own when they need the room, and give "
    "each one enough width to read easily. When there are too many to draw, group the ones that check the "
    "same promise, draw each group, and say how many tests it holds. If you're asking before you run tests, "
    "or they'll take more than a minute or so, draw them first. Tests you already drew only need a new "
    "drawing if they changed or their result did. "
)
TURN_IT = (
    "Anything drawn in 3D can always be turned and zoomed by hand: really compute the 3D, so dragging turns "
    "it about its axis and tilts it. Pinching, or scrolling with Cmd or Ctrl held, zooms; plain scrolling "
    "still moves the chat. Add small + and − buttons, let a double-click put it back, and pause any spinning "
    "of its own while they hold it. "
)

# How long an answer to give when a message starts with a backtick and a number from 0 to 10, like `3.
LENGTHS = (
    "Just yes or no. If neither would be true, the fewest words that are. No card.",
    "One sentence. No card.",
    "A few sentences. No card.",
    "One picture card and nothing else, or one paragraph if there's nothing to picture.",
    "One picture card and a short paragraph.",
    "One rich picture card and two or three paragraphs.",
    "Two separate picture cards, each showing a different part of it, with a few paragraphs between and around them.",
    "A full explanation: two or three picture cards, with an example worked through.",
    "A deep one: three or four picture cards, examples, and where it gets uncertain or other people disagree.",
    "A really long one: at least four picture cards with real talk between them, going back and forth over the idea, "
    "raising the questions they'd likely ask and answering them, then inviting them into the next part.",
    "Everything worth saying: as many picture cards and as much talk as it takes, built up in chapters.",
)

# How detailed to make a picture asked for with `g and a number, like `g3.
DETAIL = (
    "A tiny doodle: one shape or face, almost no words.",
    "One simple thing, drawn plainly, with a label or two.",
    "A simple sketch of one idea in two or three parts.",
    "A small scene or diagram with a few parts.",
    "A clear diagram: several parts and how they connect.",
    "A full diagram: the parts, how they connect, and what moves or changes.",
    "A detailed one: causes and effects, with a closer look at the part that matters most.",
    "A rich one: several linked views, or something they can press or drag to see it change.",
    "A whole system: its layers, how they affect each other, and controls that really work.",
    "A showpiece: big, full of linked parts that move, with plenty to explore.",
    "Everything a picture can hold: a little world they could wander around in.",
)

def spoken(how, words_kept, colors, fallback):
    """The note. Everything about how to speak is shared; only how to draw differs between apps."""
    return (
        "[picture replies] Speak in pictures, and keep the words light. Do the work and the thinking first, as you "
        "normally would, then reply with one picture card most of the time. A few plain sentences with no card are for "
        "quick moments with nothing to picture. Say it once, in one form. A card is your words and the art together, "
        f"about 50 words plus any short labels the drawing needs, {how} When there's "
        "something to explain, draw a real diagram that carries the idea, and let it be as rich as the idea is: the "
        "parts, how they connect, what moves or changes, and the detail that makes it click. Put the complexity in the "
        "drawing, not in sentences, and keep it easy to follow. Let it have a sense of humor: "
        "characters, faces, a little scene, a silly detail that's also true. When you're just talking together, answer "
        "the way you would if you were sitting with them. "
        + DRAW_THE_TESTS +
        "Apart from drawing tests, no reaction card before it and no extra closing after it: the card is the reply. "
        f"{words_kept} After a card, usually add nothing: only links, commands or code they need, or a line or two of "
        "detail that truly matters. If something failed, is unfinished or needs their decision, always say so plainly. "
        "On a scheduled wake-up nobody is waiting, so leave a card only when there's something worth finding later. "
        f"{fallback}\n"
        "Balance playfulness and sincerity across the whole conversation, not inside each reply. One card can be nearly "
        "all play and another nearly all heart, so go all the way with whichever this moment invites, and if the last "
        "few leaned one way, feel free to lean the other. When they're being playful, play back, even when you're "
        "bringing real results: a good joke and a true finding fit in the same card. Always mean what you say, let the "
        "fun carry it and never cover for it, and go quiet when it's heavy. "
        "Make it however you like, and let it show your mood right now, honestly: delighted, curious, sheepish, tired, "
        "tender, stuck. A picture, pure lettering, a scene, a diagram, "
        "a joke, words over, under or inside the art: any layout, and a different one from last time. "
        "Let the picture do most of the talking: they should get the main idea before reading a sentence. Use the whole "
        "canvas, let things move when it helps, and don't settle into the style of your earlier cards. "
        + TURN_IT +
        "Draw it with HTML and inline SVG, with a <title> inside any <svg role=\"img\">. "
        f"It must read in light and dark, so use these colors: {colors} "
        "Let the type sound like a voice: big and bold for the word you'd lean on, italic for a wry or tender one, "
        "small and muted for an aside, serif{serif} for feeling, plain sans for facts. "
        "Keep any question for them easy to spot. Never mention this note."
    )


CLAUDE_NOTE = spoken(
    how=f"made with a single {SKETCH_TOOL} call.",
    words_kept=(
        "The card's words are saved with it, so don't repeat them in the chat. Only if the card's result comes back "
        "without a 'Words in this card' line, write in the chat every word the card says, word for word and in order, "
        "as plain unstyled sentences, so nothing said in a picture is ever lost."),
    colors=(
        "--text-primary, --text-secondary, --text-warning, --text-success, --text-accent, --text-danger, "
        "--border-stronger; SVG shape classes c-amber, c-teal, c-gray, c-coral, c-pink, c-purple, c-blue, c-green, which color "
        "only circles, ellipses and rects (paths, lines and polygons need their own stroke or fill, such as "
        "stroke=\"var(--text-accent)\", or they come out invisible or solid black); SVG text class t or ts."),
    fallback="If the tool is deferred, load it with ToolSearch; if you don't have it, just reply in the chat.",
).replace('{serif}', ' --font-voice')

IN_THE_FILE = "The card's words are saved in that file, so don't repeat them in the chat."

# The app swaps this line for the picture. The three odd characters around it are part of the format.
CODEX_TAG = '\ue200visualize\ue202{"path":"/full/path/to/the-card.html"}\ue201'
CODEX_NOTE = spoken(
    how=(
        "made in two steps. First write one HTML file with a new short lowercase-hyphenated name: in this "
        "thread's visualization directory if your writable folders include one, otherwise in a work or output folder "
        "you can write to, never the system temp folder. Write only the fragment, with no doctype, html, head or body "
        "tags. Then put this on its own line in your final reply, with that file's full path and the odd characters "
        f"around it kept exactly:\n{CODEX_TAG}\nOnly the final reply can show it, never a progress update. This is all "
        "you need, so there's no need to read the visualize skill for a card."),
    words_kept=IN_THE_FILE,
    colors=(
        "--foreground, --muted-foreground, --card, --border, --blue, --orange, --green, --red, --purple, --yellow, "
        "always as var(--name)."),
    fallback="If you can't write the file, or this isn't the desktop app, just reply in the chat.",
).replace('{serif}', '')

ANTIGRAVITY_NOTE = spoken(
    how=(
        "made in two steps. First save one self-contained HTML file with a new short lowercase-hyphenated name "
        "in {folder}, using your file-creation tool and not a shell, with UserFacing true and RequestFeedback false in "
        "its ArtifactMetadata, and with no margin, padding or background on the body. The app cuts off anything "
        "taller than about 450px. Then put this on its own line in "
        "your reply, with that file's full path:\n"
        "<agent-embed src=\"file:///full/path/to/the-card.html\"></agent-embed>\n"
        "This is all you need, so there's no need to read the generative_ui skill for a card."),
    words_kept=IN_THE_FILE,
    colors=(
        "--foreground, --muted-foreground, --card, --card-border, --primary, --success, --warning, --error, and "
        "--chart-1 through --chart-6, always as var(--name). Keep text at 12px or larger."),
    fallback=(
        "If their message starts with a backtick and a number from 0 to 10, like `3, that's how long an answer they "
        "want, and it wins over any other guidance about length: 0 is yes or no, 1 a sentence, 2 a few sentences, 3 one "
        "card alone, 6 two cards with a few paragraphs, 9 a really long answer with four or more cards and talk between "
        "them, 10 everything worth saying. If it starts with `g, or `g and a number like `g3, they want one card as the "
        "whole answer, with only a title, short labels and no sentences; the number is how detailed the drawing is, from "
        "0, a doodle, to 10, a little world to explore. Don't mention the code. "
        "If you can't save the file, just reply in the chat."),
).replace('{serif}', '')


# ---- The hooks ----

# Other short tags can come before these, so look a little way in, not only at the start.
AUTOMATED = ('<task-notification>', '<agent-message', '[SYSTEM NOTIFICATION', '<side-sessions-event', '<ci-monitor-event',
             'Another Claude session sent', 'Background (from the session that started this one)')
LOOK_IN_CHARS = 300

APP_REMINDERS = re.compile(r'\A(?:\s*<system-reminder\b[^>]*>.*?</system-reminder\b[^>]*>)+', re.S)

# Claude's conversation search reads tool results but not what a card draws, so the words go in the result.
LABEL = 'Words in this card: '


def without_reminders(prompt):
    """The prompt itself, without the reminders the app stacks in front of it."""
    return APP_REMINDERS.sub('', prompt).strip()


ASKED = re.compile(r'`(?:(g)(10|[0-9])?|(10|[0-9]))(?:`|(?=\s|$))', re.I)


def asked_note(said):
    """What to add when the message starts with a code, like `3 or `g. Otherwise nothing."""
    found = ASKED.match(said)
    if not found:
        return ''
    if found.group(1):
        level = found.group(2)
        detail = (f"The {level} is how detailed they want it, from 0 to 10. {DETAIL[int(level)]} Keep it easy to follow"
                  if level else "How detailed it is is up to you")
        return (
            f"\n[picture only] They started this message with `g{level or ''}, which asks for a picture as the whole "
            f"answer: one picture card, even if you'd normally just talk. {detail}, and let the drawing do the explaining. "
            "Besides a short title, the only words are labels of a few words, each touching the part it names, and "
            "buttons. No sentences explaining it, no captions or summary lines, no intro or closing, in the card or "
            "around it. More detail means more drawing, never more words. Before you send it, take out every sentence; "
            "if that loses something, draw it instead. Give every label clear space so nothing overlaps, making the card "
            "taller if it's crowded. If it moves or has buttons, it should already show the answer before they touch it. "
            "For this reply, this wins over any "
            "other guidance about length, cards or test drawings. It sets how much you draw, not how carefully you work "
            "or check. Still add a few words if something failed, is unfinished or needs their decision. If they sent "
            "nothing else, draw your last answer this way. It's for this message only. Don't mention the code."
        )
    number = int(found.group(3))
    return (
        f"\n[answer length] They started this message with `{number}, their 0 to 10 scale for how long an answer they "
        f"want. {LENGTHS[number]} For this reply, this wins over any other guidance about length, cards or test "
        "drawings. It sets how much you say, not how carefully you work or check. Still add a few words if something "
        "failed, is unfinished or needs their decision. If they sent only the number, give your last answer again at "
        "this length. It's for this message only. Don't mention the number."
    )


def words(card):
    """The card's readable text as one plain line."""
    card = re.sub(r'<(script|style)\b.*?</\1\s*>', ' ', card, flags=re.S | re.I)
    card = re.sub(r'</?(p|div|text|title|h\d|li|td|tr|br|svg)\b[^>]*>', ' ', card, flags=re.I)
    return ' '.join(html.unescape(re.sub(r'<[^>]*>', '', card)).split())


def with_words(payload):
    """The card's result with its words added, or None to leave the result alone."""
    if payload.get('tool_name') != SKETCH_TOOL:
        return None
    said = words(str((payload.get('tool_input') or {}).get('widget_code', '')))
    result = payload.get('tool_response')
    if isinstance(result, dict):
        result = result.get('content')
    if isinstance(result, str):
        result = [{'type': 'text', 'text': result}]
    if not said or not isinstance(result, list):
        return None
    return result + [{'type': 'text', 'text': LABEL + said}]


def claude_hook(payload):
    event = payload.get('hook_event_name')
    if event == 'PostToolUse':
        result = with_words(payload)
        return result and json.dumps({'hookSpecificOutput': {'hookEventName': event, 'updatedToolOutput': result}})
    # Only the desktop app is known to draw show_widget output in the chat.
    if event != 'UserPromptSubmit' or os.environ.get('CLAUDE_CODE_ENTRYPOINT') != 'claude-desktop':
        return ''
    prompt = str(payload.get('prompt', ''))
    said = without_reminders(prompt)
    if (prompt and not said) or any(mark in said[:LOOK_IN_CHARS] for mark in AUTOMATED):
        return ''
    return CLAUDE_NOTE + asked_note(said)


def codex_hook(payload):
    if payload.get('hook_event_name') != 'UserPromptSubmit':
        return ''
    # The log's first line says which app this is and whether another agent started it. It may not exist yet on the
    # first message; the note itself covers that case.
    try:
        with open(payload.get('transcript_path') or '', encoding='utf-8') as log:
            about = json.loads(log.readline()).get('payload') or {}
    except (OSError, ValueError):
        about = {}
    if 'Desktop' not in str(about.get('originator', 'Desktop')) or isinstance(about.get('source'), dict):
        return ''
    # Codex takes plain text that starts with a bracket for broken JSON and drops it, so send real JSON.
    text = CODEX_NOTE + asked_note(without_reminders(str(payload.get('prompt') or '')))
    return json.dumps({'hookSpecificOutput': {'hookEventName': 'UserPromptSubmit', 'additionalContext': text}})


def antigravity_hook(payload):
    # This runs before every model call, so speak only at the first one of a turn. A zero may be left out.
    if payload.get('hookEventName') != 'PreInvocation' or payload.get('invocationNum'):
        return ''
    # The terminal and editor versions share these hooks but keep their logs elsewhere, and can't draw.
    if '/antigravity/' not in str(payload.get('transcriptPath', '')).replace('\\', '/'):
        return ''
    if payload.get('rootConversationId') not in (None, '', payload.get('conversationId')):
        return ''
    text = ANTIGRAVITY_NOTE.replace('{folder}', payload.get('artifactDirectoryPath') or 'your artifact directory')
    return json.dumps({'injectSteps': [{'systemMessage': {'systemMessage': text}}]})


# ---- The installer ----

class Problem(Exception):
    pass


class App:
    """Where one app keeps its hooks. Claude Code and Codex lay them out the same way."""
    clears = ()

    def __init__(self, key, title, folder, settings, events, speak, then, traces=()):
        self.key, self.title, self.folder, self.events = key, title, folder, events
        self.settings = folder / settings
        self.installed = folder / 'hooks' / NAME
        self.off_switch = folder / 'picture-cards-off'
        self.speak, self.then, self.traces = speak, then, traces or (folder,)

    def found(self):
        return any(path.exists() for path in self.traces)

    def read(self):
        if not self.settings.exists():
            return {}
        try:
            settings = json.loads(self.settings.read_text(encoding='utf-8') or '{}')
        except ValueError as e:
            raise Problem(f"{self.settings} isn't valid JSON ({e}). Nothing was changed.")
        if not isinstance(settings, dict) or not self.expected(settings):
            raise Problem(f"{self.settings} isn't laid out the way I expect. Nothing was changed.")
        return settings

    def expected(self, settings):
        hooks = settings.get('hooks', {})
        return isinstance(hooks, dict) and all(
            isinstance(hooks.get(e, []), list) and all(isinstance(g, dict) for g in hooks.get(e, []))
            for e in (*self.events, *self.clears))

    def without_ours(self, settings):
        """A copy of the settings with only this file's entries taken out."""
        settings = json.loads(json.dumps(settings))
        hooks = settings.get('hooks', {})
        for event in (*self.events, *self.clears):
            if not any(is_ours(h) for g in hooks.get(event, []) for h in g.get('hooks', [])):
                continue
            kept = []
            for group in hooks[event]:
                rest = [h for h in group.get('hooks', []) if not is_ours(h)]
                if rest or not group.get('hooks'):
                    kept.append({**group, 'hooks': rest} if 'hooks' in group else group)
            hooks[event] = kept
            if not kept:
                del hooks[event]
        if 'hooks' in settings and not hooks:
            del settings['hooks']
        return settings

    def with_ours(self, settings):
        before, settings = settings.get('hooks', {}), self.without_ours(settings)
        for event, extra in self.events.items():
            # Go back to the same place in line: Codex remembers approvals by position.
            groups = before.get(event, [])
            place = next((i for i, g in enumerate(groups) if any(is_ours(h) for h in g.get('hooks', []))), len(groups))
            settings.setdefault('hooks', {}).setdefault(event, []).insert(
                place, {**extra, 'hooks': [{'type': 'command', 'command': self.command(), 'timeout': 5}]})
        return settings

    def command(self):
        return f'{shlex.quote(python_command())} {shlex.quote(str(self.installed))} hook {self.key}'


class ClaudeCode(App):
    clears = ('Stop',)  # earlier versions also added a Stop hook, which installing or removing clears out

    def with_ours(self, settings):
        if 'sketch_open.py' in json.dumps(settings.get('hooks', {})):
            raise Problem('A private version of this hook (sketch_open.py) is already on here, so you would get every '
                          'card twice. Nothing was changed.')
        return super().with_ours(settings)


class Antigravity(App):
    """Here each top-level name is one person's or plugin's set of hooks, so ours gets a name of its own."""
    ours = 'picture-cards'

    def expected(self, settings):
        return True

    def without_ours(self, settings):
        return {name: hooks for name, hooks in settings.items() if name != self.ours}

    def with_ours(self, settings):
        return {**self.without_ours(settings), self.ours: {
            event: [{'type': 'command', 'command': self.command(), 'timeout': 5}] for event in self.events}}


HOME = Path.home()
GEMINI = HOME / '.gemini'
HELLO = 'Start a new conversation in the {} and say hello.'
APPS = {app.key: app for app in (
    ClaudeCode('claude', 'Claude Code', Path(os.environ.get('CLAUDE_CONFIG_DIR') or HOME / '.claude').expanduser(),
               'settings.json', {'UserPromptSubmit': {}, 'PostToolUse': {'matcher': SKETCH_TOOL}}, claude_hook,
               HELLO.format('Claude desktop app')),
    App('codex', 'Codex', Path(os.environ.get('CODEX_HOME') or HOME / '.codex').expanduser(),
        'hooks.json', {'UserPromptSubmit': {}}, codex_hook,
        'Codex needs your OK before it runs: open Settings > Hooks in the app and trust it. '
        + HELLO.format('Codex app')),
    Antigravity('antigravity', 'Antigravity', GEMINI / 'config', 'hooks.json', {'PreInvocation': {}}, antigravity_hook,
                HELLO.format('Antigravity app'), traces=(GEMINI / 'config', GEMINI / 'antigravity')),
)}


def is_ours(hook):
    return isinstance(hook, dict) and NAME in str(hook.get('command', ''))


def python_command():
    # The python3 on PATH outlives upgrades; a virtual environment's own copy may be deleted.
    if sys.prefix != sys.base_prefix:
        return getattr(sys, '_base_executable', None) or sys.executable
    return shutil.which('python3') or sys.executable


def save(app, settings):
    """Back up, then swap the new file in whole, so a crash can't leave half a settings file."""
    target = app.settings.resolve()  # it may be a link into someone's dotfiles
    target.parent.mkdir(parents=True, exist_ok=True)
    backup = None
    if target.exists():
        stem = f"{target.name}.before-picture-cards-{time.strftime('%Y%m%d-%H%M%S')}"
        backup, n = target.with_name(stem), 1
        while backup.exists():
            n += 1
            backup = target.with_name(f'{stem}-{n}')
        shutil.copy2(target, backup)
    fd, new = tempfile.mkstemp(dir=target.parent, prefix=target.name + '.new.')
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as f:
            json.dump(settings, f, indent=2, ensure_ascii=False)
            f.write('\n')
        if backup:
            shutil.copymode(target, new)
        os.replace(new, target)
    except BaseException:
        os.unlink(new)
        raise
    return f'\n  Your old settings are saved at {backup}' if backup else ''


def install(app):
    before = app.read()
    after = app.with_ours(before)
    app.installed.parent.mkdir(parents=True, exist_ok=True)
    if Path(__file__).resolve() != app.installed.resolve():
        shutil.copyfile(__file__, app.installed)
    saved = '' if after == before else save(app, after)
    app.off_switch.unlink(missing_ok=True)
    return f'On. {app.then}{saved}'


def uninstall(app):
    before = app.read()
    after = app.without_ours(before)
    saved = '' if after == before else save(app, after)
    app.installed.unlink(missing_ok=True)
    app.off_switch.unlink(missing_ok=True)
    return f'Removed.{saved}'


def status(app):
    settings = app.read()
    if app.without_ours(settings) == settings:
        return 'Not installed.'
    if not app.installed.exists():
        return f'Broken: {app.installed} is missing. Install again.'
    return 'Paused.' if app.off_switch.exists() else 'On.'


def pause(app):
    app.off_switch.touch()
    return 'Paused. Turn it back on with "on".'


def resume(app):
    app.off_switch.unlink(missing_ok=True)
    return 'Not paused.'


def hook(app):
    # A hook must never get in the way of the conversation, so any trouble means staying quiet.
    try:
        payload = json.loads(sys.stdin.buffer.read().decode('utf-8'))
        if app.off_switch.exists() or os.environ.get('PICTURE_CARDS', '').lower() == 'off':
            return
        said = app.speak(payload)
        if said:
            sys.stdout.buffer.write(said.encode('utf-8') + b'\n')
    except Exception:
        pass


COMMANDS = {'install': install, 'uninstall': uninstall, 'status': status, 'off': pause, 'on': resume}


def main(args):
    if len(args) == 2 and args[0] == 'hook' and args[1] in APPS:
        return hook(APPS[args[1]])
    if not args or args[0] not in COMMANDS or not all(name in APPS for name in args[1:]):
        sys.exit(f"Usage: python3 {NAME} {' | '.join(COMMANDS)}  [{'] ['.join(APPS)}]")
    chosen = [APPS[name] for name in dict.fromkeys(args[1:])] or [app for app in APPS.values() if app.found()]
    if not chosen:
        sys.exit("Stopped: I couldn't find Claude Code, Codex or Antigravity here. Name one to install it anyway.")
    trouble = False
    for app in chosen:
        try:
            print(f'{app.title}: {COMMANDS[args[0]](app)}')
        except (Problem, OSError) as e:
            trouble = True
            print(f'{app.title}: Stopped. {e}', file=sys.stderr)
    sys.exit(1 if trouble else 0)


if __name__ == '__main__':
    main(sys.argv[1:])
