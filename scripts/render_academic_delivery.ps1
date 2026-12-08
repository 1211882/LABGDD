param(
    [Parameter(Mandatory=$true)][string]$SubmissionRoot,
    [Parameter(Mandatory=$true)][string]$AuditSha256,
    [string]$VerifiedFiguresManifest = '',
    [string]$FiguresManifestSha256 = ''
)
$ErrorActionPreference = 'Stop'
$AuditSha256=$AuditSha256.ToLowerInvariant()
$FiguresManifestSha256=$FiguresManifestSha256.ToLowerInvariant()
Add-Type -AssemblyName System.Windows.Forms.DataVisualization
$projectRoot = Split-Path $PSScriptRoot -Parent
$ownedRoot = (Resolve-Path -LiteralPath (Join-Path $projectRoot 'data/submission')).Path
$inputRoot = (Resolve-Path -LiteralPath $SubmissionRoot).Path
if (-not $inputRoot.StartsWith($ownedRoot + [IO.Path]::DirectorySeparatorChar, [StringComparison]::OrdinalIgnoreCase)) {
    throw 'V2-owned submission directory required'
}
$auditFile = Join-Path $inputRoot 'audit.json'
if ((Get-FileHash -LiteralPath $auditFile -Algorithm SHA256).Hash -ne $AuditSha256) {
    throw 'Audit identity mismatch'
}
$audit = Get-Content -LiteralPath $auditFile -Raw -Encoding UTF8 | ConvertFrom-Json
if ($audit.status -ne 'verified' -or $audit.real_bars -ne 32682) { throw 'Verified audit required' }
$renderRoot = Join-Path $inputRoot ('render/run=' + [guid]::NewGuid().ToString())
$figures = Join-Path $renderRoot 'figures'
$reportDirectory = Join-Path $renderRoot 'report'
New-Item -ItemType Directory -Path $figures -ErrorAction Stop | Out-Null
New-Item -ItemType Directory -Path $reportDirectory -ErrorAction Stop | Out-Null
$invariant = [Globalization.CultureInfo]::InvariantCulture

function New-ScientificChart([string]$title, [string]$vertical, [bool]$timeAxis) {
    $chart = New-Object System.Windows.Forms.DataVisualization.Charting.Chart
    $chart.Width = 1600; $chart.Height = 900; $chart.BackColor = [Drawing.Color]::White
    $area = New-Object System.Windows.Forms.DataVisualization.Charting.ChartArea
    $area.AxisX.TitleFont = New-Object Drawing.Font('Arial', 22)
    $area.AxisY.TitleFont = New-Object Drawing.Font('Arial', 22)
    $area.AxisX.LabelStyle.Font = New-Object Drawing.Font('Arial', 18)
    $area.AxisY.LabelStyle.Font = New-Object Drawing.Font('Arial', 18)
    $area.AxisY.Title = $vertical
    $area.AxisX.MajorGrid.LineColor = [Drawing.Color]::LightGray
    $area.AxisY.MajorGrid.LineColor = [Drawing.Color]::LightGray
    if ($timeAxis) { $area.AxisX.LabelStyle.Format = 'HH:mm'; $area.AxisX.Title = 'Origin (UTC)' }
    $chart.ChartAreas.Add($area)
    $heading = New-Object System.Windows.Forms.DataVisualization.Charting.Title
    $heading.Text = $title; $heading.Font = New-Object Drawing.Font('Arial', 22)
    $chart.Titles.Add($heading)
    $legend = New-Object System.Windows.Forms.DataVisualization.Charting.Legend
    $legend.Font = New-Object Drawing.Font('Arial', 18)
    $legend.Docking = 'Bottom'; $chart.Legends.Add($legend)
    return $chart
}

if ($VerifiedFiguresManifest) {
    $figureManifestPath = (Resolve-Path -LiteralPath $VerifiedFiguresManifest).Path
    if (-not $figureManifestPath.StartsWith($inputRoot + [IO.Path]::DirectorySeparatorChar, [StringComparison]::OrdinalIgnoreCase) -or
        (Get-FileHash -LiteralPath $figureManifestPath -Algorithm SHA256).Hash -ne $FiguresManifestSha256) {
        throw 'Verified figure manifest identity mismatch'
    }
    $priorFigures = Get-Content -LiteralPath $figureManifestPath -Raw -Encoding UTF8 | ConvertFrom-Json
    if ($priorFigures.audit_sha256 -ne $AuditSha256 -or $priorFigures.artifacts.Count -ne 6) { throw 'Figure audit binding mismatch' }
    foreach ($artifact in $priorFigures.artifacts) {
        if ($artifact.path -ne [IO.Path]::GetFileName($artifact.path)) { throw 'Unsafe figure path' }
        $sourceFigure = Join-Path (Split-Path $figureManifestPath -Parent) ('figures/' + $artifact.path)
        if ((Get-FileHash -LiteralPath $sourceFigure -Algorithm SHA256).Hash -ne $artifact.sha256) { throw 'Figure checksum mismatch' }
        Copy-Item -LiteralPath $sourceFigure -Destination (Join-Path $figures $artifact.path)
    }
} else {
$palette = @([Drawing.Color]::RoyalBlue, [Drawing.Color]::DarkOrange, [Drawing.Color]::SeaGreen)
$comparisons = Import-Csv -LiteralPath (Join-Path $inputRoot 'private_data/model_comparisons_all.csv')
foreach ($metric in @('MAE', 'RMSE')) {
    $chart = New-ScientificChart "$metric by horizon: retrospective validation, not final test" 'Log-return volatility units' $false
    try {
        $chart.ChartAreas[0].AxisX.Title = 'Forecast horizon (minutes)'
        $chart.ChartAreas[0].AxisY.Minimum = 0
        $k = 0
        foreach ($model in @('persistence', 'training_mean', 'intraday_har_ols')) {
            $series = New-Object System.Windows.Forms.DataVisualization.Charting.Series($model)
            $series.ChartType = 'Column'; $series.Color = $palette[$k]; $k++
            foreach ($h in @(5,15,30,60)) {
                $row = @($comparisons | Where-Object { $_.model -eq $model -and [int]$_.horizon -eq $h })
                if ($row.Count -ne 1) { throw 'Comparison population is not unique' }
                $series.Points.AddXY([string]$h, [double]::Parse($row[0].$metric, $invariant)) | Out-Null
            }
            $chart.Series.Add($series)
        }
        $chart.SaveImage((Join-Path $figures "$metric.png"), 'Png')
    } finally { $chart.Dispose() }
}

$predictions = Import-Csv -LiteralPath (Join-Path $inputRoot 'private_data/predictions.csv')
foreach ($model in @('persistence', 'training_mean', 'intraday_har_ols')) {
    $selected = @($predictions | Where-Object {
        $_.model -eq $model -and $_.symbol -eq 'AAPL' -and $_.horizon -eq '5' -and
        $_.session_id -eq '2026-10-19' -and $_.paired_evaluation_eligible -eq 'True'
    } | Sort-Object origin)
    if ($selected.Count -ne 325) { throw 'Unexpected figure sample count' }
    $chart = New-ScientificChart "AAPL H5 $model : 2026-10-19, retrospective only" 'Forward RV (log-return units)' $true
    try {
        $chart.ChartAreas[0].AxisY.Minimum = 0
        foreach ($name in @('actual', 'prediction')) {
            $series = New-Object System.Windows.Forms.DataVisualization.Charting.Series($name)
            $series.ChartType = 'Line'; $series.BorderWidth = 3; $series.XValueType = 'DateTime'
            $series.Color = if ($name -eq 'actual') { [Drawing.Color]::Firebrick } else { [Drawing.Color]::RoyalBlue }
            foreach ($row in $selected) {
                $series.Points.AddXY([DateTimeOffset]::Parse($row.origin).UtcDateTime.ToOADate(),
                    [double]::Parse($row.$name, $invariant)) | Out-Null
            }
            $chart.Series.Add($series)
        }
        $chart.SaveImage((Join-Path $figures "$model.png"), 'Png')
    } finally { $chart.Dispose() }
}

$prices = Import-Csv -LiteralPath (Join-Path $inputRoot 'private_data/canonical_prices.csv')
$chart = New-ScientificChart 'Last observed minute close per session (IEX raw; not official auction close)' 'Raw price (provider units)' $true
try {
    $chart.ChartAreas[0].AxisX.Title = 'Requested session, September-October 2026 (UTC)'
    $chart.ChartAreas[0].AxisX.LabelStyle.Format = 'MM-dd'
    $k = 0
    foreach ($symbol in @('AAPL','MSFT')) {
        $series = New-Object System.Windows.Forms.DataVisualization.Charting.Series($symbol)
        $series.ChartType = 'Line'; $series.BorderWidth = 3; $series.XValueType = 'DateTime'
        $series.Color = $palette[$k]; $k++
        $groups = $prices | Where-Object {$_.symbol -eq $symbol} | Group-Object session_id | Sort-Object Name
        foreach ($group in $groups) {
            $row = $group.Group | Sort-Object event_time | Select-Object -Last 1
            $series.Points.AddXY([DateTimeOffset]::Parse($row.event_time).UtcDateTime.ToOADate(),
                [double]::Parse($row.close, $invariant)) | Out-Null
        }
        $chart.Series.Add($series)
    }
    $chart.SaveImage((Join-Path $figures 'session-prices.png'), 'Png')
} finally { $chart.Dispose() }

}
$word = $null; $document = $null
Write-Output 'Scientific figures rendered from the verified private data'
function Add-ReportParagraph([string]$text, [int]$style) {
    $selection = $word.Selection
    $selection.EndKey(6) | Out-Null
    $selection.Style = $style
    $clean = $text -replace '`','' -replace '\*\*',''
    $clean = [regex]::Replace($clean, '\[([^\]]+)\]\(([^)]+)\)', '$1 ($2)')
    $selection.TypeText($clean); $selection.TypeParagraph()
}
function Add-ReportTable([string[]]$lines) {
    $rows = @($lines | Where-Object { $_ -notmatch '^\|[\s\-:|]+$' })
    $columns = $rows[0].Trim('|').Split('|').Count
    $word.Selection.EndKey(6) | Out-Null
    $table = $document.Tables.Add($word.Selection.Range, $rows.Count, $columns)
    $table.AutoFitBehavior(2); $table.Range.Font.Size = 9
    for ($i=0; $i -lt $rows.Count; $i++) {
        $cells = $rows[$i].Trim('|').Split('|')
        for ($j=0; $j -lt $columns; $j++) { $table.Cell($i+1,$j+1).Range.Text = $cells[$j].Trim() }
    }
    $table.Rows.Item(1).Range.Bold = -1
    $table.Rows.Item(1).HeadingFormat = -1
    $table.Borders.Enable = 1
    $word.Selection.EndKey(6) | Out-Null; $word.Selection.TypeParagraph()
}
try {
    $word = New-Object -ComObject Word.Application
    $word.Visible = $false; $word.DisplayAlerts = 0; $word.AutomationSecurity = 3
    $document = $word.Documents.Add()
    $document.PageSetup.PaperSize = 7
    $document.PageSetup.LeftMargin = 60; $document.PageSetup.RightMargin = 60
    $document.PageSetup.TopMargin = 56; $document.PageSetup.BottomMargin = 56
    $document.Styles.Item(-1).Font.Name = 'Calibri'; $document.Styles.Item(-1).Font.Size = 11
    $document.Styles.Item(-1).ParagraphFormat.SpaceAfter = 6
    $document.Sections.Item(1).Footers.Item(1).Range.Text = 'LABGDD V2 | Exploratory retrospective delivery | Not strict PIT'
    $document.Sections.Item(1).Footers.Item(1).Range.Font.Size = 9
    Add-ReportParagraph 'LABGDD V2: Academic Technical Report' -63
    Add-ReportParagraph 'Verified historical evidence, retrospective baselines and observable replay' -1
    Add-ReportParagraph '8 December 2026 | Submission deadline: 13 December 2026' -1
    Add-ReportParagraph 'Two-symbol exploratory pilot. No authoritative financial publication, final holdout result or genuine live streaming claim.' -1
    $word.Selection.InsertBreak(7)
    Add-ReportParagraph 'Report guide' -2
    Add-ReportParagraph 'Scope and architecture; acquisition and quality; financial definitions; retrospective ML; replay and reporting; limitations; references; verified quantitative results and figures.' -1
    $word.Selection.EndKey(6) | Out-Null; $word.Selection.InsertBreak(7)
    $source = Join-Path $projectRoot 'docs/report/FINAL_ACADEMIC_REPORT.md'
    $lines = [IO.File]::ReadAllLines($source, [Text.Encoding]::UTF8)
    $fenced = $false; $tableLines = @(); $paragraphLines = @()
    foreach ($line in $lines) {
        if ($line.StartsWith('```')) {
            if ($line.StartsWith('```mermaid')) {
                Add-ReportParagraph 'Architecture: authorized REST -> immutable Bronze -> native Spark Silver -> individual measurements -> candidate features/targets -> retrospective diagnostics -> private BI exports. Historical replay -> Prometheus -> Grafana.' -1
            }
            $fenced = -not $fenced; continue
        }
        if ($fenced) { continue }
        if ($line.StartsWith('|')) {
            if ($paragraphLines.Count) { Add-ReportParagraph ($paragraphLines -join ' ') -1; $paragraphLines=@() }
            $tableLines += $line; continue
        }
        if ($tableLines.Count -gt 0) { Add-ReportTable $tableLines; $tableLines = @() }
        if (-not $line.Trim() -or $line.StartsWith('#')) {
            if ($paragraphLines.Count) { Add-ReportParagraph ($paragraphLines -join ' ') -1; $paragraphLines=@() }
            if ($line.StartsWith('### ')) { Add-ReportParagraph $line.Substring(4) -3 }
            elseif ($line.StartsWith('## ')) { Add-ReportParagraph $line.Substring(3) -2 }
            continue
        }
        $paragraphLines += $line
    }
    if ($paragraphLines.Count) { Add-ReportParagraph ($paragraphLines -join ' ') -1 }
    if ($tableLines.Count -gt 0) { Add-ReportTable $tableLines }
    $word.Selection.EndKey(6) | Out-Null; $word.Selection.InsertBreak(7)
    Add-ReportParagraph 'Verified figures' -2
    $captions = [ordered]@{
        'session-prices.png'='Figure 1. Last observed IEX raw minute close per requested session; not an official auction close. No missing bar was filled.'
        'MAE.png'='Figure 2. Paired retrospective validation MAE by horizon/model; common samples, no significance claim.'
        'RMSE.png'='Figure 3. Paired retrospective validation RMSE; volatility units are unannualized log-return units.'
        'persistence.png'='Figure 4. Persistence versus actual forward H5 RV; 325 AAPL observations, 19 October 2026.'
        'training_mean.png'='Figure 5. Training-only mean versus actual; same 325 paired observations.'
        'intraday_har_ols.png'='Figure 6. HAR-type versus actual; illustrative retrospective diagnostics, not strict PIT or a final test.'
    }
    foreach ($name in $captions.Keys) {
        $word.Selection.EndKey(6) | Out-Null
        $picture = $document.InlineShapes.AddPicture((Join-Path $figures $name), $false, $true, $word.Selection.Range)
        $picture.LockAspectRatio = -1; $picture.Width = 470
        Add-ReportParagraph $captions[$name] -1
    }
    Write-Output 'Word body, result tables and six figures assembled'
    # Avoid unattended TOC/pagination calls; PDF export performs the necessary layout.
    # COM SaveAs2 takes a VARIANT reference: pass a scalar string, not a cmdlet result.
    [string]$docxTarget = $reportDirectory + '\LABGDD_V2_Final_Report.docx'
    [string]$pdfTarget = $reportDirectory + '\LABGDD_V2_Final_Report.pdf'
    $wordVersion = [string]$word.Version
    $word.ActiveDocument.SaveAs2($docxTarget, 16)
    Write-Output 'Native DOCX saved'
    $word.ActiveDocument.ExportAsFixedFormat($pdfTarget, 17)
    Write-Output 'Native PDF exported'
    # Close before inventorying: Word's temporary owner lock is not a deliverable artifact.
    [object]$discardChanges = 0
    $document.Close([ref]$discardChanges); [Runtime.InteropServices.Marshal]::FinalReleaseComObject($document) | Out-Null
    $document = $null
    $word.Quit(); [Runtime.InteropServices.Marshal]::FinalReleaseComObject($word) | Out-Null
    $word = $null
    $result = @{
        status='rendered'; word_version=$wordVersion
        source_markdown_sha256=(Get-FileHash -LiteralPath $source -Algorithm SHA256).Hash.ToLowerInvariant()
        audit_sha256=$AuditSha256; script_sha256=(Get-FileHash -LiteralPath $PSCommandPath -Algorithm SHA256).Hash.ToLowerInvariant()
        reused_figures_manifest_sha256=$FiguresManifestSha256
        figures=6; native_pbix_created=$false; grafana_screenshot_created=$false
        artifacts=@(Get-ChildItem -LiteralPath $renderRoot -Recurse -File | ForEach-Object {
            @{path=$_.FullName.Substring($renderRoot.Length+1).Replace([char]92,[char]47); bytes=$_.Length
              sha256=(Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash.ToLowerInvariant()}
        })
    }
    $result | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath (Join-Path $renderRoot 'render-manifest.json') -Encoding UTF8
    Write-Output $renderRoot
} finally {
    if ($null -ne $document) { [object]$discardChanges=0; $document.Close([ref]$discardChanges); [Runtime.InteropServices.Marshal]::FinalReleaseComObject($document) | Out-Null }
    if ($null -ne $word) { $word.Quit(); [Runtime.InteropServices.Marshal]::FinalReleaseComObject($word) | Out-Null }
}
