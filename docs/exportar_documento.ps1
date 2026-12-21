# Atualiza o sumário de um DOCX e o exporta para PDF, usando o Microsoft Word instalado.
# Uso:  powershell -File docs\exportar_documento.ps1 -Docx <caminho do .docx> [-Pdf <caminho do .pdf>]
param([Parameter(Mandatory = $true)][string]$Docx, [string]$Pdf = "")
$Docx = (Resolve-Path $Docx).Path
if (-not $Pdf) { $Pdf = [System.IO.Path]::ChangeExtension($Docx, ".pdf") }
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
    $doc = $word.Documents.Open($Docx)
    foreach ($t in $doc.TablesOfContents) { $t.Update() | Out-Null }
    $doc.Fields.Update() | Out-Null
    $doc.Save()
    $doc.ExportAsFixedFormat($Pdf, 17)   # 17 = wdExportFormatPDF
    $paginas = $doc.ComputeStatistics(2)  # 2 = wdStatisticPages
    $doc.Close($false)
    "PDF: $Pdf ($paginas páginas)"
} finally { $word.Quit() }
