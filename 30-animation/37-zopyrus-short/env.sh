# source env.sh: lets the shared scripts in 35-ea-nasir-short work on this film's shots, cuts and timing
_h="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; export FILM="$_h/../35-ea-nasir-short" PYTHONSAFEPATH=1 PYTHONPATH="$_h:$_h/../35-ea-nasir-short"
