$ErrorActionPreference = 'Stop'
$taskRoot = 'C:\Users\grogg\Downloads\physics'
$taskWord = New-Object -ComObject Word.Application
$taskWord.Visible = $false
$taskWord.DisplayAlerts = 0
try {
    foreach ($taskName in @('E2', 'E80')) {
        $taskSource = Join-Path $taskRoot "outputs\explanations\$($taskName)_explanation.docx"
        $taskPdf = Join-Path $taskRoot "work\$($taskName)_explanation_qa.pdf"
        $taskDoc = $taskWord.Documents.Open($taskSource, $false, $true)
        try {
            $taskDoc.ExportAsFixedFormat($taskPdf, 17)
            Write-Output $taskPdf
        } finally {
            $taskDoc.Close(0)
            [void][Runtime.InteropServices.Marshal]::ReleaseComObject($taskDoc)
        }
    }
} finally {
    $taskWord.Quit()
    [void][Runtime.InteropServices.Marshal]::ReleaseComObject($taskWord)
}
