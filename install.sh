#!/bin/sh
# install.sh -- put cmdchamp on this machine. run it from the clone:
#
#   ./install.sh
#
# the corpus goes to ~/.local/share/cmdchamp/game, the command to ~/.local/bin.
# run it again after a `git pull`: it swaps the new corpus in whole, so a
# cmdchamp open in another terminal never reads half of one. your progress
# lives in ~/.local/state/learn and is never touched -- reinstalling never
# costs you a streak.
set -eu

src=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
[ -f "$src/learn" ] && [ -d "$src/levels" ] || { echo "install: run this from the cmdchamp clone" >&2; exit 1; }

. "$src/lib/host"
ROOT=$src

# what it cannot run without: no sandbox library, no compiler, no editor (those
# are optional, below) -- just a shell that can read one key with a timeout, and
# the tools the engine leans on. say what is missing, with the exact
# line that gets it, before touching anything.
[ "$(uname -s 2>/dev/null)" = Darwin ] && {
	echo "install: macos is not supported: its bash 3.2 and BSD tools break the engine (see README)" >&2; exit 1; }
need=""; pk=""
for c in awk sed tar cmp; do
	command -v "$c" >/dev/null 2>&1 && continue
	# pkg_of reads its table with awk, so it cannot be asked about awk itself
	p=$(pkg_of "$c" 2>/dev/null) || p=$c
	[ "$c" = awk ] && p=gawk
	need="$need $c"; pk="$pk $p"
done
if command -v bash >/dev/null 2>&1; then
	# bash older than 4 has no fractional read -t, which the keyboard needs
	if bash -c 'read -t 0.1 -n 1 _k </dev/null' 2>&1 | grep -q 'invalid timeout'; then
		command -v busybox >/dev/null 2>&1 || { need="$need bash>=4"; pk="$pk bash"; }
	fi
elif ! command -v busybox >/dev/null 2>&1; then
	need="$need bash"; pk="$pk bash"
fi
if [ -n "$need" ]; then
	echo "install: missing:$need" >&2
	if [ -n "$HOST_INST" ]; then echo "  $HOST_INST$pk" >&2
	else echo "  install the packages that have them:$pk" >&2; fi
	exit 1
fi

# the corpus has a folder of its own, beside anything cmdchamp 1 left there
share="${XDG_DATA_HOME:-$HOME/.local/share}/cmdchamp/game"
if [ -n "${PREFIX:-}" ] && [ -d "$PREFIX/bin" ] && [ -z "${BINDIR:-}" ]; then bindir=$PREFIX/bin   # termux
else bindir="${BINDIR:-$HOME/.local/bin}"; fi
mkdir -p "$share" "$bindir"

# staged beside the live copy and swapped in by rename
stage="$share.new.$$"
rm -rf "$stage"; mkdir -p "$stage"
( cd "$src" && tar cf - --exclude=.git --exclude=.worktrees --exclude=.github --exclude=CLAUDE.md \
	--exclude=demo.gif --exclude=social-preview.png --exclude=PKGBUILD --exclude=.SRCINFO . ) \
	| ( cd "$stage" && tar xf - )
# a clone knows its version from git; a copy sent by ./push carries it in VERSION
v=$(cd "$src" && git describe --tags --always 2>/dev/null) || v=$(cat "$src/VERSION" 2>/dev/null) || v=unknown
echo "${v:-unknown}" > "$stage/VERSION"
rm -rf "$share.old"
mv "$share" "$share.old" && mv "$stage" "$share" && rm -rf "$share.old"

cp "$src/wrapper" "$bindir/cmdchamp"; chmod +x "$bindir/cmdchamp"

# an older install of this trainer under its first name: the same progress
# dir, so keep the name working and drop the old corpus it carried
if [ -f "$bindir/learn" ] && grep -q 'xos-learn' "$bindir/learn" 2>/dev/null; then
	cp "$src/wrapper" "$bindir/learn"; chmod +x "$bindir/learn"
	rm -rf "${XDG_DATA_HOME:-$HOME/.local/share}/xos-learn"
	echo "install: replaced the old learn launcher (same progress, new corpus)"
fi

# it is not installed until it runs
"$bindir/cmdchamp" stats >/dev/null 2>&1 || { echo "install: cmdchamp does not start after the copy" >&2; exit 1; }
echo "install: cmdchamp $(cat "$share/VERSION") -> $bindir/cmdchamp"

# what would make it better here, each with the line that gets it
. "$share/lib/host"
# shellcheck disable=SC2034 # pkg_of in lib/host reads it
ROOT=$share
miss=0
for c in bwrap cc vi; do
	[ "$c" = vi ] && [ -n "$EDIT_CMD" ] && continue
	command -v "$c" >/dev/null 2>&1 && continue
	case "$c" in
		bwrap) why="so answers run walled off from your files and network" ;;
		cc)    why="for the c track" ;;
		vi)    why="the editor the c track teaches" ;;
	esac
	[ "$miss" = 0 ] && echo "install: optional, but recommended:"
	printf '  %-6s %s\n         %s\n' "$c" "$why" "$(pkg_hint "$c")"
	miss=1
done
# the command to run: bare when the launcher's folder is on PATH, else the
# path to it, with the line that fixes PATH for good
case ":$PATH:" in
	*":$bindir:"*) run=cmdchamp ;;
	*)
		run=$bindir/cmdchamp
		echo "install: $bindir is not on your PATH. for this terminal, and then every one:"
		echo "  export PATH=\"$bindir:\$PATH\""
		echo "  echo 'export PATH=\"$bindir:\$PATH\"' >> ~/.bashrc" ;;
esac
echo "run it:  $run"
