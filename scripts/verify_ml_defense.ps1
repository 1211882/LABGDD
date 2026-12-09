param(
 [Parameter(Mandatory=$true)][int]$Port,
 [Parameter(Mandatory=$true)][string]$ProofPath,
 [Parameter(Mandatory=$true)][string]$ProofSha256,
 [Parameter(Mandatory=$true)][string]$EvidenceOutput
)
$ErrorActionPreference='Stop'
$root=Split-Path $PSScriptRoot -Parent
$owned=[IO.Path]::GetFullPath((Join-Path $root 'data/submission'))+[IO.Path]::DirectorySeparatorChar
$proofFile=[IO.Path]::GetFullPath($ProofPath);$output=[IO.Path]::GetFullPath($EvidenceOutput)
if(-not $proofFile.StartsWith($owned,[StringComparison]::OrdinalIgnoreCase) -or -not $output.StartsWith($owned,[StringComparison]::OrdinalIgnoreCase) -or (Test-Path -LiteralPath $output)){throw 'Pinned proof and fresh owned evidence required'}
if((Get-FileHash -LiteralPath $proofFile -Algorithm SHA256).Hash -ne $ProofSha256){throw 'Trace proof identity mismatch'}
$proof=Get-Content -LiteralPath $proofFile -Raw -Encoding UTF8 | ConvertFrom-Json
$id=$proof.sample.sample_id
if($id -notmatch '^[a-f0-9]{64}$' -or $Port -lt 1024 -or $Port -gt 65535){throw 'Invalid native query identity'}
$features=@('lag_return_1','lag_rv_5','lag_rv_15','lag_rv_30','lag_rv_60','lag_rvar_5','lag_rvar_15','lag_rvar_30','lag_rvar_60','mean_return_5','sample_sd_return_5','session_fraction')
$fields=@('model','sample_id','origin','feature_window_start','feature_window_end','target_start','target_end','feature_available_at','target_available_at','actual','prediction','absolute_error','strict_pit_ready')+$features
$app=Get-AppxPackage -Name Microsoft.MicrosoftPowerBIDesktop
[void][Reflection.Assembly]::LoadFrom((Join-Path $app.InstallLocation 'bin/Microsoft.PowerBI.AdomdClient.dll'))
$connection=New-Object Microsoft.AnalysisServices.AdomdClient.AdomdConnection("Data Source=localhost:$Port")
$connection.Open();$verified=@()
try {
 $command=$connection.CreateCommand()
 $projection=@($fields | ForEach-Object {'"'+$_+'",prediction_trace['+$_+']'}) -join ','
 $command.CommandText='EVALUATE SELECTCOLUMNS(FILTER(prediction_trace,prediction_trace[sample_id]="'+$id+'"),'+$projection+')'
 $reader=$command.ExecuteReader()
 while($reader.Read()) {
  $row=@{};for($i=0;$i -lt $reader.FieldCount;$i++) {$row[$reader.GetName($i).Trim('[',']')]=$reader.GetValue($i)}
  $baseline=@($proof.baseline_comparison | Where-Object {$_.model -eq $row.model})
  if($baseline.Count -ne 1 -or $row.sample_id -ne $id -or $row.strict_pit_ready -ne $false){throw 'Native forecast identity/PIT mismatch'}
  foreach($field in @('actual','prediction','absolute_error')) {
   $expected=[double]::Parse([string]$baseline[0].$field,[Globalization.CultureInfo]::InvariantCulture)
   if([Math]::Abs([double]$row[$field]-$expected) -gt [Math]::Max(1e-12,[Math]::Abs($expected)*1e-10)){throw ('Native forecast mismatch: '+$field)}
  }
  foreach($field in $features) {
   $expected=[double]::Parse([string]$proof.historical_features.$field,[Globalization.CultureInfo]::InvariantCulture)
   if([Math]::Abs([double]$row[$field]-$expected) -gt [Math]::Max(1e-12,[Math]::Abs($expected)*1e-10)){throw ('Native historical feature mismatch: '+$field)}
  }
  $clocks=@{origin=$proof.sample.origin;feature_window_start=$proof.historical_window_start;feature_window_end=$proof.historical_window_end;target_start=$proof.target_start;target_end=$proof.target_end}
  foreach($field in $clocks.Keys) {
   $expected=[DateTimeOffset]::Parse([string]$clocks[$field],[Globalization.CultureInfo]::InvariantCulture).UtcDateTime
   if(([datetime]$row[$field]).Ticks -ne $expected.Ticks){throw ('Native UTC timestamp mismatch: '+$field)}
  }
  if(($null -ne $row.feature_available_at -and $row.feature_available_at -isnot [DBNull]) -or ($null -ne $row.target_available_at -and $row.target_available_at -isnot [DBNull])){throw 'Invented original availability clock'}
  $verified+=[ordered]@{model=$row.model;sample_id=$id;all12_historical_values_passed=$true;utc_bounds_passed=$true;future_target_separate=$true;original_availability_null=$true;prediction=$row.prediction;actual=$row.actual;absolute_error=$row.absolute_error}
 }
 $reader.Close()
 if($verified.Count -ne 3){throw 'Three stored baseline forecasts required'}
} finally {$connection.Close()}
$result=[ordered]@{status='verified';proof_sha256=$ProofSha256;rows=$verified.Count;features_per_row=12;models_refitted=0;results=$verified}
[IO.File]::WriteAllText($output,($result|ConvertTo-Json -Depth 7),[Text.UTF8Encoding]::new($false))
'PASS: three native forecasts, 36 historical feature values, UTC bounds and null availability clocks'
