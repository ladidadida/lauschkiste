#!/usr/bin/env python3
"""Warn about a pull request that changes what coding agents, git or CI follow, or that contains invisible characters.

    python3 ci/check_pull_request.py <base> <head>

Reads both commits with git and never checks out or runs anything of the pull request.
"""

import os
import subprocess
import sys
import unicodedata

NAMES = {'agents.md', 'agents.override.md', 'claude.md', 'claude.local.md', 'gemini.md', 'skill.md', '.mcp.json',
         '.cursorrules', '.windsurfrules', '.clinerules', '.goosehints', '.aider.conf.yml', '.gitattributes',
         '.gitmodules', '.npmrc', '.envrc', 'bam.yaml', 'install.sh', 'conftest.py', 'hatch_build.py'}
FOLDERS = {'.claude', '.agents', '.codex', '.cursor', '.gemini', '.windsurf', '.clinerules', '.roo', '.github',
           '.githooks', '.husky', '.vscode', '.idea', '.devcontainer'}
#: Only at the top of the repository
TOP_FOLDERS = {'ci'}
#: Shown as nothing or as a blank, but not in the Unicode category for it
BLANK = {0x034f, 0x115f, 0x1160, 0x17b4, 0x17b5, 0x2800, 0x3164, 0xffa0}
JOINERS = '\u200d\ufe0f'


def sensitive(path):
    *folders, name = path.lower().split('/')
    return name in NAMES or name in FOLDERS or bool(FOLDERS & set(folders)) or bool(folders) and folders[0] in TOP_FOLDERS


def invisible(line):
    """The invisible characters of a line; the joiners inside an emoji are fine."""
    found = []
    previous = ''
    for char in line:
        code = ord(char)
        hidden = (unicodedata.category(char) == 'Cf' or 0xfe00 <= code <= 0xfe0f or 0xe0000 <= code <= 0xe0fff
                  or code in BLANK)
        emoji = char in JOINERS and previous and (ord(previous) > 0x2000 or previous in '#*0123456789') \
            and (previous not in JOINERS or previous + char == '\ufe0f\u200d')
        if hidden and not emoji:
            found.append(f'U+{code:04X}')
        previous = char
    return found


def git(*args):
    return subprocess.run(['git', *args], capture_output=True, check=True).stdout


def content(commit, path):
    """The text of a file, empty if it is missing or not text."""
    result = subprocess.run(['git', 'cat-file', 'blob', f'{commit}:{path}'], capture_output=True)
    try:
        return result.stdout.decode() if result.returncode == 0 else ''
    except UnicodeDecodeError:
        return ''


def check(base, head):
    """(sensitive files, places with invisible characters) of what ``head`` changes since it left ``base``."""
    start = git('merge-base', base, head).decode().strip()
    paths = [os.fsdecode(p) for p in git('diff', '--name-only', '--no-renames', '-z', start, head).split(b'\0') if p]
    hidden = [f'{path}: {", ".join(found)} in the file name' for path in paths if (found := invisible(path))]
    for path in paths:
        before = set(content(start, path).split('\n'))
        for number, line in enumerate(content(head, path).split('\n'), 1):
            if line not in before and (found := invisible(line)):
                hidden.append(f'{path}:{number}: {", ".join(sorted(set(found)))}')
    return [path for path in paths if sensitive(path)], hidden


def main(base, head):
    files, hidden = check(base, head)
    for title, entries in (('Changes files that coding agents, git or CI follow; read them line by line', files),
                           ('Adds invisible characters', hidden)):
        if entries:
            print(f'{title}:')
            for entry in entries:
                print(f'  {ascii(entry)}')
    if files or hidden:
        print('\nThis is a reminder for the maintainer, not a rejection.')
        return 1
    print('Nothing that needs a closer look.')
    return 0


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    sys.exit(main(*sys.argv[1:]))
