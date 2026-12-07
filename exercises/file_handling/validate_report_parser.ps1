$cases = @(
    @{Name="All passed"; Data="TC-001: PASSED`nTC-002: PASSED"; Expected=0}
    @{Name="Failed test"; Data="TC-001: PASSED`nTC-002: FAILED"; Expected=1}
    @{Name="Invalid ID"; Data="TC-ABC: PASSED"; Expected=2}
    @{Name="Duplicate ID"; Data="TC-001: PASSED`nTC-001: FAILED"; Expected=2}
    @{Name="Unknown status"; Data="TC-001: UNKNOWN"; Expected=2}
    @{Name="Only skipped"; Data="TC-001: SKIPPED"; Expected=4}
    @{Name="Empty report"; Data=""; Expected=4}
    @{Name="Missing report"; Data=$null; Expected=3}
    @{Name="Mixed errors"; Data="TC-001: FAILED`nTC-ABC: PASSED"; Expected=2}
    @{Name="Lowercase status"; Data="TC-001: passed"; Expected=0}
    @{Name="Malformed prefix"; Data="TC-001: PASSED`nTC001: FAILED"; Expected=2}
    @{Name="Missing colon"; Data="TC-001 FAILED"; Expected=2}
    @{Name="Valid header"; Data="QA Execution Report`nTC-001: PASSED"; Expected=0}
    @{Name="Unexpected header"; Data="Unknown Report`nTC-001: PASSED"; Expected=2}
)

$results = foreach ($case in $cases) {
    if ($null -eq $case.Data) {
        Remove-Item .\test_report.txt -ErrorAction SilentlyContinue
    }
    else {
        [System.IO.File]::WriteAllText(
            (Join-Path (Get-Location).Path "test_report.txt"),
            $case.Data
        )
    }

    python .\exercises\file_handling\robust_report_parser.py | Out-Null

    $actual = $LASTEXITCODE

    [PSCustomObject]@{
        Scenario = $case.Name
        Expected = $case.Expected
        Actual = $actual
        Passed = ($actual -eq $case.Expected)
    }
}

$results | Format-Table -AutoSize

$passed = @($results | Where-Object Passed -eq $true).Count

Write-Host "Passed: $passed / $($cases.Count)"

if ($passed -ne $cases.Count) {
    exit 1
}

exit 0