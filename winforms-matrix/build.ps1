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
$common = @("$root\Form1.cs", "$root\Form1.Designer.cs", "$root\MatrixAnalysis.cs")
$references = @('/nologo', '/langversion:5', '/utf8output', '/reference:System.Windows.Forms.dll', '/reference:System.Drawing.dll')

& $compiler @references /target:winexe "/out:$bin\MatrixHomework.exe" @common "$root\Program.cs"
if ($LASTEXITCODE -ne 0) { throw 'Application build failed.' }
Write-Output "Built $bin\MatrixHomework.exe"

if ($Check) {
    & $compiler @references /target:exe "/out:$bin\MatrixHomework.Checks.exe" @common "$root\Checks.cs"
    if ($LASTEXITCODE -ne 0) { throw 'Checks build failed.' }
    $out = Join-Path $root 'outputs'
    New-Item -ItemType Directory -Force -Path $out | Out-Null
    & "$bin\MatrixHomework.Checks.exe" | Tee-Object -FilePath "$out\report.txt"
    if ($LASTEXITCODE -ne 0) { throw 'Checks failed.' }
}
