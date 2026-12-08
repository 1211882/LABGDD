param(
    [Parameter(Mandatory=$true)][string]$ExportDirectory,
    [Parameter(Mandatory=$true)][string]$ManifestSha256
)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Windows.Forms.DataVisualization
$projectRoot = Split-Path $PSScriptRoot -Parent
$inputRoot = (Resolve-Path -LiteralPath $ExportDirectory).Path
$ownedRoot = (Resolve-Path -LiteralPath (Join-Path $projectRoot 'data/delivery')).Path
if (-not $inputRoot.StartsWith($ownedRoot + '', [StringComparison]::OrdinalIgnoreCase)) {
    throw 'An explicit V2-owned export run is required'
}
$manifest = Join-Path $inputRoot 'manifest.json'
if ((Get-FileHash -LiteralPath $manifest -Algorithm SHA256).Hash -ne $ManifestSha256) {
    throw 'Export manifest identity mismatch'
}
$report = Get-Content -LiteralPath $manifest -Raw | ConvertFrom-Json
foreach ($artifact in $report.artifacts) {
    if ($artifact.path -ne [IO.Path]::GetFileName($artifact.path)) { throw 'Unsafe artifact path' }
    $actual = (Get-FileHash -LiteralPath (Join-Path $inputRoot $artifact.path) -Algorithm SHA256).Hash
    if ($actual -ne $artifact.sha256) { throw 'Export artifact checksum mismatch' }
}
$outputRoot = Join-Path $ownedRoot ('figures/run=' + [guid]::NewGuid().ToString())
New-Item -ItemType Directory -Path $outputRoot | Out-Null
$rows = Import-Csv -LiteralPath (Join-Path $inputRoot 'predictions.csv')
$counts = @{}
foreach ($model in @('persistence', 'training_mean', 'intraday_har_ols')) {
    $selected = @($rows | Where-Object {
        $_.model -eq $model -and $_.horizon -eq '5' -and $_.symbol -eq 'AAPL' -and
        $_.session_id -eq '2026-10-19' -and $_.paired_evaluation_eligible -eq 'True'
    } | Sort-Object origin)
    if ($selected.Count -eq 0) { throw 'No real paired H5 validation rows' }
    $chart = New-Object System.Windows.Forms.DataVisualization.Charting.Chart
    try {
        $chart.Width = 1600; $chart.Height = 900
        $chart.BackColor = [Drawing.Color]::White
        $area = New-Object System.Windows.Forms.DataVisualization.Charting.ChartArea
        $area.AxisX.Title = 'Origin (UTC), 2026-10-19; AAPL, IEX, raw 1Min'
        $area.AxisX.LabelStyle.Format = 'HH:mm'
        $area.AxisY.Title = 'Forward H5 realized volatility (log-return units)'
        $area.AxisY.Minimum = 0
        $area.AxisX.MajorGrid.LineColor = [Drawing.Color]::LightGray
        $area.AxisY.MajorGrid.LineColor = [Drawing.Color]::LightGray
        $chart.ChartAreas.Add($area)
        $chart.Titles.Add("$model : retrospective development; NOT strict PIT/final test") | Out-Null
        $legend = New-Object System.Windows.Forms.DataVisualization.Charting.Legend
        $chart.Legends.Add($legend)
        foreach ($name in @('actual', 'prediction')) {
            $series = New-Object System.Windows.Forms.DataVisualization.Charting.Series($name)
            $series.ChartType = 'Line'; $series.BorderWidth = 2; $series.XValueType = 'DateTime'
            $series.Color = if ($name -eq 'actual') { [Drawing.Color]::Firebrick } else { [Drawing.Color]::RoyalBlue }
            foreach ($row in $selected) {
                $instant = [DateTimeOffset]::Parse($row.origin).UtcDateTime.ToOADate()
                $value = [double]::Parse($row.$name, [Globalization.CultureInfo]::InvariantCulture)
                $series.Points.AddXY($instant, $value) | Out-Null
            }
            $chart.Series.Add($series)
        }
        $chart.SaveImage((Join-Path $outputRoot "$model.png"), 'Png')
        $counts[$model] = $selected.Count
    } finally { $chart.Dispose() }
}
$evidence = @{
    mode='retrospective_development_not_strict_pit'; symbol='AAPL'; session='2026-10-19'; horizon=5
    export_manifest_sha256=$ManifestSha256; samples=$counts
    renderer='System.Windows.Forms.DataVisualization.Charting'; width=1600; height=900
    script_sha256=(Get-FileHash -LiteralPath $PSCommandPath -Algorithm SHA256).Hash.ToLowerInvariant()
    artifacts=@(Get-ChildItem -LiteralPath $outputRoot -File | ForEach-Object {
        @{path=$_.Name; sha256=(Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash.ToLowerInvariant()}
    })
}
$evidence | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath (Join-Path $outputRoot 'manifest.json') -Encoding UTF8
Write-Output $outputRoot
