# Dotfiles

Portable shell, tmux, Vim/Neovim, Ghostty, Conda/Mamba, and Starship
configuration for macOS and Linux.

The repository is split into shared files plus capability profiles:

- `macos`: Homebrew-first macOS machines.
- `linux-sudo`: Linux machines where system packages can be installed.
- `linux-nosudo`: Linux machines using user-local package managers
  (conda, cargo, release tarballs).

The installer uses the current `$HOME`; no username is hard-coded.

## Quick Start (new machine or new user)

```sh
git clone https://github.com/stanislc/dotfiles.git ~/dotfiles
cd ~/dotfiles
./install.sh --dry-run   # preview everything first
./install.sh
exec zsh
```

Then run `:PlugInstall` once in Vim/Neovim.

`install.sh` does three things, in order:

1. **Links** configs into `$HOME` (existing files are backed up as `*.bak-<timestamp>`).
2. **Installs packages** for the profile: Homebrew + `packages/Brewfile` on
   macOS, `packages/linux-sudo-packages.txt` via apt on Linux with sudo. On
   no-sudo machines it offers to install missing tmux into Conda base; other
   package suggestions are in `packages/linux-nosudo-notes.md`.
   Conda is installed via the official miniforge installer when absent
   (never via brew or apt). Tools apt does not package — starship, sesh,
   atuin, lazygit — get user-local installs into `~/.local/bin` on Linux,
   so they work on no-sudo hosts too.
3. **Bootstraps plugins**: TPM for tmux (plugins installed headlessly),
   vim-plug for Vim/Neovim, and (on Linux) fzf-tab, zsh-autosuggestions, and
   zsh-syntax-highlighting into `~/.local/share/`.

Useful flags:

- `--profile macos|linux-sudo|linux-nosudo` — skip auto-detection (recommended on new hosts)
- `--dry-run` — print every action without executing
- `--skip-packages` — link configs only, install nothing (good for trying out the configs)
- `-y`, `--yes` — accept installing missing tmux into Conda base on no-sudo Linux;
  otherwise the installer asks interactively or skips it with a warning
- `--force` — replace existing files instead of backing them up

Re-running `install.sh` is safe: links and clones are idempotent.

## Choosing What Gets Installed

The package lists are the interface — edit them:

- `packages/Brewfile` — shared macOS package set (`brew bundle` format).
- `packages/Brewfile.local` — optional, untracked, per-machine extras
  (installed automatically when present).
- `packages/linux-sudo-packages.txt` — one apt package per line, `#` comments
  skipped; a missing package warns instead of aborting.
- `packages/linux-nosudo-notes.md` — manual hints for machines without sudo.

To snapshot what is actually installed on a Mac back into the repo:

```sh
brew bundle dump --force --file=packages/Brewfile
```

Review the diff before committing — `dump` records everything installed,
including one-off experiments.

## Local Overrides

Machine-specific or private settings go in files that are not tracked:

```text
~/.config/dotfiles/local.zsh
~/.config/dotfiles/local.bash
```

Use these for private endpoints, API variables, machine shortcuts, SSH socket
paths, and project-specific aliases. They are sourced last and never touched
by the installer. For host-only file snippets, `local/`, `private/`, and
`secrets/` directories inside the repo are gitignored.

## Before Committing

Run `./scripts/audit-secrets.sh` — it scans for credentials, absolute home
paths, and private network addresses. Anything machine-specific belongs in
the untracked local overrides above, not in the repo.

## What Is Included

- `home/.zshenv`: non-interactive PATH bootstrap
- `home/.zprofile`: login-shell additions
- `home/.zshrc`: interactive shell entrypoint
- `home/.bashrc` + `home/.bash_profile`: bash fallback mirroring the zsh flow
  (ble.sh, fzf, zoxide, direnv, atuin, starship); login bash exec's zsh where
  available
- `home/.gitconfig` + `home/.config/git/ignore`: git identity, delta pager,
  global ignore; machine overrides go in untracked `~/.gitconfig.local`
- `home/.config/atuin/config.toml`: atuin history settings
- `home/.config/starship-home.toml`: slimmer prompt used inside `$HOME`
- `home/.config/dotfiles/zsh/*.zsh`: zsh modules (history, completion, aliases, conda, tools, tmux)
- `home/.config/tmux/tmux.conf`: tmux defaults, modal controls, restore behavior
- `home/.config/tmux/scripts/*.sh`: tmux helper scripts
  (`patch-tmux-digit.sh` runs before plugin initialization and changes generated
  digit formats to long-form tmux variables, preventing recursive expansion
  when TPM or tpack sources the plugin repeatedly)
- `home/.config/zellij/config.kdl`: Zellij keybinds (tmux-style Ctrl+b mode) and
  theme — config only, zellij itself is not in the package lists
- `home/.local/bin/osc-copy`: OSC 52 clipboard helper used by tmux and Zellij;
  copies to every attached client, works over SSH
- `home/.local/bin/ssh`: Ghostty-aware SSH wrapper; uses Ghostty's SSH fallback
  in Ghostty and `/usr/bin/ssh` elsewhere
- `home/.config/ghostty/config`: Ghostty terminal settings (macOS; also linked to Ghostty's Application Support config path)
- `home/.vimrc`, `home/.config/nvim/init.vim`: Vim/Neovim defaults and plugins
- `home/.condarc`: conda-forge + libmamba defaults
- `profiles/*/profile.zsh`, `profiles/*/starship.toml`: per-platform shell and prompt config

## Daily Use

- `ta [session]` — attach to a tmux session, restoring saved sessions via
  tmux-resurrect when the server is down, creating it if needed (default: `main`).
- `zac <session>` — zellij attach-or-create.
- `Ctrl+F` — fuzzy command palette with one-line descriptions (`fzf-rebuild-cache` to refresh).
- Tab completion loads lazily on first press (faster shell startup).
- SLURM aliases (`sq`, `sqw`, `sj`, ...) activate automatically on HPC hosts.
- tmux auto-saves every 5 minutes (`tmux-continuum`) and restores saved
  sessions when the server starts.
- After an intentional `kill-session`, a lightweight snapshot is written so
  the closed session is not restored next time.
