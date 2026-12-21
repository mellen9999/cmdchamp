# hook.sh -- learn's fumble hook: source it from your shell's rc file
# (~/.bashrc, ~/.zshrc, ~/.profile) and `learn fumbles on` starts it.
#
# when a command you typed at your real prompt fails, the hook writes its
# NAME -- only the name, and only if learn has a page for it -- to a queue
# learn reads next time it opens. never a flag, a path, an argument, a time
# or the status. no queue file (fumbles off), and it costs nothing: one test.
_fumble() {
	_fq="${XDG_STATE_HOME:-$HOME/.local/state}/learn/fumbles" _fs="${1:-0}" _fl='' _fp=''
	[ "$_fs" = 0 ] && return 0
	[ -f "$_fq" ] || return 0
	# the last line typed: the shell's own history where it has fc, else the
	# history file (a shell with neither records nothing)
	_fl=$(fc -ln -1 2>/dev/null) || _fl=
	[ -n "$_fl" ] || { while IFS= read -r _fp; do _fl=$_fp; done < "${HISTFILE:-$HOME/.ash_history}"; } 2>/dev/null
	set -f; set -- $_fl; set +f
	_fl=
	for _fp in "$@"; do
		case "$_fp" in -*|*=*|env|time|nice|command|builtin|exec|sudo) continue ;; esac
		_fl=${_fp##*/}; break
	done
	case "$_fl" in ''|*[!A-Za-z0-9._-]*) return 0 ;; esac
	# 1 from these is an answer, not a mistake: grep found nothing, two files
	# differ. a usage error is 2, and that still counts.
	case "$_fl:$_fs" in
		false:*|test:*|'[':*) return 0 ;;
		grep:1|egrep:1|fgrep:1|cmp:1|diff:1|expr:1|pgrep:1|pkill:1|ping:1|which:1|kill:1) return 0 ;;
	esac
	[ -f "${LEARN_ROOT:-$HOME/.local/share/learn}/ref/$_fl" ] && echo "$_fl" >> "$_fq"
	return 0
}
if [ -n "${ZSH_VERSION:-}" ]; then
	_fumble_precmd() { _fumble $?; }
	eval 'precmd_functions+=(_fumble_precmd)'
elif [ -n "${BASH_VERSION:-}" ]; then
	PROMPT_COMMAND="_fumble \$?${PROMPT_COMMAND:+; $PROMPT_COMMAND}"
else
	PS1='$(_fumble $?)'"$PS1"
fi
