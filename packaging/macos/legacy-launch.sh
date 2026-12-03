#!/bin/sh
set -eu

if [ "$(uname -s)" != Darwin ] || [ "$(uname -m)" != x86_64 ]; then
    echo "Horizon Legacy requires an x86_64 macOS environment." >&2
    exit 1
fi
version=$(sw_vers -productVersion)
case "${version%%.*}" in
    ''|*[!0-9]*) echo "Cannot determine the macOS version." >&2; exit 1 ;;
esac
if [ "${version%%.*}" -lt 11 ]; then
    echo "Horizon Legacy requires macOS 11 or later (found $version)." >&2
    exit 1
fi

if [ -z "${JAVA_HOME:-}" ]; then
    JAVA_HOME=$(/usr/libexec/java_home -F -v 25 -a x86_64 2>/dev/null) || JAVA_HOME=
fi
if [ -n "$JAVA_HOME" ]; then
    export JAVA_HOME
    export PATH="$JAVA_HOME/bin:$PATH"
fi

bundle=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd -P)
export HORIZON_LAUNCHER_HOME="$bundle/data"
export HORIZON_LAUNCHER_NO_SELF_UPDATE=1
export HORIZON_LEGACY_GPU="${HORIZON_LEGACY_GPU:-1}"
export HORIZON_PREPARE_JOBS="${HORIZON_PREPARE_JOBS:-1}"
exec "$bundle/horizon-launcher" "$@"
