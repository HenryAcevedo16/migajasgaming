Add-Type -AssemblyName System.Drawing
$dir=Join-Path $PSScriptRoot '../Remotion/public/'
$img=[Drawing.Bitmap]::new(1080,1920)
$g=[Drawing.Graphics]::FromImage($img)
$g.SmoothingMode='AntiAlias'
$g.InterpolationMode='HighQualityBicubic'
function brushColor($hex){[Drawing.SolidBrush]::new([Drawing.ColorTranslator]::FromHtml('#'+$hex))}
function titulo($texto,$x,$y,$width,$height,$color,$stroke){
$p=[Drawing.Drawing2D.GraphicsPath]::new()
$p.AddString($texto,[Drawing.FontFamily]::new('Impact'),0,160,[Drawing.PointF]::new(0,0),[Drawing.StringFormat]::GenericTypographic)
$a=$p.GetBounds()
$m=[Drawing.Drawing2D.Matrix]::new()
$m.Translate(($x-$width/2),$y)
$m.Scale(($width/$a.Width),($height/$a.Height))
$m.Translate(-$a.X,-$a.Y)
$p.Transform($m)
$pen=[Drawing.Pen]::new((brushColor '301b29'),[single]$stroke)
$pen.LineJoin='Round'
$g.TranslateTransform(0,9)
$g.DrawPath($pen,$p)
$g.TranslateTransform(0,-9)
$g.DrawPath($pen,$p)
$g.FillPath((brushColor $color),$p)
}
$bg=[Drawing.Image]::FromFile((Join-Path $PSScriptRoot '../../Biblioteca/Recortes/Banda.png'))
$hero=[Drawing.Image]::FromFile($dir+'Heroe.png')
$g.DrawImage($bg,0,0,1080,1920)
$g.DrawImage($hero,94,475,956,1700)
titulo '6 PISTOLEROS' 540 80 868 140 'fff0c1' 24
titulo '1 SOLA BALA' 540 254 799 142 'ffbf40' 24
$g.TranslateTransform(22,119)
$g.FillRectangle((brushColor '301b29'),678,1496,245,109)
$g.FillRectangle((brushColor 'e94b35'),678,1496,9,109)
$g.FillRectangle((brushColor 'ffbf40'),711,1541,26,32)
$g.FillPie((brushColor 'ffbf40'),711,1516,26,48,180,180)
$g.FillRectangle((brushColor 'ffbf40'),708,1577,32,7)
titulo '1 / 0' 827 1519 118 62 'ff6545' 2
$g.Dispose()
$img.Save($dir+'Escena_01.png',[Drawing.Imaging.ImageFormat]::Png)
$bg.Dispose();$hero.Dispose();$img.Dispose()

