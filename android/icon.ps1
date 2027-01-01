# draws the app icon: android/icon.ps1 -font fonts/AlmendraSC-Regular.ttf -small 'Palatino Linotype' -wide 340 -out big.png -look preview.png, then shrink big.png to 432 as res/mipmap-xxxhdpi/icon_gold.png
param($font,$small,$out,$look,$keys=30,$outer=270,$deep=40,$wide=352)
Add-Type -AssemblyName System.Drawing
$N=864; $b=New-Object Drawing.Bitmap $N,$N; $g=[Drawing.Graphics]::FromImage($b); $g.SmoothingMode='AntiAlias'
# gold: light from the top, like the frame on the machine
$q=New-Object Drawing.Drawing2D.LinearGradientBrush (New-Object Drawing.Point 0,0),(New-Object Drawing.Point 0,$N),([Drawing.Color]::White),([Drawing.Color]::Black)
$m=New-Object Drawing.Drawing2D.ColorBlend 5; $m.Colors=@('#FFE9A0','#F6CF63','#E2AC38','#CE9024','#A96D14' | ForEach-Object { [Drawing.ColorTranslator]::FromHtml($_) }); $m.Positions=[single[]](0,.28,.52,.75,1); $q.InterpolationColors=$m; $g.FillRectangle($q,0,0,$N,$N)
$pf=New-Object Drawing.Text.PrivateFontCollection; $pf.AddFontFile($font); $main=$pf.Families[0]; $fmt=[Drawing.StringFormat]::GenericTypographic
function Line($text,$fam,$style,$wide,$tall,$cy,$thick){ # a line of letters made to an exact width or height, centred
 $p=New-Object Drawing.Drawing2D.GraphicsPath; $p.AddString($text,$fam,[int][Drawing.FontStyle]$style,300,(New-Object Drawing.PointF 0,0),$fmt); $z=$p.GetBounds(); $k=if($wide){$wide/$z.Width}else{$tall/$z.Height}
 $x=New-Object Drawing.Drawing2D.Matrix; $x.Translate($N/2,$cy); $x.Scale($k,$k); $x.Translate(-($z.X+$z.Width/2),-($z.Y+$z.Height/2)); $p.Transform($x)
 foreach($o in @(3,'#66FFF3C4'),@(0,'#2A1305')){ $c=[Drawing.ColorTranslator]::FromHtml('#'+$o[1].Substring($o[1].Length-6)); if($o[0]){ $c=[Drawing.Color]::FromArgb(110,$c) }; $r=$p.Clone(); $y=New-Object Drawing.Drawing2D.Matrix; $y.Translate(0,$o[0]); $r.Transform($y); $e=New-Object Drawing.Pen $c,$thick; $e.LineJoin='Round'; $g.FillPath((New-Object Drawing.SolidBrush $c),$r); $g.DrawPath($e,$r) }
 $z=$p.GetBounds(); "{0}: {1:N0} wide, {2:N0} tall" -f $text,$z.Width,$z.Height }
# a Greek key all the way round, like the rim of a plate. Everything stays inside the circle that every phone shows
function Ring($rad,$pen){ $g.DrawEllipse($pen,[single]($N/2-$rad),[single]($N/2-$rad),[single](2*$rad),[single](2*$rad)) }
$step=$deep/2; $lw=$step*.46
foreach($o in @(3,'#FFF3C4',120),@(0,'#2A1305',255)){ $c=[Drawing.Color]::FromArgb($o[2],[Drawing.ColorTranslator]::FromHtml($o[1])); $g.ResetTransform(); $g.TranslateTransform(0,$o[0])
 Ring $outer (New-Object Drawing.Pen $c,4); Ring ($outer-$deep-2*$step*.72) (New-Object Drawing.Pen $c,4)
 $pen=New-Object Drawing.Pen $c,$lw; $pen.LineJoin='Miter'; $top=$outer-$step*.72; $unit=2*[Math]::PI/$keys
 for($k=0;$k -lt $keys;$k++){ $pts=New-Object Collections.Generic.List[Drawing.PointF]
  $way=@(0,2),@(0,0),@(2,0),@(2,1),@(.95,1)
  for($i=1;$i -lt $way.Count;$i++){ for($j=0;$j -le 10;$j++){ $a=$way[$i-1][0]+($way[$i][0]-$way[$i-1][0])*$j/10; $v=$way[$i-1][1]+($way[$i][1]-$way[$i-1][1])*$j/10; $an=($k+$a/3)*$unit-[Math]::PI/2; $ra=$top-$v*$step; $pts.Add((New-Object Drawing.PointF ([single]($N/2+[Math]::Cos($an)*$ra)),([single]($N/2+[Math]::Sin($an)*$ra)))) } }
  $clean=New-Object Collections.Generic.List[Drawing.PointF]; foreach($p0 in $pts){ if(-not $clean.Count -or [Math]::Abs($clean[$clean.Count-1].X-$p0.X)+[Math]::Abs($clean[$clean.Count-1].Y-$p0.Y) -gt .01){ $clean.Add($p0) } }; $g.DrawLines($pen,$clean.ToArray()) }
 Ring ($top-2*$step) (New-Object Drawing.Pen $c,$lw) }
$g.ResetTransform()
Line 'ELYSIUM' $main 'Regular' $wide 0 358 6
if($small -eq 'same'){ Line 'or' $main 'Regular' 0 40 434 3 } else { Line 'or' (New-Object Drawing.FontFamily $small) 'Italic' 0 42 433 3 }
Line 'BUST' $main 'Regular' 0 88 517 7
$b.Save($out,[Drawing.Imaging.ImageFormat]::Png)
# how phones cut it: the middle two thirds, round or rounded
$v=New-Object Drawing.Bitmap 1000,440; $h=[Drawing.Graphics]::FromImage($v); $h.SmoothingMode='AntiAlias'; $h.InterpolationMode='HighQualityBicubic'; $h.Clear([Drawing.ColorTranslator]::FromHtml('#2b3440'))
function Cut($x,$y,$d,$round){ $p=New-Object Drawing.Drawing2D.GraphicsPath; if($round){ $p.AddEllipse($x,$y,$d,$d) }else{ $a=$d*.46; $p.AddArc($x,$y,$a,$a,180,90); $p.AddArc($x+$d-$a,$y,$a,$a,270,90); $p.AddArc($x+$d-$a,$y+$d-$a,$a,$a,0,90); $p.AddArc($x,$y+$d-$a,$a,$a,90,90); $p.CloseFigure() }; $t=New-Object Drawing.Bitmap $d,$d; $i=[Drawing.Graphics]::FromImage($t); $i.InterpolationMode='HighQualityBicubic'; $i.DrawImage($b,(New-Object Drawing.Rectangle 0,0,$d,$d),144,144,576,576,[Drawing.GraphicsUnit]::Pixel); $w=New-Object Drawing.TextureBrush $t; $w.TranslateTransform($x,$y); $h.FillPath($w,$p) }
Cut 20 20 400 $true; Cut 450 20 260 $false; Cut 740 20 160 $true; Cut 740 210 110 $false; Cut 870 210 72 $true
$v.Save($look,[Drawing.Imaging.ImageFormat]::Png); $g.Dispose(); $h.Dispose(); $b.Dispose(); $v.Dispose()