param(
    [string]$InputZip='FS25_TheContractorsYard_0.3.18.0.zip',
    [string]$OutputZip='FS25_TheContractorsYard_0.3.19.0.zip'
)
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.IO.Compression.FileSystem
$expected='2f96cdeea2dce4f0624c880798ef7282da10e3632429711f5db861c2dac62d40'
if ((Get-FileHash -LiteralPath $InputZip -Algorithm SHA256).Hash.ToLowerInvariant() -ne $expected) { throw 'Input is not the reconciled 0.3.18.0 package. Stop for conflict review.' }
if (Test-Path -LiteralPath $OutputZip) { throw 'Candidate already exists; do not overwrite.' }
Copy-Item -LiteralPath $InputZip -Destination $OutputZip
$encoding=[Text.UTF8Encoding]::new($false)
function Get-Text([IO.Compression.ZipArchive]$Zip,[string]$Path){
    $e=$Zip.GetEntry($Path);if(-not $e){throw "Missing ZIP entry: $Path"}
    $reader=[IO.StreamReader]::new($e.Open())
    try { return $reader.ReadToEnd() } finally{$reader.Dispose()}
}
function Set-Text([IO.Compression.ZipArchive]$Zip,[string]$Path,[string]$Text){
    $e=$Zip.GetEntry($Path);if(-not $e){throw "Missing ZIP entry: $Path"}
    $e.Delete();$e=$Zip.CreateEntry($Path,[IO.Compression.CompressionLevel]::Optimal)
    $stream=$e.Open();try{$bytes=$encoding.GetBytes($Text);$stream.Write($bytes,0,$bytes.Length)}finally{$stream.Dispose()}
}
function Replace-One([string]$Source,[string]$Old,[string]$New){
    if(([regex]::Matches($Source,[regex]::Escape($Old))).Count -ne 1){throw "Expected exactly one match: $($Old.Substring(0,[Math]::Min(100,$Old.Length)))"}
    return $Source.Replace($Old,$New)
}
function Replace-Block([string]$Source,[string]$Begin,[string]$End,[string]$Replacement){
    $a=$Source.IndexOf($Begin,[StringComparison]::Ordinal);if($a -lt 0){throw "Missing start $Begin"}
    $b=$Source.IndexOf($End,$a,[StringComparison]::Ordinal);if($b -lt 0){throw "Missing end $End"}
    return $Source.Substring(0,$a)+$Replacement+$Source.Substring($b)
}
$z=[IO.Compression.ZipFile]::Open($OutputZip,[IO.Compression.ZipArchiveMode]::Update)
try {
    $p='modDesc.xml'
    $t=Get-Text $z $p
    $t=Replace-One $t '<version>0.3.18.0</version>' '<version>0.3.19.0</version>'
    $t=Replace-One $t 'Two additional development facilities: agricultural drive-through wash bay and metered MWC-250 water connection.' 'Includes a drive-through wash bay with integrated metered water pump; legacy MWC-250 connections remain compatible with existing saves.'
    Set-Text $z $p $t

    $p='xml/agriculturalWashBay.xml'
    $t=Get-Text $z $p
    $t=Replace-One $t '<name>Agricultural drive-through wash bay</name>' '<name>Agricultural drive-through wash bay with pump</name>'
    $t=Replace-One $t '<price>22500</price>' '<price>27500</price>'
    $t=Replace-One $t '<dailyUpkeep>10</dailyUpkeep>' '<dailyUpkeep>15</dailyUpkeep>'
    $t=Replace-One $t 'Automatic water-fed drive-through wash gantry. Requires nearby MWC-250 mains or stored water.' 'Automatic drive-through wash gantry with its own metered water pump; no separate connection or tank required.'
    $t=Replace-One $t '<yardWater kind="wash" rate="120" capacity="2000"' '<yardWater kind="wash" selfSupply="true" rate="120" capacity="0" tariff="2.5"'
    Set-Text $z $p $t

    $p='xml/mwc250.xml'
    $t=Get-Text $z $p
    $t=Replace-One $t '<showInStore>true</showInStore>' '<showInStore>false</showInStore>'
    Set-Text $z $p $t

    $p='scripts/PlaceableYardWater.lua'
    $t=Get-Text $z $p
    $nl=if($t.Contains("`r`n")){"`r`n"}else{"`n"}
    $t=Replace-One $t 'schema:register(XMLValueType.STRING,key.."#kind","mains or wash")' ('schema:register(XMLValueType.STRING,key.."#kind","mains or wash")'+$nl+'    schema:register(XMLValueType.BOOL,key.."#selfSupply","Integrated pump; does not need a separate mains connection")')
    $t=Replace-One $t 'local s={kind=kind,rate=num("rate",kind=="mains" and 250 or 120),radius=num("radius",25),' 'local s={kind=kind,selfSupply=kind=="wash" and xml:getValue(key.."#selfSupply",false)==true,rate=num("rate",kind=="mains" and 250 or 120),radius=num("radius",25),'
    $t=Replace-One $t 'lastSentBuffer=0}' 'lastSentBuffer=0,lastSentMeter=0}'
    $t=Replace-One $t 'table.insert(infoTable,{title="Wash water",text=string.format("%.0f / %.0f L",s.buffer,s.capacity)})' (@(
      'if s.selfSupply then',
      '            table.insert(infoTable,{title="Water supply",text="Integrated pump"})',
      '            table.insert(infoTable,{title="Water used",text=string.format("%.0f L",s.meter)})',
      '        else',
      '            table.insert(infoTable,{title="Wash water",text=string.format("%.0f / %.0f L",s.buffer,s.capacity)})',
      '        end'
    ) -join $nl)
    # Determine consumption directly from the pump; never buffer or withdraw water from another mod/placeable.
    $t=Replace-One $t 'local function vehicleInside(v, s)' (@(
      'function W.pumpWater(rate,ms)',
      '    if not valid(rate) or not valid(ms) then return 0,0 end',
      '    local delivered=rate*ms/60000',
      '    return delivered,delivered>0 and 1 or 0',
      'end',
      'local function integratedWater(s,ms,farmId)',
      '    local litres,share=W.pumpWater(s.rate,ms)',
      '    if litres>0 then',
      '        local moneyType=MoneyType and MoneyType.PURCHASE_WATER',
      '        -- Meter water only while actually washing. Same tariff as the former mains supply.',
      '        if moneyType~=nil and g_currentMission.addMoney~=nil and s.tariff>0 then',
      '            g_currentMission:addMoney(-litres*s.tariff/1000,farmId,moneyType,false,false)',
      '        end',
      '        s.meter=s.meter+litres',
      '    end',
      '    return litres,share',
      'end',
      'local function vehicleInside(v, s)'
    ) -join $nl)
    $t=Replace-One $t ('local x,_,z=getWorldTranslation(s.origin)'+$nl+'    local sources=updateSources()') ('if not s.selfSupply then'+$nl+'    local x,_,z=getWorldTranslation(s.origin)'+$nl+'    local sources=updateSources()')
    $t=Replace-One $t ('s.buffer=s.buffer+buyWater(source,math.min(s.capacity-s.buffer,limit),farm)'+$nl+'    end'+$nl+'    local targets=collect(s,farm)') ('s.buffer=s.buffer+buyWater(source,math.min(s.capacity-s.buffer,limit),farm)'+$nl+'    end'+$nl+'    else'+$nl+'        s.buffer=0 -- direct pump, no water tank'+$nl+'    end'+$nl+'    local targets=collect(s,farm)')
    $t=Replace-One $t 's.buffer,delivered,share=W.draw(s.buffer,s.rate,ms)' (@(
        'if s.selfSupply then',
        '            delivered,share=integratedWater(s,ms,farm)',
        '        else',
        '            s.buffer,delivered,share=W.draw(s.buffer,s.rate,ms)',
        '        end'
    ) -join $nl)
    $t=Replace-One $t ('if previous~=s.state or math.abs(s.lastSentBuffer-s.buffer)>=1 then'+$nl+'        s.lastSentBuffer=s.buffer') ('if previous~=s.state or math.abs(s.lastSentBuffer-s.buffer)>=1 or math.abs((s.lastSentMeter or 0)-s.meter)>=1 then'+$nl+'        s.lastSentBuffer=s.buffer'+$nl+'        s.lastSentMeter=s.meter')
    Set-Text $z $p $t

    # Merge the proven 0.3.15 collision flags into the latest geometry/configuration, not the old geometry.
    foreach($p in @('i3d/agriculturalWashBay.i3d','i3d/mwc250.i3d')){
        $t=Get-Text $z $p
        $physical=([regex]::Matches($t,'collisionFilterGroup="0x1024"')).Count
        $picks=([regex]::Matches($t,'collisionFilterGroup="0x2000"')).Count
        $static=([regex]::Matches($t,'static="true"')).Count
        if($physical -le 0 -or $physical -ne $picks -or $static -ne ($physical+$picks) -or $t.Contains('collision="true"')){throw "Unexpected collider layout: $p"}
        $t=$t.Replace('collisionFilterGroup="0x1024"','collisionFilterGroup="0x1034"').Replace('static="true"','static="true" collision="true"')
        Set-Text $z $p $t
    }
} finally { $z.Dispose() }
Write-Output "Created candidate: $OutputZip"

