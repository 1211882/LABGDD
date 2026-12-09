param(
    [Parameter(Mandatory=$true)][string]$SubmissionRoot,
    [Parameter(Mandatory=$true)][string]$AuditSha256,
    [string]$ReportMarkdown = "",
    [string]$AdditionalFiguresManifest = "",
    [string]$AdditionalFiguresSha256 = ""
)
$ErrorActionPreference='Stop'
$projectRoot=Split-Path $PSScriptRoot -Parent
$owned=[IO.Path]::GetFullPath((Join-Path $projectRoot 'data/submission'))
$inputRoot=(Resolve-Path -LiteralPath $SubmissionRoot).Path
if (-not $inputRoot.StartsWith($owned+[IO.Path]::DirectorySeparatorChar,[StringComparison]::OrdinalIgnoreCase)) {throw 'Owned submission required'}
$auditPath=Join-Path $inputRoot 'audit.json'
if ((Get-FileHash -LiteralPath $auditPath -Algorithm SHA256).Hash -ne $AuditSha256) {throw 'Audit identity mismatch'}
$audit=Get-Content -LiteralPath $auditPath -Raw -Encoding UTF8 | ConvertFrom-Json
if ($audit.status -ne 'verified' -or $audit.publication_authorized -ne $false) {throw 'Verified exploratory audit required'}
$source=Join-Path $inputRoot 'COHORT_ACADEMIC_REPORT.md'
if ($ReportMarkdown) {
    $source=(Resolve-Path -LiteralPath $ReportMarkdown).Path
    $reportRoot=[IO.Path]::GetFullPath((Join-Path $projectRoot 'docs/report'))
    if (-not $source.StartsWith($reportRoot+[IO.Path]::DirectorySeparatorChar,[StringComparison]::OrdinalIgnoreCase)) {throw 'Reviewed repository report required'}
}
$scriptPin=(Get-FileHash -LiteralPath $PSCommandPath -Algorithm SHA256).Hash.ToLowerInvariant()
$sourcePin=(Get-FileHash -LiteralPath $source -Algorithm SHA256).Hash.ToLowerInvariant()
$extraPictures=@()
if($AdditionalFiguresManifest -or $AdditionalFiguresSha256) {
    if(-not $AdditionalFiguresManifest -or -not $AdditionalFiguresSha256){throw 'Both figure identity arguments required'}
    $extra=(Resolve-Path -LiteralPath $AdditionalFiguresManifest).Path
    if(-not $extra.StartsWith($owned+[IO.Path]::DirectorySeparatorChar,[StringComparison]::OrdinalIgnoreCase) -or (Get-FileHash -LiteralPath $extra).Hash -ne $AdditionalFiguresSha256){throw 'Owned pinned figure manifest required'}
    $figureEvidence=Get-Content -LiteralPath $extra -Raw -Encoding UTF8 | ConvertFrom-Json
    if($figureEvidence.status -ne 'rendered'){throw 'Rendered figures required'}
    $figureRoot=Split-Path $extra -Parent
    foreach($artifact in $figureEvidence.artifacts) {
        $picture=[IO.Path]::GetFullPath((Join-Path $figureRoot $artifact.path))
        if(-not $picture.StartsWith($figureRoot+[IO.Path]::DirectorySeparatorChar,[StringComparison]::OrdinalIgnoreCase) -or [IO.Path]::GetExtension($picture) -ne '.png' -or (Get-FileHash -LiteralPath $picture).Hash -ne $artifact.sha256){throw 'Figure inventory mismatch'}
        $extraPictures+=$picture
    }
}
$output=Join-Path $inputRoot ('render/run='+[guid]::NewGuid().ToString())
$figures=Join-Path $output 'figures'
New-Item -ItemType Directory -Path $figures -ErrorAction Stop | Out-Null
Add-Type -AssemblyName System.Windows.Forms.DataVisualization
$invariant=[Globalization.CultureInfo]::InvariantCulture
function New-Chart([string]$title,[string]$y) {
    $chart=New-Object System.Windows.Forms.DataVisualization.Charting.Chart
    $chart.Width=1800; $chart.Height=1000; $chart.BackColor=[Drawing.Color]::White
    $area=New-Object System.Windows.Forms.DataVisualization.Charting.ChartArea
    $area.AxisY.Title=$y; $area.AxisY.Minimum=0
    $area.AxisX.Interval=1; $area.AxisX.LabelStyle.Angle=-45
    $area.AxisX.LabelStyle.Font=New-Object Drawing.Font('Arial',16)
    $area.AxisY.LabelStyle.Font=New-Object Drawing.Font('Arial',16)
    $area.AxisY.TitleFont=New-Object Drawing.Font('Arial',18)
    $area.AxisY.MajorGrid.LineColor=[Drawing.Color]::LightGray
    $chart.ChartAreas.Add($area)
    $heading=New-Object System.Windows.Forms.DataVisualization.Charting.Title
    $heading.Text=$title; $heading.Font=New-Object Drawing.Font('Arial',22); $chart.Titles.Add($heading)
    $legend=New-Object System.Windows.Forms.DataVisualization.Charting.Legend
    $legend.Font=New-Object Drawing.Font('Arial',16); $legend.Docking='Bottom'; $chart.Legends.Add($legend)
    return $chart
}
$coverage=Import-Csv -LiteralPath (Join-Path $inputRoot 'report_coverage.csv')
$chart=New-Chart 'Observed IEX minutes and missing requested minutes by company' 'Scheduled one-minute slots'
try {
    foreach($field in @('observed','missing')) {
        $series=New-Object System.Windows.Forms.DataVisualization.Charting.Series($field)
        $series.ChartType='StackedColumn'
        foreach($row in $coverage) {[void]$series.Points.AddXY($row.symbol,[double]::Parse($row.$field,$invariant))}
        $chart.Series.Add($series)
    }
    $chart.SaveImage((Join-Path $figures 'coverage.png'),'Png')
} finally {$chart.Dispose()}
$metrics=Import-Csv -LiteralPath (Join-Path $inputRoot 'report_metrics.csv')
foreach($metric in @('MAE','RMSE')) {
    $chart=New-Chart ('Paired retrospective validation '+$metric+' by model and horizon') 'Unannualized log-return volatility units'
    try {
        foreach($model in @('persistence','training_mean','intraday_har_ols')) {
            $series=New-Object System.Windows.Forms.DataVisualization.Charting.Series($model); $series.ChartType='Column'
            foreach($row in @($metrics | Where-Object {$_.model -eq $model} | Sort-Object {[int]$_.horizon})) {
                [void]$series.Points.AddXY($row.horizon,[double]::Parse($row.$metric,$invariant))
            }
            $chart.Series.Add($series)
        }
        $chart.SaveImage((Join-Path $figures ($metric+'.png')),'Png')
    } finally {$chart.Dispose()}
}
$chart=New-Chart 'Complete-population sector-window eligibility (declared research)' 'Eligible windows'
try {
    $series=New-Object System.Windows.Forms.DataVisualization.Charting.Series('eligible');$series.ChartType='Column'
    foreach($row in (Import-Csv -LiteralPath (Join-Path $inputRoot 'report_sector.csv'))) {[void]$series.Points.AddXY($row.sector,[double]::Parse($row.eligible,$invariant))}
    $chart.Series.Add($series);$chart.SaveImage((Join-Path $figures 'sector-eligibility.png'),'Png')
} finally {$chart.Dispose()}
$word=$null;$document=$null
function Add-Paragraph([string]$text,[int]$style) {
    [void]$word.Selection.EndKey(6);$word.Selection.Style=$style
    $word.Selection.TypeText(($text -replace '`','' -replace '\*\*',''));$word.Selection.TypeParagraph()
}
function Add-Table([string[]]$lines) {
    $rows=@($lines | Where-Object {$_ -notmatch '^\|[\s\-:|]+$'})
    $columns=$rows[0].Trim('|').Split('|').Count
    [void]$word.Selection.EndKey(6);$table=$document.Tables.Add($word.Selection.Range,$rows.Count,$columns)
    $table.AutoFitBehavior(2);$table.Range.Font.Size=9
    for($i=0;$i -lt $rows.Count;$i++) {$cells=$rows[$i].Trim('|').Split('|');for($j=0;$j -lt $columns;$j++) {$table.Cell($i+1,$j+1).Range.Text=$cells[$j].Trim()}}
    $table.Rows.Item(1).Range.Bold=-1;$table.Rows.Item(1).HeadingFormat=-1;$table.Borders.Enable=1
    [void]$word.Selection.EndKey(6);$word.Selection.TypeParagraph()
}
try {
    $word=New-Object -ComObject Word.Application;$word.Visible=$false;$word.DisplayAlerts=0;$word.AutomationSecurity=3
    $document=$word.Documents.Add();$document.PageSetup.PaperSize=7
    $document.Styles.Item(-1).Font.Name='Calibri';$document.Styles.Item(-1).Font.Size=11
    $document.Sections.Item(1).Footers.Item(1).Range.Text='LABGDD V2 | Real cohort, exploratory retrospective evidence | Not strict PIT'
    $tableLines=@();$paragraph=@()
    foreach($line in [IO.File]::ReadAllLines($source,[Text.Encoding]::UTF8)) {
        if($line.StartsWith('|')) {if($paragraph.Count) {Add-Paragraph ($paragraph -join ' ') -1;$paragraph=@()};$tableLines+=$line;continue}
        if($tableLines.Count) {Add-Table $tableLines;$tableLines=@()}
        if(-not $line.Trim() -or $line.StartsWith('#')) {
            if($paragraph.Count) {Add-Paragraph ($paragraph -join ' ') -1;$paragraph=@()}
            if($line.StartsWith('# ')) {Add-Paragraph $line.Substring(2) -63}
            elseif($line.StartsWith('## ')) {Add-Paragraph $line.Substring(3) -2}
            continue
        }
        $paragraph+=$line
    }
    if($paragraph.Count) {Add-Paragraph ($paragraph -join ' ') -1};if($tableLines.Count) {Add-Table $tableLines}
    [void]$word.Selection.EndKey(6);$word.Selection.InsertBreak(7);Add-Paragraph 'Measured scientific figures' -2
    foreach($name in @('coverage.png','MAE.png','RMSE.png','sector-eligibility.png')) {
        [void]$word.Selection.EndKey(6);$picture=$document.InlineShapes.AddPicture((Join-Path $figures $name),$false,$true,$word.Selection.Range)
        $picture.LockAspectRatio=-1;$picture.Width=440;Add-Paragraph $name -1
    }
    foreach($name in $extraPictures) {
        [void]$word.Selection.EndKey(6);$word.Selection.InsertBreak(7)
        $picture=$document.InlineShapes.AddPicture($name,$false,$true,$word.Selection.Range)
        $picture.LockAspectRatio=-1;$picture.Width=440;Add-Paragraph ([IO.Path]::GetFileName($name)) -1
    }
    [string]$docxTarget=Join-Path $output 'LABGDD_V2_Full_Cohort_Report.docx'
    [string]$pdfTarget=Join-Path $output 'LABGDD_V2_Full_Cohort_Report.pdf'
    $document.SaveAs2($docxTarget,16)
    $document.ExportAsFixedFormat($pdfTarget,17)
    $version=[string]$word.Version
    $document.Close(0);[void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($document);$document=$null
    $word.Quit();[void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($word);$word=$null
    $receipt=[ordered]@{status='rendered';word_version=$version;audit_sha256=$AuditSha256;source_sha256=$sourcePin;script_sha256=$scriptPin;additional_figures_manifest_sha256=$AdditionalFiguresSha256;artifacts=@(Get-ChildItem -LiteralPath $output -Recurse -File | ForEach-Object {@{path=$_.FullName.Substring($output.Length+1).Replace([char]92,[char]47);bytes=$_.Length;sha256=(Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash.ToLowerInvariant()}})}
    [IO.File]::WriteAllText((Join-Path $output 'render-manifest.json'),($receipt|ConvertTo-Json -Depth 6),[Text.UTF8Encoding]::new($false))
    Write-Output $output
} finally {
    if($null -ne $document) {try {$document.Close(0)} finally {[void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($document)}}
    if($null -ne $word) {try {$word.Quit()} finally {[void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($word)}}
}
