# Create a direct, console-free desktop shortcut and a matching Start Menu link.
# No admin rights, no permanent execution-policy change.
param([switch]$Exe)
$ErrorActionPreference = 'Stop'
$appId = 'Padlizsanfansub.PadlizsanStudio.Desktop'
$folder = $PSScriptRoot
$iconPath = Join-Path $folder 'PadlizsanStudio.ico'
$linkName = 'Padlizsan Studio.lnk'

if (-not (Test-Path -LiteralPath $iconPath -PathType Leaf)) {
    throw 'PadlizsanStudio.ico nem talalhato.'
}
# -Exe is retained for compatibility; both entry points use the native app.
$target = Join-Path $folder 'Studio_APP\PadlizsanStudio\PadlizsanStudio.exe'
$marker = Join-Path $folder 'Studio_APP\PadlizsanStudio\.studio-app-ready'
if (-not (Test-Path -LiteralPath $target -PathType Leaf) -or
    -not (Test-Path -LiteralPath $marker -PathType Leaf)) {
    throw 'A sajat ikonos EXE meg nincs keszen. Futtasd az install.bat vagy a Build_EXE_Windows.bat fajlt.'
}
$arguments = ''

# WScript.Shell handles the regular .lnk fields. The property store gives the
# shortcut the same AppUserModelID as the running Studio, so the taskbar can
# group it with the correct icon rather than Python.
$csharp = @'
using System;
using System.Runtime.InteropServices;
using System.Runtime.InteropServices.ComTypes;

public static class PadlizsanShortcutProperties
{
    [ComImport, Guid("00021401-0000-0000-C000-000000000046")]
    private class ShellLink { }

    [StructLayout(LayoutKind.Sequential)]
    private struct PropertyKey
    {
        public Guid fmtid;
        public uint pid;
    }

    // PROPVARIANT: the native union is large enough for a count+pointer pair.
    // The string pointer occupies the first field of that union.
    [StructLayout(LayoutKind.Sequential)]
    private struct PropVariant
    {
        public ushort vt;
        public ushort reserved1;
        public ushort reserved2;
        public ushort reserved3;
        public IntPtr pointer;
        public IntPtr padding;
    }

    [ComImport, Guid("886D8EEB-8CF2-4446-8D02-CDBA1DBDCF99"),
     InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    private interface IPropertyStore
    {
        [PreserveSig] int GetCount(out uint count);
        [PreserveSig] int GetAt(uint index, out PropertyKey key);
        [PreserveSig] int GetValue(ref PropertyKey key, out PropVariant value);
        [PreserveSig] int SetValue(ref PropertyKey key, ref PropVariant value);
        [PreserveSig] int Commit();
    }

    [DllImport("ole32.dll")]
    private static extern int PropVariantClear(ref PropVariant value);

    public static void SetAppId(string shortcut, string appId)
    {
        object link = new ShellLink();
        PropVariant variant = new PropVariant();
        try
        {
            IPersistFile persist = (IPersistFile)link;
            persist.Load(shortcut, 2); // STGM_READWRITE
            IPropertyStore store = (IPropertyStore)link;
            PropertyKey key = new PropertyKey();
            key.fmtid = new Guid("9F4C2855-9F79-4B39-A8D0-E1D42DE1D5F3");
            key.pid = 5; // PKEY_AppUserModel_ID
            variant.vt = 31; // VT_LPWSTR
            variant.pointer = Marshal.StringToCoTaskMemUni(appId);
            Marshal.ThrowExceptionForHR(store.SetValue(ref key, ref variant));
            Marshal.ThrowExceptionForHR(store.Commit());
            persist.Save(shortcut, true);
        }
        finally
        {
            PropVariantClear(ref variant);
            Marshal.FinalReleaseComObject(link);
        }
    }
}
'@

$propertySupport = $true
try {
    if (-not ('PadlizsanShortcutProperties' -as [type])) { Add-Type -TypeDefinition $csharp -Language CSharp }
} catch {
    $propertySupport = $false
    Write-Warning 'A parancsikon AppUserModelID tulajdonsaga nem allithato be; az ikon es a konzol nelkuli inditas ettol meg mukodik.'
}

$shell = New-Object -ComObject WScript.Shell
$desktop = [Environment]::GetFolderPath('DesktopDirectory')
$programs = [Environment]::GetFolderPath('Programs')
if (-not $desktop -or -not (Test-Path -LiteralPath $desktop -PathType Container)) {
    throw 'Az Asztal mappa nem talalhato.'
}
$destinations = @((Join-Path $desktop $linkName))
if ($programs -and (Test-Path -LiteralPath $programs -PathType Container)) {
    $destinations += (Join-Path $programs $linkName)
}
foreach ($linkPath in $destinations) {
    $shortcut = $shell.CreateShortcut($linkPath)
    $shortcut.TargetPath = $target
    $shortcut.Arguments = $arguments
    $shortcut.WorkingDirectory = $folder
    $shortcut.IconLocation = "$target,0"
    $shortcut.Description = 'Padlizsan Studio - konzol nelkuli inditas'
    $shortcut.WindowStyle = 1
    $shortcut.Save()
    [void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($shortcut)
    if ($propertySupport) {
        try {
            [PadlizsanShortcutProperties]::SetAppId($linkPath, $appId)
        } catch {
            Write-Warning "A tálcaazonosito nem volt mentheto: $linkPath"
        }
    }
    Write-Host "Parancsikon: $linkPath"
}
[void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($shell)
