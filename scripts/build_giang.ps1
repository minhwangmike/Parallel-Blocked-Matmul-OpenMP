$ErrorActionPreference = 'Stop'
Push-Location (Split-Path $PSScriptRoot -Parent)
try {
    New-Item -ItemType Directory -Force build | Out-Null
    foreach ($target in @('dot_bench', 'test_dot_product')) {
        $source = if ($target -eq 'dot_bench') { 'apps/dot_bench.cpp' } else { 'tests/test_dot_product.cpp' }
        & g++ -std=c++17 -O3 -Wall -Wextra -Wpedantic -fopenmp -I include src/dot_product.cpp $source -o "build/$target.exe"
        if ($LASTEXITCODE -ne 0) { throw "Build failed: $target" }
    }
    & ./build/test_dot_product.exe
    if ($LASTEXITCODE -ne 0) { throw 'Tests failed' }
} finally { Pop-Location }
