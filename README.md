# cmdchamp

learn the shell, c and the big command-line tools by typing real commands. every answer is run and graded on what it does, not on matching a string.

```
  new  ls
  List directory contents.
  list what is in this directory
$ ls
  + correct  tier 1
    access.log     config.ini     fmt.txt        nginx.log      settings.conf
    app.conf       daemon.ini     hosts.csv      notes.txt      share
    ... 42 more
  BOSS: boot  round 1/3  2 lines  174s                  ███████████████░ 175/180
  boot went dark and hid. Somewhere under maze is a directory
  called boot. Find it, and stand in it.
  $ cd maze
  $ ls *
  ...
  boot falls.  fixed in 4s, 3 lines.
```

## install

```sh
git clone --depth 1 https://github.com/mellen9999/cmdchamp.git && cmdchamp/install.sh
```

on arch: `paru -S cmdchamp`

then run `cmdchamp`. the installer says if anything is missing and prints the exact line for your distro. tested on arch, debian 12 and fedora, and the test suite passes on ubuntu 26.04. linux only (see below).

update with `git pull && ./install.sh` from the clone. progress lives in `~/.local/state/learn` and is never touched.

## what it covers

- **one path**: `c` at the menu always goes on from where you are -- the 35 shell levels, the missions they open, then the tools school. the c track is the bonus past the last boss
- **shell**: 35 levels, ~1000 cards, from `echo` to signals, hold space and root. every new command is shown before it is asked. each level ends in a boss that breaks the sandbox three ways, drawn from what the level taught, and you fix each, for real, against the clock. plus missions, programs to write, a timed gauntlet
- **c**: 30 units. read a lesson, write the program in vi, it compiles and runs against hidden cases when you save
- **tools**: scanners, crackers, debuggers and file carvers, aimed at a lab on the sandbox's own loopback
- spaced repetition, placement, a daily card, `Tab` for the reference page of every command the answer uses; in a boss fight, `Tab` finishes file and folder names instead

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

## notes

- comes with [xos](https://github.com/mellen9999/xos), with xos's own cards in
- needs `bash` 4+ (or busybox), `awk`, `sed`, `tar`, `cmp`. a stock arch, debian or fedora desktop has them
- recommended: `bubblewrap` (answers run behind a wall: read-only system, your home hidden, no network but the lab, a made-up user so nothing on screen is yours; without it shell answers run as you behind a text fence and the tools track grades on text only), a c compiler for the c track, and `vi` (or set `EDITOR`). a card whose tool is not installed is skipped and the level names the package
- macos is not supported: its bash 3.2 breaks the keyboard layer and it has no `timeout`, which every graded answer runs under. a linux container works
- develop: `./test quick` is the corpus checks in seconds, `./test` runs every card under bash+GNU and busybox and the c track under gcc and clang

MIT
