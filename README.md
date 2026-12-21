# cmdchamp

Learn the shell, C and the big command-line tools by typing real commands -- each answer is run and graded on what it actually does.

- **shell**: 35 levels, ~900 cards, from `echo` to signals, hold space and root, each ending in a boss. Missions, programs to write, a gauntlet
- **c**: 30 units -- read a short lesson, write the program in vi, it compiles and runs against hidden cases the moment you save
- **tools**: scanners, crackers, debuggers and file carvers, aimed at a lab that lives on the sandbox's own loopback
- spaced repetition, placement, a daily card, Tab for a reference page of every command the answer uses

## Install

```sh
git clone https://github.com/mellen9999/cmdchamp.git
cd cmdchamp
./install.sh
cmdchamp
```

Update later with `git pull && ./install.sh` -- your progress is kept.

Needs `bash` (or busybox) and the usual coreutils. Recommended, and `./install.sh` prints the exact line for your distro:

- `bubblewrap` -- answers run behind a wall: read-only system, your home hidden, no network but the lab, a made-up user and host so nothing on screen is yours. Without it shell answers run as you behind a text fence, and the tools track grades on text only
- a C compiler (`gcc`, `clang` or `tcc`) for the c track, and `vi` (or set `EDITOR`)
- any tool a card teaches but your machine lacks just waits: the card is skipped and the level names the package

## Use

```sh
cmdchamp              # the menu
cmdchamp 6            # practice level 6
cmdchamp c            # the c track
cmdchamp tools        # the tools track
cmdchamp review       # what is due
cmdchamp grep         # the reference page for a command
cmdchamp explain 'find . -name "*.log" -mtime -1'
cmdchamp autopsy      # your shell history held up to the curriculum (counts only, never a line)
cmdchamp help         # everything else
```

`cmdchamp fumbles on` plus `. ~/.local/share/cmdchamp/game/hook.sh` in your `~/.bashrc` brings a card back when the same command fails at your real prompt. Only the command name is kept.

Coming from cmdchamp 1: your bosses place you on the matching levels and your daily streak carries over, once, on first start. The old profile is only read.

## Develop

```sh
./test quick   # corpus checks, seconds
./test         # every card run under bash+GNU and busybox, the c track under gcc and clang
```

MIT
