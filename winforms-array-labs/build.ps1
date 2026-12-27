param([switch]$Check)

$ErrorActionPreference = 'Stop'
$root = $PSScriptRoot
$compiler = Join-Path $env:WINDIR 'Microsoft.NET\Framework64\v4.0.30319\csc.exe'
if (-not (Test-Path -LiteralPath $compiler)) {
    $compiler = Join-Path $env:WINDIR 'Microsoft.NET\Framework\v4.0.30319\csc.exe'
}
if (-not (Test-Path -LiteralPath $compiler)) { throw '.NET Framework C# compiler not found.' }
$bin = Join-Path $root 'bin'
New-Item -ItemType Directory -Force -Path $bin | Out-Null
$references = @('/nologo', '/langversion:5', '/utf8output', '/reference:System.Windows.Forms.dll', '/reference:System.Drawing.dll')
$exercises = @(
    @{ Folder='LAB5'; Logic='ArrayAnalysis.cs'; Name='LAB5' },
    @{ Folder='LAB6'; Logic='MatrixPositive.cs'; Name='LAB6' }
)

foreach ($exercise in $exercises) {
    $folder = Join-Path $root $exercise.Folder
    $name = $exercise.Name
    $common = @("$folder\Form1.cs", "$folder\Form1.Designer.cs", "$folder\$($exercise.Logic)")
    & $compiler @references /target:winexe "/out:$bin\$name.exe" @common "$folder\Program.cs"
    if ($LASTEXITCODE -ne 0) { throw "$name build failed." }
    Write-Output "Built $bin\$name.exe"
    if ($Check) {
        & $compiler @references /target:exe "/out:$bin\$name.Checks.exe" @common "$folder\Checks.cs"
        if ($LASTEXITCODE -ne 0) { throw "$name checks build failed." }
        $out = Join-Path $root 'outputs'
        New-Item -ItemType Directory -Force -Path $out | Out-Null
        & "$bin\$name.Checks.exe" | Tee-Object -FilePath "$out\$name-report.txt"
        if ($LASTEXITCODE -ne 0) { throw "$name checks failed." }
    }
}
