$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.IO.Compression.FileSystem
Add-Type -AssemblyName System.IO.Compression

$projectRoot = (Resolve-Path $PSScriptRoot).Path
$archivePath = Join-Path $projectRoot 'medibook-18-phase3.zip'
$stream = [IO.File]::Open($archivePath, [IO.FileMode]::Create, [IO.FileAccess]::Write)
try {
    $archive = [IO.Compression.ZipArchive]::new($stream, [IO.Compression.ZipArchiveMode]::Create)
    try {
        Get-ChildItem -LiteralPath $projectRoot -Recurse -File -Force | ForEach-Object {
            $relative = $_.FullName.Substring($projectRoot.Length + 1).Replace('\', '/')
            if ($relative -match '^medibook-18-phase[0-9]+\.zip$' -or
                $relative -match '(^|/)(\.git|\.venv|__pycache__|target)(/|$)' -or
                $relative -match '\.pyc$') { return }
            [void][IO.Compression.ZipFileExtensions]::CreateEntryFromFile(
                $archive, $_.FullName, ('medibook-18/' + $relative),
                [IO.Compression.CompressionLevel]::Optimal)
        }
    } finally {
        $archive.Dispose()
    }
} finally {
    $stream.Dispose()
}
Write-Output $archivePath
