"""Portable, local Markdown context for AI-assisted development."""
import argparse
import sys
from pathlib import Path

TEMPLATES = {
    'project.md': '# Project\n\n## Purpose\n\n## Architecture\n\n## Constraints\n',
    'instructions.md': '# Instructions\n\n## Conventions\n\n## Validation\n',
    'status.md': '# Status\n\n## Completed\n\n## Next steps\n\n## Open questions\n',
}


def context_files(root):
    return [(root / '.ai-context' / name) for name in TEMPLATES]


def init(root):
    directory = root / '.ai-context'
    directory.mkdir(parents=True, exist_ok=True)
    for name, content in TEMPLATES.items():
        target = directory / name
        try:
            with target.open('x', encoding='utf-8') as handle:
                handle.write(content)
        except FileExistsError:
            pass


def read_context(root):
    sections = []
    for path in context_files(root):
        if not path.is_file():
            raise ValueError(f'Missing context file: {path}')
        body = path.read_text(encoding='utf-8').strip()
        if not body:
            raise ValueError(f'Empty context file: {path}')
        sections.append(body)
    return '# Agent context\n\n' + '\n\n---\n\n'.join(sections) + '\n'


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    for name in ('init', 'export', 'check'):
        sub = commands.add_parser(name)
        sub.add_argument('--root', type=Path, default=Path('.'))
        if name == 'export':
            sub.add_argument('--output', type=Path)
            sub.add_argument('--force', action='store_true')
    args = parser.parse_args(argv)
    root = args.root.resolve()
    try:
        if args.command == 'init':
            init(root)
            print(f'Context initialized: {root / ".ai-context"}')
        else:
            content = read_context(root)
            if args.command == 'check':
                print('Context files exist, are nonempty, and decode as UTF-8.')
            elif args.output is None:
                sys.stdout.write(content)
            else:
                output = (root / args.output).resolve()
                if output in [p.resolve() for p in context_files(root)]:
                    raise ValueError('Output cannot replace a source context file.')
                with output.open('w' if args.force else 'x', encoding='utf-8') as handle:
                    handle.write(content)
                print(f'Exported: {output}')
    except (OSError, UnicodeError, ValueError) as exc:
        print(f'Error: {exc}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
