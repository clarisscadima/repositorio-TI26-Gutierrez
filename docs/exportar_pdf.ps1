# Convierte informe_final.docx y presentacion.pptx a PDF usando Microsoft Office.
$ErrorActionPreference = "Stop"
$docs = $PSScriptRoot

if (Test-Path "$docs\informe_final.docx") {
    $word = New-Object -ComObject Word.Application
    $word.Visible = $false
    try {
        $d = $word.Documents.Open("$docs\informe_final.docx")
        $d.TablesOfContents | ForEach-Object { $_.Update() }
        $d.Fields.Update() | Out-Null
        $d.Save()
        $d.ExportAsFixedFormat("$docs\informe_final.pdf", 17, $false, 0, 0, 1, 1, 0, $true, $true, 1)
        $d.Close($false)
        "informe_final.pdf generado"
    } finally { $word.Quit() }
}

if (Test-Path "$docs\presentacion.pptx") {
    $abiertas = @(Get-Process POWERPNT -ErrorAction SilentlyContinue).Count
    $ppt = New-Object -ComObject PowerPoint.Application
    try {
        $p = $ppt.Presentations.Open("$docs\presentacion.pptx", $true, $false, $false)
        $p.SaveAs("$docs\presentacion.pdf", 32)
        $p.Close()
        "presentacion.pdf generado"
    } finally { if ($abiertas -eq 0) { $ppt.Quit() } }
}
