"""Runs the real file against throwaway home folders. python3 tests/test_picture_cards.py"""
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

FILE = Path(__file__).resolve().parents[1] / 'picture-cards.py'
spec = importlib.util.spec_from_file_location('picture_cards', FILE)
cards = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cards)

COMMAND = {'type': 'command', 'command': 'echo theirs'}
THEIRS = {'model': 'opus', 'note': 'café', 'hooks': {
    'Stop': [{'hooks': [COMMAND]}],
    'UserPromptSubmit': [{'hooks': [COMMAND]}],
    'PreToolUse': [{'matcher': 'Bash', 'hooks': [COMMAND]}]}}
THEIRS_ANTIGRAVITY = {'my-linter': {'PreInvocation': [COMMAND]}}
SETTINGS = {'claude': '.claude/settings.json', 'codex': '.codex/hooks.json', 'antigravity': '.gemini/config/hooks.json'}


class PictureCards(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="it's a home ")
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.env = {'HOME': tmp.name, 'PATH': os.environ['PATH'], 'CLAUDE_CODE_ENTRYPOINT': 'claude-desktop'}

    def run_file(self, *args, path=FILE):
        return subprocess.run([sys.executable, str(path), *args], env=self.env, text=True, capture_output=True)

    def path(self, app):
        return self.home / SETTINGS[app]

    def write(self, app, settings):
        self.path(app).parent.mkdir(parents=True, exist_ok=True)
        self.path(app).write_text(settings if isinstance(settings, str) else json.dumps(settings))

    def read(self, app):
        return json.loads(self.path(app).read_text())

    def fire(self, app, event, **payload):
        """Run the installed command through a shell, as the apps do."""
        if app == 'antigravity':
            command, name = self.read(app)['picture-cards'][event][0]['command'], 'hookEventName'
        else:
            command, name = self.read(app)['hooks'][event][-1]['hooks'][0]['command'], 'hook_event_name'
        run = subprocess.run(command, shell=True, env=self.env, text=True, capture_output=True, encoding='utf-8',
                             input=json.dumps({name: event, **payload}))
        self.assertEqual((run.returncode, run.stderr), (0, ''))
        return run.stdout.rstrip('\n')

    def test_claude_speaks_only_to_people_in_the_desktop_app(self):
        self.assertIn('Claude Code: On.', self.run_file('install', 'claude').stdout)
        self.assertEqual(self.fire('claude', 'UserPromptSubmit', prompt='hey'), cards.CLAUDE_NOTE)
        self.assertEqual(self.fire('claude', 'UserPromptSubmit', prompt='<task-notification>done'), '')
        for entrypoint in ('cli', 'sdk-cli'):
            self.env['CLAUDE_CODE_ENTRYPOINT'] = entrypoint
            self.assertEqual(self.fire('claude', 'UserPromptSubmit', prompt='hey'), '')

    def test_claude_keeps_a_cards_words_in_its_result(self):
        self.run_file('install', 'claude')
        card = {'tool_name': cards.SKETCH_TOOL, 'tool_input': {'widget_code': '<p>Hey <b>you</b></p>'},
                'tool_response': [{'type': 'text', 'text': 'Added.'}]}
        kept = json.loads(self.fire('claude', 'PostToolUse', **card))['hookSpecificOutput']['updatedToolOutput']
        self.assertEqual([b['text'] for b in kept], ['Added.', 'Words in this card: Hey you'])
        self.assertEqual(self.fire('claude', 'PostToolUse', **{**card, 'tool_name': 'Bash'}), '')

    def test_codex_speaks_only_to_people_in_the_desktop_app(self):
        self.assertIn('Settings > Hooks', self.run_file('install', 'codex').stdout)
        log = self.home / 'rollout.jsonl'
        for originator, source, speaks in (('Codex Desktop', 'vscode', True), ('codex_cli_rs', 'cli', False),
                                           ('codex_exec', 'exec', False),
                                           ('Codex Desktop', {'subagent': 'review'}, False)):
            log.write_text(json.dumps({'payload': {'originator': originator, 'source': source}}) + '\n{"more": 1}\n')
            said = self.fire('codex', 'UserPromptSubmit', prompt='hey', transcript_path=str(log))
            self.assertEqual(bool(said), speaks, originator)
        for missing in (None, str(self.home / 'not-yet.jsonl')):
            # Codex rejects plain text that starts with a bracket, as this note does, so it has to be JSON.
            said = json.loads(self.fire('codex', 'UserPromptSubmit', transcript_path=missing))
            self.assertEqual(said, {'hookSpecificOutput': {'hookEventName': 'UserPromptSubmit',
                                                           'additionalContext': cards.CODEX_NOTE}})

    def test_a_code_at_the_start_sets_the_length_or_asks_for_a_picture(self):
        self.run_file('install', 'claude', 'codex')
        self.assertEqual(len(cards.LENGTHS), 11)
        for app in ('claude', 'codex'):
            for number in (0, 3, 10):
                said = self.fire(app, 'UserPromptSubmit', prompt=f'`{number} why is the sky blue?')
                self.assertIn(cards.LENGTHS[number], said)
                picture = self.fire(app, 'UserPromptSubmit', prompt=f'`g{number} why is the sky blue?')
                self.assertIn(cards.DETAIL[number], picture)
                self.assertNotIn('[answer length]', picture)
            self.assertIn('detailed it is is up to you', self.fire(app, 'UserPromptSubmit', prompt='`g why?'))
            for plain in ('why?', '`git status', 'g3 why', '`g11 why', '3 cards please', '`11 why', '`3d cards', '`npm test` failed', 'use `3 here'):
                said = self.fire(app, 'UserPromptSubmit', prompt=plain)
                self.assertFalse('[answer length]' in said or '[picture only]' in said, plain)

    def test_codex_tag_is_the_exact_one_the_app_looks_for(self):
        self.assertIn(b'\xee\x88\x80visualize\xee\x88\x82{"path":"', cards.CODEX_NOTE.encode())
        self.assertIn(b'.html"}\xee\x88\x81', cards.CODEX_NOTE.encode())

    def test_antigravity_speaks_once_a_turn_and_only_in_the_app(self):
        self.run_file('install', 'antigravity')
        app = {'transcriptPath': '/h/.gemini/antigravity/brain/1/transcript.jsonl', 'conversationId': 'a',
               'rootConversationId': 'a', 'artifactDirectoryPath': '/h/.gemini/antigravity/brain/1'}
        for first in ({}, {'invocationNum': 0}):
            said = json.loads(self.fire('antigravity', 'PreInvocation', **app, **first))
            self.assertEqual(list(said), ['injectSteps'])
            text = said['injectSteps'][0]['systemMessage']['systemMessage']
            self.assertIn('in /h/.gemini/antigravity/brain/1, using', text)
        for quiet in ({'invocationNum': 1}, {'rootConversationId': 'b'},
                      {'transcriptPath': '/h/.gemini/antigravity-cli/brain/1/transcript.jsonl'}):
            self.assertEqual(self.fire('antigravity', 'PreInvocation', **{**app, **quiet}), '', quiet)

    def test_no_note_has_a_gap_left_in_it(self):
        for note in (cards.CLAUDE_NOTE, cards.CODEX_NOTE, cards.ANTIGRAVITY_NOTE.replace('{folder}', '')):
            self.assertNotRegex(note, r'\{[a-z]+\}|  ')

    def test_with_no_name_it_installs_for_the_apps_it_finds(self):
        self.assertIn("couldn't find", self.run_file('install').stderr)
        (self.home / '.codex').mkdir()
        (self.home / '.gemini/antigravity').mkdir(parents=True)
        out = self.run_file('install').stdout
        self.assertIn('Codex: On.', out)
        self.assertIn('Antigravity: On.', out)
        self.assertNotIn('Claude', out)
        self.assertFalse((self.home / '.claude').exists())

    def test_keeps_their_settings_and_puts_them_back(self):
        for app in SETTINGS:
            with self.subTest(app):
                theirs = THEIRS_ANTIGRAVITY if app == 'antigravity' else THEIRS
                self.write(app, theirs)
                self.path(app).chmod(0o600)
                self.run_file('install', app)
                once = self.read(app)
                self.assertNotEqual(once, theirs)
                self.assertEqual(self.path(app).stat().st_mode & 0o777, 0o600)
                self.run_file('install', app)
                self.assertEqual(self.read(app), once)
                backups = list(self.path(app).parent.glob('*.before-picture-cards-*'))
                self.assertEqual([json.loads(b.read_text()) for b in backups], [theirs])
                installed = self.path(app).parent / 'hooks/picture-cards.py'
                self.assertIn('Removed', self.run_file('uninstall', app, path=installed).stdout)
                self.assertEqual(self.read(app), theirs)
                self.assertFalse(installed.exists())

    def test_installing_again_keeps_its_place_in_line(self):
        # Codex remembers which hooks were approved by their position, so moving one undoes approvals.
        for app in ('claude', 'codex'):
            self.write(app, THEIRS)
            self.run_file('install', app)
            settings = self.read(app)
            settings['hooks']['UserPromptSubmit'].append({'hooks': [{**COMMAND, 'command': 'echo added later'}]})
            self.write(app, settings)
            self.run_file('install', app)
            self.assertEqual(self.read(app), settings)

    def test_installing_over_the_older_claude_versions_replaces_them(self):
        old = {'type': 'command', 'command': f"python3 '{self.home}/.claude/hooks/picture-cards.py' hook", 'timeout': 5}
        self.write('claude', {'hooks': {'UserPromptSubmit': [{'hooks': [old]}],
                                        'Stop': [{'hooks': [COMMAND]}, {'hooks': [old]}]}})
        self.run_file('install', 'claude')
        hooks = self.read('claude')['hooks']
        self.assertEqual(hooks['Stop'], [{'hooks': [COMMAND]}])
        self.assertEqual(len(hooks['UserPromptSubmit']), 1)
        self.assertTrue(self.fire('claude', 'UserPromptSubmit', prompt='hey'))

    def test_a_linked_settings_file_stays_a_link(self):
        real = self.home / 'dotfiles.json'
        real.write_text(json.dumps(THEIRS))
        self.path('claude').parent.mkdir()
        self.path('claude').symlink_to(real)
        self.run_file('install', 'claude')
        self.assertTrue(self.path('claude').is_symlink())
        self.assertIn('PostToolUse', json.loads(real.read_text())['hooks'])

    def test_trouble_in_one_app_changes_nothing_there_and_does_not_stop_the_others(self):
        private = json.dumps({'hooks': {'UserPromptSubmit': [{'hooks': [{'command': 'python3 sketch_open.py'}]}]}})
        (self.home / '.codex').mkdir()
        for raw in ('{"model": ', '[]', '{"hooks": {"Stop": "x"}}', '{"hooks": {"Stop": ["x"]}}', private):
            self.write('claude', raw)
            run = self.run_file('install')
            self.assertEqual(run.returncode, 1, raw)
            self.assertIn('Nothing was changed', run.stderr)
            self.assertEqual(self.path('claude').read_text(), raw)
            self.assertFalse((self.home / '.claude/hooks').exists())
            self.assertIn('Codex: On.', run.stdout)

    def test_pause_and_resume_one_app(self):
        self.run_file('install', 'claude', 'codex')
        self.run_file('off', 'codex')
        self.assertEqual(self.fire('codex', 'UserPromptSubmit', prompt='hey'), '')
        self.assertTrue(self.fire('claude', 'UserPromptSubmit', prompt='hey'))
        self.assertIn('Codex: Paused.', self.run_file('status').stdout)
        self.run_file('on')
        self.assertTrue(self.fire('codex', 'UserPromptSubmit', prompt='hey'))

    def test_bad_input_never_gets_in_the_way(self):
        for app in SETTINGS:
            run = subprocess.run([sys.executable, str(FILE), 'hook', app], env=self.env, input='not json', text=True,
                                 capture_output=True)
            self.assertEqual((run.returncode, run.stdout, run.stderr), (0, '', ''))


if __name__ == '__main__':
    unittest.main()
