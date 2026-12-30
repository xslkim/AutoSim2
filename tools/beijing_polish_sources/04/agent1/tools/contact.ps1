param([string]$Mode='probe',[int]$Width=178)
Add-Type -AssemblyName System.Drawing
$a=Split-Path $PSScriptRoot
$root=Join-Path $a 'inspection'
New-Item -ItemType Directory -Path $root -Force|Out-Null
$all=Get-Content "$a/$Mode-pairs.json" -Raw -Encoding utf8|ConvertFrom-Json
foreach($c in $all.psobject.Properties.Name){
 $row=$all.$c
 $h=[int]($Width*.64)
 $r=[math]::Ceiling($row.Count/3)
 $b=New-Object System.Drawing.Bitmap (9*$Width+18),($r*($h+17))
 $g=[Drawing.Graphics]::FromImage($b)
 $g.Clear([Drawing.Color]::FromArgb(34,34,34))
 $font=New-Object Drawing.Font 'Consolas',9
 for($i=0;$i -lt $row.Count;$i++){
   $x=($i%3)*(3*$Width+6)
   $y=[math]::Floor($i/3)*($h+17)
   $g.DrawString($row[$i][0],$font,[Drawing.Brushes]::White,$x,$y)
   for($k=1;$k -le 3;$k++){
     $f=$row[$i][$k]
     if(!$f){continue}
     $im=[Drawing.Image]::FromFile($f)
     $v=[math]::Min($Width/$im.Width,$h/$im.Height)
     $g.DrawImage($im,[int]($x+($k-1)*$Width),[int]($y+16),[int]($im.Width*$v),[int]($im.Height*$v))
     $im.Dispose()
   }
 }
 $b.Save("$root/$Mode-$c.jpg",[Drawing.Imaging.ImageFormat]::Jpeg)
 $g.Dispose()
 $b.Dispose()
 $font.Dispose()
}
