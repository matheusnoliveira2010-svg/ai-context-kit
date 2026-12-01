# AI Context Kit

A lightweight, dependency-free Python CLI for organizing project context and sharing it with AI coding assistants such as Claude Code, Codex, and OpenCode.

## Requirements

Python 3.10+. No third-party dependencies.

## Quick start

Clone this repository and run:

```sh
python contextkit.py init --root ./my-project
```

Fill in the Markdown files in `my-project/.ai-context/`:

- `project.md`: purpose, architecture, constraints.
- `instructions.md`: conventions and validation requirements.
- `status.md`: progress, next steps and open questions.

```sh
python contextkit.py check --root ./my-project
python contextkit.py export --root ./my-project
python contextkit.py export --root ./my-project --output AGENT_CONTEXT.md
```

The export combines the three files in a fixed order. With no output path, it prints to stdout. Relative output paths are resolved against the project root. Existing outputs are protected unless `--force` is passed. The original context files cannot be overwritten by export. Initialization preserves existing files.

Share the exported Markdown with your assistant or link it from its project instructions. This tool does not install integrations, call AI APIs, or automatically configure assistants.

## Privacy

Only the three named context files are read. Review their contents before sharing or committing an export. Do not put credentials or confidential information in a public repository.

## Testing

```sh
python -m unittest discover -s tests -v
```

## Roadmap

- Configurable context manifests.
- Optional assistant-specific exports.
- Context completeness checks beyond basic file validation.
- Packaging for PyPI.

This is an early MVP. Contributions and feedback are welcome.

## License

MIT.
