import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from contextkit import main, context_files, read_context


class ContextKitTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def run_cli(self, command, *args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = main([command, '--root', str(self.root), *args])
        return code, out.getvalue(), err.getvalue()

    def test_init_and_check(self):
        self.assertEqual(self.run_cli('init')[0], 0)
        self.assertTrue(all(p.is_file() for p in context_files(self.root)))
        self.assertEqual(self.run_cli('check')[0], 0)

    def test_init_preserves_existing_content(self):
        self.run_cli('init')
        p = context_files(self.root)[0]
        p.write_text('Custom context', encoding='utf-8')
        self.run_cli('init')
        self.assertEqual(p.read_text(encoding='utf-8'), 'Custom context')

    def test_export_order_and_unicode(self):
        self.run_cli('init')
        for path, value in zip(context_files(self.root), ['Projeto á', 'Rules', 'Status']):
            path.write_text(value, encoding='utf-8')
        code, out, _ = self.run_cli('export')
        self.assertEqual(code, 0)
        self.assertIn('Projeto á\n\n---\n\nRules\n\n---\n\nStatus', out)

    def test_missing_or_empty_file(self):
        self.assertEqual(self.run_cli('check')[0], 1)
        self.run_cli('init')
        context_files(self.root)[0].write_text('', encoding='utf-8')
        self.assertEqual(self.run_cli('check')[0], 1)

    def test_output_overwrite_requires_force(self):
        self.run_cli('init')
        self.assertEqual(self.run_cli('export', '--output', 'context.md')[0], 0)
        p = self.root / 'context.md'
        p.write_text('Keep me', encoding='utf-8')
        self.assertEqual(self.run_cli('export', '--output', 'context.md')[0], 1)
        self.assertEqual(p.read_text(encoding='utf-8'), 'Keep me')
        self.assertEqual(self.run_cli('export', '--output', 'context.md', '--force')[0], 0)
        self.assertEqual(p.read_text(encoding='utf-8'), read_context(self.root))

    def test_export_cannot_replace_source(self):
        self.run_cli('init')
        self.assertEqual(self.run_cli('export', '--output', '.ai-context/project.md', '--force')[0], 1)


if __name__ == '__main__':
    unittest.main()
