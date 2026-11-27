# Kaput

Kaput is being rewritten as a small native toolkit in **Rust, C++, and OCaml**, with a macOS desktop launcher. The Python program remains in the repository as the legacy implementation; the native rewrite is a staged replacement, not yet a feature-for-feature port.

## Native edition currently implemented

All three native CLIs provide first-run setup, DNS resolution, bounded TCP connect checks, and Base64 encoding. Rust also provides SHA-256. The macOS GUI bundles the Rust CLI and offers these actions in a desktop workspace. Results are observations; a closed/filtered TCP result cannot distinguish a closed service from filtering.

The native edition does not yet port the Python application's full OSINT, web testing, vulnerability, device, or reporting modules. Brute-force, flooding, traffic interception, persistence, and payload-generation features are not included in this native baseline. The older Python application is still available through `python pentest_terminal.py` if its dependencies are installed; see the original project documentation for its limitations.

## macOS: Intel and Apple Silicon

Install Xcode Command Line Tools, Rust, and CMake. Build the current machine's app and disk image:

```sh
xcode-select --install
brew install rustup-init cmake
rustup-init -y
source "$HOME/.cargo/env"
./scripts/build-macos.sh
```

The script creates `dist/macos-<architecture>/Kaput.app` and `Kaput-<architecture>.dmg`. Open the DMG and drag **Kaput.app** onto **Applications**. On first launch, the app asks for an optional default target. The same script can build Intel, Apple Silicon, or a universal Rust + GUI application:

```sh
./scripts/build-macos.sh arm64
./scripts/build-macos.sh x86_64
./scripts/build-macos.sh universal
```

A universal build needs Apple's SDK and both Rust targets; the script installs the targets with `rustup`. The DMG bundles the universal Rust CLI and GUI. To make a universal C++ CLI separately, build with CMake’s universal architecture setting. OCaml compiles for the host architecture; build it once per architecture (or under Rosetta for Intel). The C++ and OCaml command-line versions can also be built locally:

```sh
cmake -S native/cpp -B build/cpp && cmake --build build/cpp --config Release
# Universal C++ binary on macOS:
cmake -S native/cpp -B build/cpp-universal -DCMAKE_OSX_ARCHITECTURES="arm64;x86_64"
cmake --build build/cpp-universal --config Release
cd native/ocaml && dune build && dune exec ./bin/main.exe
```

## Linux setup and builds

Debian / Ubuntu:

```sh
sudo apt update
sudo apt install -y build-essential cmake pkg-config curl git
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y
. "$HOME/.cargo/env"
cargo build --release --manifest-path native/rust/Cargo.toml
cmake -S native/cpp -B build/cpp -DCMAKE_BUILD_TYPE=Release
cmake --build build/cpp -j
```

Fedora:

```sh
sudo dnf group install -y "Development Tools"
sudo dnf install -y cmake gcc-c++ curl git opam
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y
. "$HOME/.cargo/env"
```

Arch Linux:

```sh
sudo pacman -Syu --needed base-devel cmake rustup ocaml dune opam git
rustup default stable
```

The corresponding setup scripts are `linux/setup-debian.sh`, `linux/setup-fedora.sh`, and `linux/setup-arch.sh`. After installing prerequisites, build Rust and C++ with the commands above. For OCaml, install Dune with your distribution or `opam`, then run:

```sh
cd native/ocaml
dune build
dune exec ./bin/main.exe
```

## Windows

Install Visual Studio Build Tools with the C++ workload, CMake, and Rust's MSVC toolchain. In a **Developer PowerShell**:

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\windows\build.ps1
```

To build OCaml, install OCaml and Dune through `opam`, then run `dune build` from `native/ocaml`. The Windows script currently produces CLI executables; a Windows GUI installer is not included yet.

## Native commands

The CLI menu supports DNS lookup, TCP checks, and Base64 in all three languages; Rust additionally supports SHA-256. Port ranges accept comma-separated ports or ranges, capped at 4,096 ports per run. TCP checks use connect attempts and do not perform raw SYN scans.

- Rust: `cargo run --manifest-path native/rust/Cargo.toml --`
- C++: build with CMake, then run `kaput` / `kaput.exe`
- OCaml: `cd native/ocaml && dune exec ./bin/main.exe`

Use the software only on systems and networks you own or are explicitly authorized to assess.
