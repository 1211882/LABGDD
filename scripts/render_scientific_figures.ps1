param(
 [Parameter(Mandatory=$true)][string]$StatisticsPath,
 [Parameter(Mandatory=$true)][string]$StatisticsSha256,
 [Parameter(Mandatory=$true)][string]$OutputRoot
)
$ErrorActionPreference='Stop'
$root=Split-Path $PSScriptRoot -Parent
$owned=[IO.Path]::GetFullPath((Join-Path $root 'data/submission'))+[IO.Path]::DirectorySeparatorChar
$source=(Resolve-Path -LiteralPath $StatisticsPath).Path
$destination=(Resolve-Path -LiteralPath $OutputRoot).Path
if(-not $destination.StartsWith($owned,[StringComparison]::OrdinalIgnoreCase)){throw 'Owned output required'}
if((Get-FileHash -LiteralPath $source -Algorithm SHA256).Hash -ne $StatisticsSha256){throw 'Statistics identity mismatch'}
$data=Get-Content -LiteralPath $source -Raw -Encoding UTF8 | ConvertFrom-Json
if($data.schema_version -ne 'scientific-strengthening-v1' -or $data.models_refitted -ne 0){throw 'Reviewed stored-prediction statistics required'}
$output=Join-Path $destination ('figures='+[guid]::NewGuid().ToString())
New-Item -ItemType Directory -Path $output -ErrorAction Stop | Out-Null
Add-Type -AssemblyName System.Drawing
Add-Type -AssemblyName System.Windows.Forms.DataVisualization
$image=New-Object Drawing.Bitmap(1600,950)
$graphics=[Drawing.Graphics]::FromImage($image)
$font=New-Object Drawing.Font('Arial',24)
$small=New-Object Drawing.Font('Arial',20)
$title=New-Object Drawing.Font('Arial',28,[Drawing.FontStyle]::Bold)
try {
 $graphics.Clear([Drawing.Color]::White)
 $graphics.DrawString('Complete five-member sector-window eligibility',$title,[Drawing.Brushes]::Black,25,20)
 $graphics.DrawString('Each cell: eligible / candidates and percentage; no missing observations filled',$small,[Drawing.Brushes]::Black,25,70)
 $sectors=@('Aerospace','Defense','Energy','Financials','Healthcare','Technology')
 $horizons=@(5,15,30,60)
 for($col=0;$col -lt 4;$col++){$graphics.DrawString(('H='+$horizons[$col]+' minutes'),$font,[Drawing.Brushes]::Black,(325+$col*290),115)}
 for($row=0;$row -lt 6;$row++) {
  $graphics.DrawString($sectors[$row],$font,[Drawing.Brushes]::Black,25,(185+$row*105))
  for($col=0;$col -lt 4;$col++) {
   $cell=@($data.sector_eligibility | Where-Object {$_.sector -eq $sectors[$row] -and $_.horizon -eq $horizons[$col]})
   if($cell.Count -ne 1 -or $cell[0].candidates -le 0){throw 'Missing heatmap population'}
   $fraction=[double]$cell[0].n/[double]$cell[0].candidates
   $brush=New-Object Drawing.SolidBrush([Drawing.Color]::FromArgb([int](247-239*$fraction),[int](251-203*$fraction),[int](255-148*$fraction)))
   try {
    $x=305+$col*290;$y=160+$row*105
    $graphics.FillRectangle($brush,$x,$y,280,95)
    $graphics.DrawRectangle([Drawing.Pens]::Gray,$x,$y,280,95)
    $ink=if($fraction -gt 0.6){[Drawing.Brushes]::White}else{[Drawing.Brushes]::Black}
    $text=('{0} / {1}{2}{3:F2}%' -f $cell[0].n,$cell[0].candidates,[Environment]::NewLine,(100*$fraction))
    $graphics.DrawString($text,$font,$ink,($x+25),($y+13))
   } finally {$brush.Dispose()}
  }
 }
 $graphics.DrawString('Common eligible six-sector windows: H5 = 1; H15/H30/H60 = 0.',$font,[Drawing.Brushes]::Black,25,825)
 $graphics.DrawString('Declared research only. Unmatched periods cannot establish a robust sector ranking.',$small,[Drawing.Brushes]::Black,25,875)
 $image.Save((Join-Path $output 'sector-eligibility-heatmap.png'),[Drawing.Imaging.ImageFormat]::Png)
} finally {$graphics.Dispose();$image.Dispose();$font.Dispose();$small.Dispose();$title.Dispose()}
$chart=New-Object Windows.Forms.DataVisualization.Charting.Chart
try {
 $chart.Width=1800;$chart.Height=1600;$chart.BackColor=[Drawing.Color]::White
 $chart.Titles.Add('Daily paired MAE difference x1000: baseline - HAR (positive favors HAR)') | Out-Null
 $chart.Titles[0].Font=New-Object Drawing.Font('Arial',28)
 $chart.Titles[0].Position=New-Object Windows.Forms.DataVisualization.Charting.ElementPosition(0,0,100,4)
 $chart.Legends.Add('Baselines') | Out-Null
 $chart.Legends[0].Font=New-Object Drawing.Font('Arial',22)
 $chart.Legends[0].Docking='Top';$chart.Legends[0].Alignment='Center'
 $chart.Legends[0].Position=New-Object Windows.Forms.DataVisualization.Charting.ElementPosition(25,4,50,4)
 $index=0
 foreach($h in @(5,15,30,60)) {
  $area=New-Object Windows.Forms.DataVisualization.Charting.ChartArea ('H'+$h)
  $area.Position=New-Object Windows.Forms.DataVisualization.Charting.ElementPosition(8,(8+$index*22),85,20)
  $area.AxisX.Title=('H='+$h+'; October 2026 validation session')
  $area.AxisX.Interval=1;$area.AxisY.Title=''
  $area.AxisX.IsLabelAutoFit=$false;$area.AxisY.IsLabelAutoFit=$false
  $area.AxisX.LabelStyle.Font=New-Object Drawing.Font('Arial',24)
  $area.AxisY.LabelStyle.Font=New-Object Drawing.Font('Arial',24)
  $area.AxisX.TitleFont=New-Object Drawing.Font('Arial',26)
  $differences=@($data.daily | Where-Object {$_.horizon -eq $h} | ForEach-Object {1000*([double]$_.persistence-[double]$_.intraday_har_ols);1000*([double]$_.training_mean-[double]$_.intraday_har_ols)})
  $area.AxisY.Minimum=[Math]::Min(0,1.1*($differences | Measure-Object -Minimum).Minimum)
  $area.AxisY.MajorGrid.LineColor=[Drawing.Color]::LightGray
  $chart.ChartAreas.Add($area)
  foreach($baseline in @('persistence','training_mean')) {
   $series=New-Object Windows.Forms.DataVisualization.Charting.Series ($baseline+' H'+$h)
   $series.ChartType='Line';$series.ChartArea=$area.Name;$series.BorderWidth=3
   $series.Color=if($baseline -eq 'persistence'){[Drawing.Color]::RoyalBlue}else{[Drawing.Color]::DarkOrange}
   $series.LegendText=$baseline;$series.IsVisibleInLegend=($index -eq 0)
   foreach($day in @($data.daily | Where-Object {$_.horizon -eq $h} | Sort-Object session)) {
    [void]$series.Points.AddXY($day.session.Substring(8),1000*([double]$day.$baseline-[double]$day.intraday_har_ols))
   }
   $chart.Series.Add($series)
  }
  $index++
 }
 $chart.SaveImage((Join-Path $output 'daily-paired-improvements.png'),'Png')
} finally {$chart.Dispose()}
$receipt=[ordered]@{status='rendered';statistics_sha256=$StatisticsSha256;script_sha256=(Get-FileHash $PSCommandPath).Hash.ToLowerInvariant();artifacts=@(Get-ChildItem -LiteralPath $output -File | ForEach-Object {@{path=$_.Name;sha256=(Get-FileHash $_.FullName).Hash.ToLowerInvariant();bytes=$_.Length}})}
[IO.File]::WriteAllText((Join-Path $output 'figure-manifest.json'),($receipt|ConvertTo-Json -Depth 5),[Text.UTF8Encoding]::new($false))
$output
