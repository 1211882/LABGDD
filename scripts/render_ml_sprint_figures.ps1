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
if((Get-FileHash -LiteralPath $source).Hash -ne $StatisticsSha256){throw 'Statistics identity mismatch'}
$data=Get-Content -LiteralPath $source -Raw -Encoding UTF8 | ConvertFrom-Json
if($data.schema_version -ne 'ml-one-day-sprint-v1' -or $data.strict_pit_ready){throw 'Exploratory sprint statistics required'}
$output=Join-Path $destination ('figures='+[guid]::NewGuid().ToString())
New-Item -ItemType Directory -Path $output -ErrorAction Stop | Out-Null
Add-Type -AssemblyName System.Drawing
Add-Type -AssemblyName System.Windows.Forms.DataVisualization
$models=@('persistence','training_mean','intraday_har_ols')
$colors=@([Drawing.Color]::RoyalBlue,[Drawing.Color]::DarkOrange,[Drawing.Color]::ForestGreen)
foreach($kind in @('walk_forward','target_training_quartile','intraday_elapsed_minutes')) {
 $chart=New-Object Windows.Forms.DataVisualization.Charting.Chart
 try {
  $chart.Width=1800;$chart.Height=1600;$chart.BackColor=[Drawing.Color]::White
  $heading=switch($kind) {
   'walk_forward' {'Supplementary walk-forward: paired MAE x1000 (lower is better)'}
   'target_training_quartile' {'Original evaluation: MAE x1000 by realized-target regime (ex post)'}
   default {'Original evaluation: MAE x1000 by minutes since session open'}
  }
  [void]$chart.Titles.Add($heading)
  $chart.Titles[0].Font=New-Object Drawing.Font('Arial',27)
  $chart.Titles[0].Position=New-Object Windows.Forms.DataVisualization.Charting.ElementPosition(0,0,100,4)
  [void]$chart.Legends.Add('Models')
  $chart.Legends[0].Font=New-Object Drawing.Font('Arial',22)
  $chart.Legends[0].Position=New-Object Windows.Forms.DataVisualization.Charting.ElementPosition(14,4,80,4)
  $index=0
  foreach($h in @(5,15,30,60)) {
   $area=New-Object Windows.Forms.DataVisualization.Charting.ChartArea ('H'+$h)
   $area.Position=New-Object Windows.Forms.DataVisualization.Charting.ElementPosition(8,(8+$index*22),85,20)
   $area.AxisX.Title=('H='+$h+' minutes')
   $area.AxisX.Interval=1;$area.AxisY.Minimum=0
   $area.AxisX.IsLabelAutoFit=$false;$area.AxisY.IsLabelAutoFit=$false
   $area.AxisX.LabelStyle.Font=New-Object Drawing.Font('Arial',23)
   $area.AxisY.LabelStyle.Font=New-Object Drawing.Font('Arial',23)
   $area.AxisX.TitleFont=New-Object Drawing.Font('Arial',24)
   $area.AxisY.MajorGrid.LineColor=[Drawing.Color]::LightGray
   $chart.ChartAreas.Add($area)
   for($m=0;$m -lt $models.Count;$m++) {
    $model=$models[$m]
    $series=New-Object Windows.Forms.DataVisualization.Charting.Series ($model+'H'+$h)
    $series.ChartType='Line';$series.ChartArea=$area.Name;$series.BorderWidth=4
    $series.MarkerStyle='Circle';$series.MarkerSize=9;$series.Color=$colors[$m]
    $series.LegendText=$model;$series.IsVisibleInLegend=($index -eq 0)
    if($kind -eq 'walk_forward') {
     foreach($fold in @($data.walk_forward | Where-Object {$_.horizon -eq $h} | Sort-Object fold)) {
      if($fold.status -ne 'COMPLETE'){throw 'Cannot chart blocked fold as complete'}
      [void]$series.Points.AddXY(('Fold '+$fold.fold),1000*[double]$fold.metrics.$model.MAE)
     }
    } else {
     $diagnostic=@($data.error_diagnostics | Where-Object {$_.horizon -eq $h})
     foreach($group in @($diagnostic.groups | Where-Object {$_.kind -eq $kind -and $_.model -eq $model} | Sort-Object population)) {
      $label=if($kind -eq 'target_training_quartile'){'Q'+$group.population}else{@('0-90','90-180','180-270','270-390')[[int]$group.population]}
      [void]$series.Points.AddXY($label,1000*[double]$group.MAE)
     }
    }
    $chart.Series.Add($series)
   }
   $largest=($chart.Series | Where-Object {$_.ChartArea -eq $area.Name} | ForEach-Object {$_.Points | ForEach-Object {$_.YValues[0]}} | Measure-Object -Maximum).Maximum
   $unit=[Math]::Pow(10,[Math]::Floor([Math]::Log10($largest/4)))
   $area.AxisY.Interval=[Math]::Ceiling($largest/4/$unit)*$unit
   $area.AxisY.Maximum=[Math]::Ceiling($largest/$area.AxisY.Interval)*$area.AxisY.Interval
   $index++
  }
  $chart.SaveImage((Join-Path $output ($kind+'.png')),'Png')
 } finally {$chart.Dispose()}
}
$receipt=[ordered]@{
 status='rendered';statistics_sha256=$StatisticsSha256
 script_sha256=(Get-FileHash $PSCommandPath).Hash.ToLowerInvariant()
 artifacts=@(Get-ChildItem -LiteralPath $output -File | ForEach-Object {@{path=$_.Name;sha256=(Get-FileHash $_.FullName).Hash.ToLowerInvariant();bytes=$_.Length}})
}
[IO.File]::WriteAllText((Join-Path $output 'manifest.json'),($receipt|ConvertTo-Json -Depth 8),[Text.UTF8Encoding]::new($false))
Write-Output $output
