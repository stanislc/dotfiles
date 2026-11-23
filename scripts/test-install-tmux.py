#!/usr/bin/env python3
"""Exercise Conda opt-in and PATH handling without installing any packages."""
import os
from pathlib import Path
import pty
import subprocess
import tempfile
import unittest


INSTALLER = (Path(__file__).resolve().parents[1] / 'install.sh').read_text()
HELPER = INSTALLER.split('ensure_user_tmux() {', 1)[1].split('\ninstall_packages() {', 1)[0]
HELPER = 'ensure_user_tmux() {' + HELPER


class InstallTmuxTests(unittest.TestCase):
    def exercise(self, yes=0, dry_run=0, answer=None, existing=False):
        with tempfile.TemporaryDirectory(prefix='tmux-install-test-') as directory:
            home = Path(directory)
            root = home / 'conda base'
            (root / 'bin').mkdir(parents=True)
            manager = root / 'bin/mamba'
            manager.write_text(
                '#!/bin/bash\n'
                'printf "%s\\n" "$@" > "$HOME/manager-args"\n'
                'printf "#!/bin/sh\\necho tmux 3.8\\n" > "$TEST_ROOT/bin/tmux"\n'
                'chmod +x "$TEST_ROOT/bin/tmux"\n'
            )
            manager.chmod(0o755)
            if existing:
                (root / 'bin/tmux').write_text('#!/bin/sh\necho tmux 3.8\n')
                (root / 'bin/tmux').chmod(0o755)
            shell = (
                'set -euo pipefail\n'
                'run() { if ((dry_run)); then printf "DRY-RUN: %s\\n" "$*"; else "$@"; fi; }\n'
                'tmux() { return 1; }\n' + HELPER + '\n'
                'ensure_user_tmux "$TEST_ROOT"\n'
            )
            env = dict(os.environ, HOME=str(home), TEST_ROOT=str(root))
            shell = f'dry_run={dry_run}\nassume_yes={yes}\n' + shell
            if answer is None:
                result = subprocess.run(['/bin/bash', '-c', shell], env=env,
                                        input='', capture_output=True, text=True, timeout=5)
            else:
                master, slave = pty.openpty()
                try:
                    proc = subprocess.Popen(['/bin/bash', '-c', shell], env=env,
                                            stdin=slave, stdout=subprocess.PIPE,
                                            stderr=subprocess.PIPE, text=True)
                    os.close(slave)
                    os.write(master, (answer + '\n').encode())
                    out, err = proc.communicate(timeout=5)
                    result = subprocess.CompletedProcess(proc.args, proc.returncode, out, err)
                finally:
                    os.close(master)
            self.assertEqual(result.returncode, 0, result.stderr)
            args_file = home / 'manager-args'
            args = args_file.read_text().splitlines() if args_file.exists() else None
            linked = (home / '.local/bin/tmux').is_symlink()
            return result, args, linked

    def test_noninteractive_requires_opt_in(self):
        result, args, linked = self.exercise()
        self.assertIsNone(args)
        self.assertFalse(linked)
        self.assertIn('rerun with -y', result.stderr)

    def test_yes_installs_into_explicit_base_and_links(self):
        _, args, linked = self.exercise(yes=1)
        self.assertEqual(args[:3], ['install', '-y', '--prefix'])
        self.assertTrue(args[3].endswith('/conda base'))
        self.assertEqual(args[4:], ['-c', 'conda-forge', 'tmux'])
        self.assertTrue(linked)

    def test_interactive_acceptance(self):
        _, args, linked = self.exercise(answer='y')
        self.assertIsNotNone(args)
        self.assertTrue(linked)

    def test_interactive_decline(self):
        _, args, linked = self.exercise(answer='n')
        self.assertIsNone(args)
        self.assertFalse(linked)

    def test_existing_base_binary_only_needs_link(self):
        _, args, linked = self.exercise(existing=True)
        self.assertIsNone(args)
        self.assertTrue(linked)

    def test_dry_run_does_not_install_or_link(self):
        result, args, linked = self.exercise(dry_run=1)
        self.assertIsNone(args)
        self.assertFalse(linked)
        self.assertIn('DRY-RUN:', result.stdout)


if __name__ == '__main__':
    unittest.main()
