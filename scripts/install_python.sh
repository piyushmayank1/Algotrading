#!/usr/bin/env bash
# Installs Python 3 (if missing) and ensures it's available on PATH.
# Supports Linux (apt/dnf/yum/pacman) and macOS (Homebrew).
set -euo pipefail

MIN_PYTHON_VERSION="3.9"

version_ge() {
    # returns 0 if $1 >= $2
    [ "$(printf '%s\n%s\n' "$2" "$1" | sort -V | head -n1)" = "$2" ]
}

find_python() {
    for candidate in python3 python; do
        if command -v "$candidate" >/dev/null 2>&1; then
            local ver
            ver="$("$candidate" -c 'import sys; print("%d.%d" % sys.version_info[:2])' 2>/dev/null || echo "0.0")"
            if version_ge "$ver" "$MIN_PYTHON_VERSION"; then
                command -v "$candidate"
                return 0
            fi
        fi
    done
    return 1
}

install_python() {
    echo "Python >= $MIN_PYTHON_VERSION not found. Installing..."
    case "$(uname -s)" in
        Darwin)
            if ! command -v brew >/dev/null 2>&1; then
                echo "Homebrew is required to install Python on macOS." >&2
                echo "Install it from https://brew.sh and re-run this script." >&2
                exit 1
            fi
            brew install python
            ;;
        Linux)
            if command -v apt-get >/dev/null 2>&1; then
                sudo apt-get update
                sudo apt-get install -y python3 python3-venv python3-pip
            elif command -v dnf >/dev/null 2>&1; then
                sudo dnf install -y python3 python3-pip
            elif command -v yum >/dev/null 2>&1; then
                sudo yum install -y python3 python3-pip
            elif command -v pacman >/dev/null 2>&1; then
                sudo pacman -Sy --noconfirm python python-pip
            else
                echo "No supported package manager found (apt-get/dnf/yum/pacman)." >&2
                exit 1
            fi
            ;;
        *)
            echo "Unsupported OS: $(uname -s)" >&2
            exit 1
            ;;
    esac
}

add_to_path() {
    local python_bin_dir
    python_bin_dir="$(dirname "$1")"

    case ":$PATH:" in
        *":$python_bin_dir:"*)
            echo "PATH already includes $python_bin_dir"
            return
            ;;
    esac

    local shell_rc
    case "$(basename "${SHELL:-bash}")" in
        zsh) shell_rc="$HOME/.zshrc" ;;
        *) shell_rc="$HOME/.bashrc" ;;
    esac

    local export_line="export PATH=\"$python_bin_dir:\$PATH\""
    if ! grep -qF "$export_line" "$shell_rc" 2>/dev/null; then
        {
            echo ""
            echo "# Added by scripts/install_python.sh"
            echo "$export_line"
        } >> "$shell_rc"
        echo "Added $python_bin_dir to PATH in $shell_rc"
        echo "Run 'source $shell_rc' or open a new shell for it to take effect."
    fi
}

main() {
    local python_path
    if python_path="$(find_python)"; then
        echo "Found Python at $python_path"
    else
        install_python
        if ! python_path="$(find_python)"; then
            echo "Python installation failed or is still not on PATH." >&2
            exit 1
        fi
        echo "Installed Python at $python_path"
    fi

    add_to_path "$python_path"
    "$python_path" --version
}

main "$@"
