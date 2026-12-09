param(
    [Parameter(Mandatory=$true)][int]$Port,
    [Parameter(Mandatory=$true)][string]$ExpectedCsv,
    [Parameter(Mandatory=$true)][string]$EvidenceOutput
)
$ErrorActionPreference='Stop'
if ($Port -lt 1024 -or $Port -gt 65535) { throw 'Invalid local Desktop port' }
$projectRoot=Split-Path $PSScriptRoot -Parent
$ownedRoot=Join-Path $projectRoot 'data/submission'
$output=[IO.Path]::GetFullPath($EvidenceOutput)
if (-not $output.StartsWith($ownedRoot+[IO.Path]::DirectorySeparatorChar,[StringComparison]::OrdinalIgnoreCase) -or (Test-Path -LiteralPath $output)) { throw 'Fresh owned evidence output required' }
$app=Get-AppxPackage -Name Microsoft.MicrosoftPowerBIDesktop
[void][Reflection.Assembly]::LoadFrom((Join-Path $app.InstallLocation 'bin/Microsoft.PowerBI.AdomdClient.dll'))
$connection=New-Object Microsoft.AnalysisServices.AdomdClient.AdomdConnection("Data Source=localhost:$Port")
$connection.Open()
$results=@()
try {
    foreach($row in (Import-Csv -LiteralPath $ExpectedCsv)) {
        $filters=@()
        if ($row.symbol -and $row.symbol -ne 'ALL') { $filters+='TREATAS({"'+$row.symbol+'"},dim_symbol[symbol])' }
        if ($row.sample_id) {
            if ($row.sample_id -notmatch '^[a-f0-9]{64}$') { throw 'Invalid trace sample identity' }
            $filters+='TREATAS({"'+$row.sample_id+'"},prediction_trace[sample_id])'
        }
        if ($row.sector -and $row.sector -ne 'ALL') { $filters+='TREATAS({"'+$row.sector+'"},dim_sector[sector])' }
        if ($row.context -match '^output_identity_sha256=([a-f0-9]{64})$') { $filters+='TREATAS({"'+$Matches[1]+'"},sector_windows[output_identity_sha256])' }
        if ($row.context -match '^session_id=(\d{4}-\d{2}-\d{2})$') { $filters+='TREATAS({"'+$Matches[1]+'"},dim_date[session_id])' }
        if ($row.horizon -and $row.horizon -ne 'MULTIPLE') { $filters+='TREATAS({'+$row.horizon+'},dim_horizon[horizon])' }
        if ($row.model -and $row.model -ne 'MULTIPLE') { $filters+='TREATAS({"'+$row.model+'"},dim_model[model])' }
        if ($row.context -match '^(event_time|origin)=(.*)$') {
            $field=$Matches[1];$instant=[DateTimeOffset]::Parse($Matches[2],[Globalization.CultureInfo]::InvariantCulture).UtcDateTime
            $table=if($field -eq 'origin') {'predictions'} else {'canonical_prices'}
            $literal='DATE('+ $instant.Year+','+$instant.Month+','+$instant.Day+')+TIME('+$instant.Hour+','+$instant.Minute+','+$instant.Second+')'
            $filters+='TREATAS({'+$literal+'},'+$table+'['+$field+'])'
        }
        $query='EVALUATE CALCULATETABLE(ROW("value",['+$row.measure+'])'+ $(if($filters.Count){','+($filters -join ',')}else{''})+')'
        $command=$connection.CreateCommand();$command.CommandText=$query
        $reader=$command.ExecuteReader()
        if(-not $reader.Read()) { throw 'Missing native DAX result' }
        $actual=$reader.GetValue(0);$reader.Close()
        if($row.expected -eq 'BLANK') {
            if($null -ne $actual -and $actual -isnot [DBNull]) { throw ('Expected BLANK: '+$row.measure) }
            $value=$null
        } else {
            $expected=[double]::Parse($row.expected,[Globalization.CultureInfo]::InvariantCulture)
            if($null -eq $actual -or $actual -is [DBNull] -or [Math]::Abs([double]$actual-$expected) -gt [Math]::Max(1e-12,[Math]::Abs($expected)*1e-10)) { throw ('Native DAX mismatch: '+$row.measure) }
            $value=[double]$actual
        }
        $results+=[ordered]@{measure=$row.measure;symbol=$row.symbol;sector=$row.sector;horizon=$row.horizon;model=$row.model;context=$row.context;expected=$row.expected;actual=$value;passed=$true}
    }
} finally { $connection.Close() }
$evidence=[ordered]@{status='native_DAX_verified';desktop_version=$app.Version;contexts=$results.Count;expected_sha256=(Get-FileHash -LiteralPath $ExpectedCsv -Algorithm SHA256).Hash.ToLowerInvariant();results=$results}
[IO.File]::WriteAllText($output,($evidence|ConvertTo-Json -Depth 8),[Text.UTF8Encoding]::new($false))
Write-Output ('PASS: '+$results.Count+' native DAX contexts')
