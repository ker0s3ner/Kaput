$ErrorActionPreference = "Stop"
# Run from a Visual Studio Developer PowerShell with Rust MSVC target installed.
$Root = Split-Path -Parent $PSScriptRoot
rustup target add x86_64-pc-windows-msvc
cargo build --release --manifest-path "$Root/native/rust/Cargo.toml" --target x86_64-pc-windows-msvc
cmake -S "$Root/native/cpp" -B "$Root/dist/windows-cpp" -A x64
cmake --build "$Root/dist/windows-cpp" --config Release
Write-Host "Rust: $Root/native/rust/target/x86_64-pc-windows-msvc/release/kaput.exe"
Write-Host "C++:  $Root/dist/windows-cpp/Release/kaput.exe"
Write-Host "OCaml: install OCaml + dune with opam, then run: cd native/ocaml; dune build"
