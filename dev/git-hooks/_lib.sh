# Shared helpers for the studio git hooks (POSIX sh; Git for Windows runs these too).
# Installed per clone by setup/onboard.ps1:  git config core.hooksPath dev/git-hooks
ROOT=$(git rev-parse --show-toplevel)
PROTECTED_RE='^(main|master)$'
ZERO=0000000000000000000000000000000000000000

find_python() {
	for p in python3 python py; do
		if command -v "$p" >/dev/null 2>&1 && "$p" -c 1 >/dev/null 2>&1; then
			echo "$p"
			return 0
		fi
	done
	return 1
}

say() { printf '%s\n' "studio-guard: $*" >&2; }
