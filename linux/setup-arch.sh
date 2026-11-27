#!/usr/bin/env bash
set -euo pipefail
sudo pacman -Syu --needed base-devel cmake rustup ocaml dune opam git
rustup default stable
