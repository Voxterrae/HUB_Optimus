# Accept only the closed, reviewed suite and one unambiguous harness result.
# Raw native output stays in memory. Errors are fixed messages.
function Confirm-RelativeNtfsResults {
    param(
        [Parameter(Mandatory)][string[]] $Expected,
        [AllowEmptyCollection()][object[]] $Listing,
        [AllowEmptyCollection()][object[]] $Results,
        [int] $TestExit,
        [bool] $CleanupSucceeded
    )

    if ($TestExit -ne 0 -or -not $CleanupSucceeded) {
        throw 'Relative NTFS execution or owned-parent cleanup failed'
    }
    $wanted = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
    foreach ($name in $Expected) {
        if (-not $wanted.Add($name)) { throw 'Duplicate reviewed test name' }
    }
    if ($wanted.Count -ne 28) { throw 'Relative NTFS requires 28 reviewed test names' }

    $listed = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
    $inventories = 0
    foreach ($line in $Listing) {
        if ("$line" -cmatch '\A(.+): test\z') {
            $name = $Matches[1]
            if (-not $wanted.Contains($name) -or -not $listed.Add($name)) {
                throw 'Unexpected or duplicate inventory entry'
            }
        } elseif ("$line" -cmatch '\A[0-9]+ tests?, [0-9]+ benchmarks?\z') {
            if ("$line" -cne '28 tests, 0 benchmarks') { throw 'Invalid inventory summary' }
            $inventories++
        }
    }
    if ($inventories -ne 1 -or -not $wanted.SetEquals($listed)) { throw 'Incomplete inventory' }

    $passed = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
    $summaries = 0
    foreach ($line in $Results) {
        if ("$line" -cmatch '\Atest result:') {
            if ("$line" -cnotmatch '\Atest result: ok\. 28 passed; 0 failed; 0 ignored; 0 measured; [0-9]+ filtered out; finished in [0-9]+(?:\.[0-9]+)?s\z') {
                throw 'Invalid relative NTFS result summary'
            }
            $summaries++
        } elseif ("$line" -cmatch '\Atest ') {
            if ("$line" -cnotmatch '\Atest ([a-zA-Z0-9_:]+) \.\.\. ok\z') {
                throw 'Relative NTFS result contains a non-passing status'
            }
            $name = $Matches[1]
            if (-not $wanted.Contains($name) -or -not $passed.Add($name)) {
                throw 'Unexpected or duplicate test result'
            }
        }
    }
    if ($summaries -ne 1 -or -not $wanted.SetEquals($passed)) { throw 'Incomplete results' }
}
