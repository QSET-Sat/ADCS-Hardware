param(
    [Parameter(Mandatory=$true)][string]$Docx,
    [string]$Pdf
)

$word = $null
try {
    $word = New-Object -ComObject Word.Application
    $word.Visible = $false
    $word.DisplayAlerts = 0
    $doc = $word.Documents.Open($Docx, $false, $false)

    # update all fields (TOC, page numbers) then repaginate
    $doc.Fields.Update() | Out-Null
    foreach ($sec in $doc.Sections) {
        foreach ($hdr in $sec.Headers) { if ($hdr.Range.Fields.Count -gt 0) { $hdr.Range.Fields.Update() | Out-Null } }
        foreach ($ftr in $sec.Footers) { if ($ftr.Range.Fields.Count -gt 0) { $ftr.Range.Fields.Update() | Out-Null } }
    }
    foreach ($toc in $doc.TablesOfContents) {
        $toc.UseHeadingStyles = $true
        $toc.UpperHeadingLevel = 1
        $toc.LowerHeadingLevel = 2
        $toc.Update()
    }
    $doc.Repaginate()

    $doc.Save()

    if ($Pdf) {
        $doc.ExportAsFixedFormat($Pdf, 17)  # wdExportFormatPDF
    }

    $pages = $doc.ComputeStatistics(2)  # wdStatisticPages
    Write-Output "pages=$pages"
    $doc.Close($false)
}
finally {
    if ($word) { $word.Quit() }
    [System.Runtime.Interopservices.Marshal]::ReleaseComObject($word) | Out-Null
}
