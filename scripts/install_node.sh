#!/usr/bin/env bash
# Installs Node.js (if missing) and ensures it's available on PATH.
# Supports Linux (apt/dnf/yum/pacman) and macOS (Homebrew).
set -euo pipefail

MIN_NODE_VERSION="18.0.0"

version_ge() {
    # returns 0 if $1 >= $2
    [ "$(printf '%s\n%s\n' "$2" "$1" | sort -V | head -n1)" = "$2" ]
}

find_node() {
    if command -v node >/dev/null 2>&1; then
        local ver
        ver="$(node -v 2>/dev/null | sed 's/^v//')"
        if version_ge "$ver" "$MIN_NODE_VERSION"; then
            command -v node
            return 0
        fi
    fi
    return 1
}

install_node() {
    echo "Node.js >= $MIN_NODE_VERSION not found. Installing..."
    case "$(uname -s)" in
        Darwin)
            if ! command -v brew >/dev/null 2>&1; then
                echo "Homebrew is required to install Node.js on macOS." >&2
                echo "Install it from https://brew.sh and re-run this script." >&2
                exit 1
            fi
            brew install node
            ;;
        Linux)
            if command -v apt-get >/dev/null 2>&1; then
                curl -fsSL https://deb.nodesource.com/setup_20.x | sudo -E bash -
                sudo apt-get install -y nodejs
            elif command -v dnf >/dev/null 2>&1; then
                curl -fsSL https://rpm.nodesource.com/setup_20.x | sudo -E bash -
                sudo dnf install -y nodejs
            elif command -v yum >/dev/null 2>&1; then
                curl -fsSL https://rpm.nodesource.com/setup_20.x | sudo -E bash -
                sudo yum install -y nodejs
            elif command -v pacman >/dev/null 2>&1; then
                sudo pacman -Sy --noconfirm nodejs npm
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
    local node_bin_dir
    node_bin_dir="$(dirname "$1")"

    case ":$PATH:" in
        *":$node_bin_dir:"*)
            echo "PATH already includes $node_bin_dir"
            return
            ;;
    esac

    local shell_rc
    case "$(basename "${SHELL:-bash}")" in
        zsh) shell_rc="$HOME/.zshrc" ;;
        *) shell_rc="$HOME/.bashrc" ;;
    esac

    local export_line="export PATH=\"$node_bin_dir:\$PATH\""
    if ! grep -qF "$export_line" "$shell_rc" 2>/dev/null; then
        {
            echo ""
            echo "# Added by scripts/install_node.sh"
            echo "$export_line"
        } >> "$shell_rc"
        echo "Added $node_bin_dir to PATH in $shell_rc"
        echo "Run 'source $shell_rc' or open a new shell for it to take effect."
    fi
}

main() {
    local node_path
    if node_path="$(find_node)"; then
        echo "Found Node.js at $node_path"
    else
        install_node
        if ! node_path="$(find_node)"; then
            echo "Node.js installation failed or is still not on PATH." >&2
            exit 1
        fi
        echo "Installed Node.js at $node_path"
    fi

    add_to_path "$node_path"
    "$node_path" --version
}

main "$@"
