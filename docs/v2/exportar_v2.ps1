# Exporta los documentos de la version 2 a PDF (requiere Microsoft Word y PowerPoint).
$ErrorActionPreference = "Stop"
$docs = $PSScriptRoot

$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
    $d = $word.Documents.Open("$docs\informe_final_v2.docx")
    $d.TablesOfContents | ForEach-Object { $_.Update() }
    $d.Save()
    $d.ExportAsFixedFormat("$docs\informe_final_v2.pdf", 17)
    $d.Close($false)
    "informe_final_v2.pdf generado"
} finally { $word.Quit() }

$abiertas = @(Get-Process POWERPNT -ErrorAction SilentlyContinue).Count
$ppt = New-Object -ComObject PowerPoint.Application
try {
    $p = $ppt.Presentations.Open("$docs\presentacion_v2.pptx", $true, $false, $false)
    $p.SaveAs("$docs\presentacion_v2.pdf", 32)
    $p.Close()
    "presentacion_v2.pdf generado"
} finally { if ($abiertas -eq 0) { $ppt.Quit() } }
