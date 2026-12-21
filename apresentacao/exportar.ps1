# Exporta o PPTX para PDF e (opcionalmente) para imagens por slide, usando o Microsoft PowerPoint instalado.
# Uso:  powershell -File apresentacao\exportar.ps1 [-Imagens <pasta>]
param([string]$Imagens = "")
$pasta = Split-Path -Parent $MyInvocation.MyCommand.Path
$pptx = Join-Path $pasta "Passos_Magicos_Datathon_Fase5.pptx"
$pdf = Join-Path $pasta "Passos_Magicos_Datathon_Fase5.pdf"
$app = New-Object -ComObject PowerPoint.Application
try {
    $pres = $app.Presentations.Open($pptx, -1, 0, 0)   # somente leitura, sem título, sem janela
    $pres.SaveAs($pdf, 32)                              # 32 = ppSaveAsPDF
    if ($Imagens) {
        New-Item -ItemType Directory -Force -Path $Imagens | Out-Null
        foreach ($s in $pres.Slides) { $s.Export((Join-Path $Imagens ("slide-{0:D2}.png" -f $s.SlideIndex)), "PNG", 1600, 900) }
    }
    $pres.Close()
    "PDF: $pdf"
} finally { $app.Quit() }
