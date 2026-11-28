# Runner-only, for the reviewed relative-ntfs profile. The candidate never supplies this helper.
Add-Type -TypeDefinition @'
using System;
using System.IO;
using System.Text;
using System.Security.AccessControl;
using System.Security.Principal;
using System.Runtime.InteropServices;
using Microsoft.Win32.SafeHandles;

public static class RelativeFixtureDirectory {
    const uint ShareReadWrite = 3, ReadAttributes = 0x80, Traverse = 0x20;
    const uint ReadControl = 0x20000, Delete = 0x10000, Synchronize = 0x100000;
    const uint DirectoryFlags = 0x02000000 | 0x00200000; // backup semantics, open reparse point
    const uint CreateNew = 2, Directory = 1, Synchronous = 0x20, OpenReparse = 0x00200000;
    const int All = 0x1f01ff;
    [StructLayout(LayoutKind.Sequential)] struct UnicodeName {
        public ushort Length, MaximumLength; public IntPtr Buffer;
    }
    [StructLayout(LayoutKind.Sequential)] struct ObjectAttributes {
        public int Length; public IntPtr Root, Name; public uint Flags; public IntPtr Security, Quality;
    }
    [StructLayout(LayoutKind.Sequential)] struct IoStatus { public IntPtr Status; public UIntPtr Information; }
    [StructLayout(LayoutKind.Sequential)] struct FileInformation {
        public uint Attributes;
        public System.Runtime.InteropServices.ComTypes.FILETIME Creation, Access, Write;
        public uint Volume, SizeHigh, SizeLow, Links, IndexHigh, IndexLow;
    }
    [DllImport("kernel32.dll", CharSet=CharSet.Unicode, ExactSpelling=true)]
    static extern SafeFileHandle CreateFileW(string name, uint access, uint sharing, IntPtr security,
        uint disposition, uint flags, IntPtr template);
    [DllImport("ntdll.dll", ExactSpelling=true)]
    static extern int NtCreateFile(out SafeFileHandle file, uint access, ref ObjectAttributes attributes,
        out IoStatus status, IntPtr allocation, uint fileAttributes, uint sharing, uint disposition,
        uint options, IntPtr ea, uint eaLength);
    [DllImport("kernel32.dll", CharSet=CharSet.Unicode, ExactSpelling=true)]
    static extern uint GetFinalPathNameByHandleW(SafeFileHandle file, StringBuilder buffer, uint length, uint flags);
    [DllImport("kernel32.dll", ExactSpelling=true)]
    static extern bool GetFileInformationByHandle(SafeFileHandle file, out FileInformation info);
    [DllImport("kernel32.dll", ExactSpelling=true)]
    static extern bool SetFileInformationByHandle(SafeFileHandle file, int infoClass, ref byte data, uint size);
    [DllImport("advapi32.dll", ExactSpelling=true)]
    static extern uint GetSecurityInfo(SafeFileHandle file, int type, uint fields, out IntPtr owner,
        out IntPtr group, out IntPtr dacl, out IntPtr sacl, out IntPtr descriptor);
    [DllImport("advapi32.dll", ExactSpelling=true)]
    static extern uint GetSecurityDescriptorLength(IntPtr descriptor);
    [DllImport("kernel32.dll", ExactSpelling=true)]
    static extern IntPtr LocalFree(IntPtr address);

    public static SafeFileHandle Hold(string path, bool willCreateChild) {
        uint access = ReadAttributes | Traverse | (willCreateChild ? 4u : 0u);
        var file = CreateFileW(path, access, ShareReadWrite, IntPtr.Zero, 3, DirectoryFlags, IntPtr.Zero);
        if (file.IsInvalid) { file.Dispose(); throw new IOException("Directory pin failed"); }
        return file;
    }

    // FILE_CREATE, relative to a pinned parent, creates the private DACL and obtains the
    // original handle in one operation. A pre-existing name is always a failure.
    public static SafeFileHandle Create(SafeFileHandle parent, string leaf, SecurityIdentifier owner) {
        if (leaf != "20261027-hub-relay-relative-ntfs" && leaf != "relative-fixtures")
            throw new IOException("Unexpected fixture component");
        var descriptor = new RawSecurityDescriptor("O:" + owner.Value + "D:P(A;OICI;FA;;;" +
            owner.Value + ")(A;OICI;FA;;;SY)");
        var bytes = new byte[descriptor.BinaryLength];
        descriptor.GetBinaryForm(bytes, 0);
        var pinned = GCHandle.Alloc(bytes, GCHandleType.Pinned);
        IntPtr buffer = IntPtr.Zero, name = IntPtr.Zero;
        try {
            buffer = Marshal.StringToHGlobalUni(leaf);
            var u = new UnicodeName { Length=(ushort)(2 * leaf.Length),
                MaximumLength=(ushort)(2 * (leaf.Length + 1)), Buffer=buffer };
            name = Marshal.AllocHGlobal(Marshal.SizeOf(typeof(UnicodeName)));
            Marshal.StructureToPtr(u, name, false);
            var attrs = new ObjectAttributes { Length=Marshal.SizeOf(typeof(ObjectAttributes)),
                Root=parent.DangerousGetHandle(), Name=name, Flags=0x1040, Security=pinned.AddrOfPinnedObject() };
            SafeFileHandle file; IoStatus io;
            int status = NtCreateFile(out file, Delete | Synchronize | ReadControl | ReadAttributes | Traverse | 5,
                ref attrs, out io, IntPtr.Zero, 0, ShareReadWrite, CreateNew,
                Directory | Synchronous | OpenReparse, IntPtr.Zero, 0);
            GC.KeepAlive(parent);
            if (status != 0 || file == null || file.IsInvalid || io.Information.ToUInt64() != 2) {
                if (file != null) file.Dispose();
                throw new IOException("Exclusive directory creation failed");
            }
            return file;
        } finally {
            if (name != IntPtr.Zero) Marshal.FreeHGlobal(name);
            if (buffer != IntPtr.Zero) Marshal.FreeHGlobal(buffer);
            pinned.Free();
        }
    }
    public static string Identity(SafeFileHandle file, string path) {
        FileInformation i;
        var final = new StringBuilder(32768);
        uint count = GetFinalPathNameByHandleW(file, final, (uint)final.Capacity, 0);
        if (count == 0 || count >= final.Capacity ||
            !String.Equals(final.ToString().TrimEnd('\\'), (@"\\?\" + path).TrimEnd('\\'), StringComparison.OrdinalIgnoreCase) ||
            !GetFileInformationByHandle(file, out i) || (i.Attributes & 0x410) != 0x10 ||
            (i.IndexHigh == 0 && i.IndexLow == 0))
            throw new IOException("Directory binding rejected");
        return i.Volume.ToString("x8") + i.IndexHigh.ToString("x8") + i.IndexLow.ToString("x8");
    }
    public static bool PrivateOwner(SafeFileHandle file, SecurityIdentifier owner) {
        IntPtr o, g, d, s, ptr;
        if (GetSecurityInfo(file, 1, 5, out o, out g, out d, out s, out ptr) != 0) return false;
        try {
            var data = new byte[GetSecurityDescriptorLength(ptr)];
            Marshal.Copy(ptr, data, 0, data.Length);
            var desc = new RawSecurityDescriptor(data, 0);
            if (!owner.Equals(desc.Owner) || (desc.ControlFlags & ControlFlags.DiscretionaryAclProtected) == 0 ||
                desc.DiscretionaryAcl == null || desc.DiscretionaryAcl.Count != 2) return false;
            int userRules = 0, systemRules = 0;
            foreach (GenericAce entry in desc.DiscretionaryAcl) {
                var rule = entry as CommonAce;
                if (rule == null || rule.IsCallback || rule.AceQualifier != AceQualifier.AccessAllowed ||
                    rule.AccessMask != All || rule.AceFlags != (AceFlags.ContainerInherit | AceFlags.ObjectInherit)) return false;
                if (rule.SecurityIdentifier.Equals(owner)) userRules++;
                else if (rule.SecurityIdentifier.IsWellKnown(WellKnownSidType.LocalSystemSid)) systemRules++;
                else return false;
            }
            return userRules == 1 && systemRules == 1;
        } finally { LocalFree(ptr); }
    }
    public static void DeleteEmpty(SafeFileHandle file) {
        // FileDispositionInfo is identity-bound and the kernel refuses a nonempty directory.
        byte remove = 1;
        if (!SetFileInformationByHandle(file, 4, ref remove, 1)) throw new IOException("Empty cleanup refused");
    }
}
'@

function Remove-RelativeNtfsFixture {
    param([Parameter(Mandatory)] $Receipt)
    $failed = $false
    try {
        for ($i = $Receipt.Owned.Count - 1; $i -ge 0; $i--) {
            $entry = $Receipt.Owned[$i]
            try {
                $identity = [RelativeFixtureDirectory]::Identity($entry.Handle, $entry.Path)
                if (($entry.Id -and $identity -cne $entry.Id) -or
                    -not [RelativeFixtureDirectory]::PrivateOwner($entry.Handle, $Receipt.Owner) -or
                    @([IO.Directory]::EnumerateFileSystemEntries($entry.Path)).Count -ne 0) {
                    throw 'Owned fixture validation failed'
                }
                [RelativeFixtureDirectory]::DeleteEmpty($entry.Handle)
            } catch { $failed = $true } finally { $entry.Handle.Dispose() }
            try {
                # Enumerate only this exact leaf in the known parent. Access failures are errors.
                $remaining = [IO.Directory]::EnumerateFileSystemEntries(
                    [IO.Path]::GetDirectoryName($entry.Path), [IO.Path]::GetFileName($entry.Path))
                if (@($remaining).Count -ne 0) { $failed = $true }
            } catch { $failed = $true }
        }
    } finally {
        foreach ($file in $Receipt.Pins) { $file.Dispose() }
    }
    if ($failed) { throw 'Relative NTFS owned-directory cleanup failed' }
}

function New-RelativeNtfsFixture {
    param([Parameter(Mandatory)][string] $RunRoot, [Parameter(Mandatory)][string] $SourceRoot)
    $receipt = [pscustomobject]@{
        Pins = [Collections.Generic.List[Microsoft.Win32.SafeHandles.SafeFileHandle]]::new()
        Owned = [Collections.Generic.List[object]]::new()
        Owner = $null
        ParentPath = $null
    }
    try {
        $workspace = $env:GITHUB_WORKSPACE
        foreach ($path in @($workspace, $RunRoot, $SourceRoot)) {
            if ($path -notmatch '\A[A-Za-z]:\\' -or $path.Substring(2) -match '[:/]' -or
                [IO.Path]::GetFullPath($path) -cne $path) { throw 'Invalid input layout' }
        }
        if ([IO.Path]::GetDirectoryName($RunRoot) -cne $workspace -or
            $SourceRoot -cne [IO.Path]::Combine($RunRoot, 'checkouts', 'source')) { throw 'Unexpected checkout layout' }
        $pilot = [IO.DirectoryInfo]::new([IO.Path]::Combine($SourceRoot, 'products', 'device-bridge', 'windows', 'native-pilot'))
        $ancestor = $pilot
        for ($i = 0; $i -lt 6; $i++) { $ancestor = $ancestor.Parent }
        if ($ancestor.FullName -cne $RunRoot) { throw 'Incorrect fixture ancestor' }
        $drive = [IO.DriveInfo]::new([IO.Path]::GetPathRoot($RunRoot))
        if ($drive.DriveType -ne [IO.DriveType]::Fixed -or $drive.DriveFormat -cne 'NTFS') { throw 'Local NTFS required' }
        $chain = [Collections.Generic.Stack[string]]::new()
        for ($dir = $pilot; $null -ne $dir; $dir = $dir.Parent) { $chain.Push($dir.FullName) }
        $creator = $null
        foreach ($path in $chain) {
            $isRunRoot = $path -ceq $RunRoot
            $handle = [RelativeFixtureDirectory]::Hold($path, $isRunRoot)
            $receipt.Pins.Add($handle)
            $null = [RelativeFixtureDirectory]::Identity($handle, $path)
            if ($isRunRoot) { $creator = $handle }
        }
        if ($null -eq $creator) { throw 'Run root pin missing' }
        $identity = [Security.Principal.WindowsIdentity]::GetCurrent()
        try { $receipt.Owner = $identity.User } finally { $identity.Dispose() }
        $parent = $RunRoot
        foreach ($leaf in @('20261027-hub-relay-relative-ntfs', 'relative-fixtures')) {
            $path = [IO.Path]::Combine($parent, $leaf)
            $handle = [RelativeFixtureDirectory]::Create($creator, $leaf, $receipt.Owner)
            $entry = [pscustomobject]@{ Path = $path; Handle = $handle; Id = $null }
            $receipt.Owned.Add($entry)
            $entry.Id = [RelativeFixtureDirectory]::Identity($handle, $path)
            if (-not [RelativeFixtureDirectory]::PrivateOwner($handle, $receipt.Owner) -or
                @([IO.Directory]::EnumerateFileSystemEntries($path)).Count -ne 0) {
                throw 'Private empty directory required'
            }
            $creator = $handle
            $parent = $path
        }
        $receipt.ParentPath = $parent
        return $receipt
    } catch {
        try { Remove-RelativeNtfsFixture -Receipt $receipt }
        catch { throw 'Relative NTFS fixture setup and cleanup failed' }
        throw 'Relative NTFS fixture setup failed'
    }
}
