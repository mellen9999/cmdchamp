# cmdchamp

learn the shell, c and the big command-line tools by typing real commands. every answer is run and graded on what it does, not on matching a string.

```
  print the directory you are currently in
  type the command, enter checks it
$ pwd
  + correct  tier 1
  also: echo $PWD
  ...
  BOSS: n00b  no hints  30s                             ████████████░░░░ 4/5
  these files came off another machine, and its users do not exist here
  show me this directory with ls, long format, numeric ids not names
$ ls -ln
  + correct  tier 1
  ...
  n00b falls.  5 of 5.
```

## install

```sh
git clone --depth 1 https://github.com/mellen9999/cmdchamp.git && cmdchamp/install.sh
```

then run `cmdchamp`. the installer says if anything is missing and prints the exact line for your distro. tested on arch, debian 12 and fedora. linux only (see below).

update with `git pull && ./install.sh` from the clone. progress lives in `~/.local/state/learn` and is never touched.

## what it covers

- **shell**: 35 levels, ~1000 cards, from `echo` to signals, hold space and root. each level ends in a boss. plus missions, programs to write, a timed gauntlet
- **c**: 30 units. read a lesson, write the program in vi, it compiles and runs against hidden cases when you save
- **tools**: scanners, crackers, debuggers and file carvers, aimed at a lab on the sandbox's own loopback
- spaced repetition, placement, a daily card, `Tab` for the reference page of every command the answer uses

## use

```sh
cmdchamp              # the menu
cmdchamp 6            # practice level 6
cmdchamp c            # the c track
cmdchamp tools        # the tools track
cmdchamp review       # what is due
cmdchamp grep         # the reference page for a command
cmdchamp autopsy      # your shell history held up to the curriculum (counts only, never a line)
cmdchamp help         # everything else
```

`cmdchamp fumbles on` plus `. ~/.local/share/cmdchamp/game/hook.sh` in your `~/.bashrc` brings a card back when the same command fails at your real prompt. only the command name is kept.

coming from cmdchamp 1: your bosses place you on the matching levels and your daily streak carries over, once, on first start. the old profile is only read.

## notes

- needs `bash` 4+ (or busybox), `awk`, `sed`, `tar`, `cmp`. a stock arch, debian or fedora desktop has them
- recommended: `bubblewrap` (answers run behind a wall: read-only system, your home hidden, no network but the lab, a made-up user so nothing on screen is yours; without it shell answers run as you behind a text fence and the tools track grades on text only), a c compiler for the c track, and `vi` (or set `EDITOR`). a card whose tool is not installed is skipped and the level names the package
- macos is not supported: its bash 3.2 breaks the keyboard layer and it has no `timeout`, which every graded answer runs under. a linux container works
- develop: `./test quick` is the corpus checks in seconds, `./test` runs every card under bash+GNU and busybox and the c track under gcc and clang

MIT
