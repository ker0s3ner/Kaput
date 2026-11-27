#!/usr/bin/env bash
set -euo pipefail
sudo dnf group install -y "Development Tools"
sudo dnf install -y cmake gcc-c++ curl git opam
if ! command -v rustup >/dev/null 2>&1; then curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y; fi
