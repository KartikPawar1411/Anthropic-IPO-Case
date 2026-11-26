# Exports the README images: selected deck slides (via PowerPoint) and the tearsheet (via PyMuPDF).
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$img = Join-Path $root "docs\img"
New-Item -ItemType Directory -Force $img | Out-Null

$slides = @{ 3 = "valuation-vs-peers.png"; 4 = "what-the-numbers-show.png"; 6 = "demand.png"; 7 = "aftermarket.png" }
$ppt = New-Object -ComObject PowerPoint.Application
try {
    $deck = $ppt.Presentations.Open((Join-Path $root "output\Anthropic_IPO_Case.pptx"), $true, $false, $false)
    foreach ($n in $slides.Keys) { $deck.Slides.Item($n).Export((Join-Path $img $slides[$n]), "PNG", 1600, 900) }
    $deck.Close()
}
finally {
    $ppt.Quit()
    [void][System.Runtime.InteropServices.Marshal]::ReleaseComObject($ppt)
}

python -c "import pymupdf,sys; pymupdf.open(sys.argv[1])[0].get_pixmap(dpi=110).save(sys.argv[2])" `
    (Join-Path $root "output\Anthropic_IPO_Tearsheet.pdf") (Join-Path $img "tearsheet.png")
if ($LASTEXITCODE -ne 0) { throw "tearsheet render failed" }
Write-Output "exported images to $img"
