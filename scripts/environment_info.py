"""Best-effort measurement metadata; unavailable values carry explicit reasons."""
import collections
import ctypes
import hashlib
import json
import os
from pathlib import Path
import shutil
import struct
import subprocess
import tempfile


def powershell(command):
    result = subprocess.run(['powershell.exe', '-NoProfile', '-NonInteractive', '-Command', command],
                            capture_output=True, text=True, timeout=20, check=True)
    return result.stdout.strip()


def core_classes(data):
    """Parse Windows SYSTEM_LOGICAL_PROCESSOR_INFORMATION_EX core records."""
    classes = collections.Counter()
    offset = 0
    while offset < len(data):
        if len(data)-offset < 8:
            raise ValueError('Truncated topology header')
        relationship, size = struct.unpack_from('<II', data, offset)
        if size < 8 or offset+size > len(data):
            raise ValueError('Invalid topology record size')
        if relationship == 0:
            if size < 32:
                raise ValueError('Truncated core record')
            classes[data[offset+9]] += 1
        offset += size
    if not classes:
        raise ValueError('No physical core records')
    return dict(sorted(classes.items()))


def windows_hardware():
    import winreg
    with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,
                        r'HARDWARE\DESCRIPTION\System\CentralProcessor\0') as key:
        cpu_name = winreg.QueryValueEx(key, 'ProcessorNameString')[0].strip()
    kernel = ctypes.WinDLL('kernel32', use_last_error=True)
    class Memory(ctypes.Structure):
        _fields_ = [('length', ctypes.c_uint32), ('load', ctypes.c_uint32)] + [
            (name, ctypes.c_uint64) for name in ['physical', 'available', 'page', 'available_page',
                                               'virtual', 'available_virtual', 'extended']]
    memory = Memory()
    memory.length = ctypes.sizeof(memory)
    if not kernel.GlobalMemoryStatusEx(ctypes.byref(memory)):
        raise ctypes.WinError(ctypes.get_last_error())
    size = ctypes.c_uint32()
    kernel.GetLogicalProcessorInformationEx(0, None, ctypes.byref(size))
    buffer = ctypes.create_string_buffer(size.value)
    if not kernel.GetLogicalProcessorInformationEx(0, buffer, ctypes.byref(size)):
        raise ctypes.WinError(ctypes.get_last_error())
    classes = core_classes(buffer.raw[:size.value])
    return dict(cpu_name=cpu_name, ram_bytes=memory.physical,
                physical_cores=sum(classes.values()),
                efficiency_classes={str(k): v for k, v in classes.items()},
                performance_cores=classes[max(classes)] if len(classes)==2 else None,
                efficiency_cores=classes[min(classes)] if len(classes)==2 else None,
                core_class_note='Windows EfficiencyClass: larger means higher performance. '
                                'P/E counts inferred only when two classes exist.' if len(classes)==2
                                else 'No unambiguous two-class P/E split; inspect efficiency_classes.',
                source='Windows registry, GlobalMemoryStatusEx, GetLogicalProcessorInformationEx')


def windows_power():
    class Power(ctypes.Structure):
        _fields_ = [(name, ctypes.c_ubyte) for name in ['ac', 'flags', 'percent', 'saver']] + [
            ('remaining', ctypes.c_uint32), ('full', ctypes.c_uint32)]
    status = Power()
    if not ctypes.windll.kernel32.GetSystemPowerStatus(ctypes.byref(status)):
        raise OSError('GetSystemPowerStatus failed')
    result = dict(ac_connected={0: False, 1: True}.get(status.ac),
                  battery_percent=None if status.percent==255 else status.percent,
                  battery_saver=bool(status.saver), source='GetSystemPowerStatus/powercfg')
    try:
        result['active_scheme'] = subprocess.run(['powercfg', '/getactivescheme'],
            capture_output=True, text=True, check=True, timeout=10).stdout.strip()
        # Windows effective power overlay can differ from the selected legacy scheme.
        result['effective_mode_guid'] = powershell(
            'Add-Type -TypeDefinition \'using System; using System.Runtime.InteropServices; '
            'public class PowerMode { [DllImport("powrprof.dll")] public static extern uint '
            'PowerGetEffectiveOverlayScheme(out Guid g); }\'; '
            '$g=[Guid]::Empty; $r=[PowerMode]::PowerGetEffectiveOverlayScheme([ref]$g); '
            'if($r -ne 0){throw "Power mode query failed"}; $g.ToString()')
    except (OSError, subprocess.SubprocessError) as error:
        result['mode_error'] = str(error)
    return result


def openmp_info(compiler, executable):
    """Probe compiler macro and runtime resolution from the benchmark directory.

    This does not claim to recover the historical binary's compile-time macro.
    """
    source = r'''
#include <cstdio>
#include <omp.h>
#include <windows.h>
int main() {
    omp_set_dynamic(0);
    std::printf("%d\n", _OPENMP);
    char path[32768] = {};
    HMODULE module = GetModuleHandleA("libgomp-1.dll");
    if (module && GetModuleFileNameA(module,path,sizeof(path))) std::puts(path);
}
'''
    with tempfile.TemporaryDirectory(prefix='environment-probe-', dir=executable.parent) as directory:
        root = Path(directory)
        cpp = root/'probe.cpp'
        cpp.write_text(source, encoding='ascii')
        # The probe is placed beside the benchmark so app-local DLL selection matches.
        probe = executable.parent/(root.name+'.exe')
        try:
            subprocess.run([compiler, '-std=c++17', '-fopenmp', str(cpp), '-o', str(probe)],
                           capture_output=True, text=True, check=True, timeout=60)
            lines = subprocess.run([str(probe)], capture_output=True, text=True,
                                   check=True, timeout=10).stdout.splitlines()
            info = dict(compiler_openmp_macro=int(lines[0]),
                        source='Same-directory probe compiled with declared compiler and -fopenmp',
                        note='Compiler capability probe, not extraction of benchmark _OPENMP. '
                             'Use the compiler that built the benchmark.')
            if len(lines)>1:
                dll = Path(lines[1])
                escaped = str(dll).replace("'", "''")
                info['libgomp'] = dict(path=str(dll), sha256=hashlib.sha256(dll.read_bytes()).hexdigest(),
                    version=powershell(f"(Get-Item -LiteralPath '{escaped}').VersionInfo | "
                                       'Select-Object FileVersion,ProductVersion | ConvertTo-Json -Compress'))
                info['libgomp']['version'] = json.loads(info['libgomp']['version'])
                if not any(info['libgomp']['version'].values()):
                    info['libgomp']['version_note'] = 'DLL has no embedded version; SHA256 identifies this runtime.'
            else:
                info['libgomp'] = dict(path=None, version=None,
                    reason='Probe did not load libgomp-1.dll (possibly static or another runtime).')
            return info
        finally:
            probe.unlink(missing_ok=True)


def collect_environment(compiler, executable):
    result = {}
    collectors = dict(hardware=windows_hardware, power=windows_power,
                      openmp=lambda: openmp_info(shutil.which(compiler) or compiler, executable))
    for name, collect in collectors.items():
        if os.name != 'nt':
            result[name] = dict(unavailable='Automatic detailed collection currently supports Windows only.')
            continue
        try:
            result[name] = collect()
        except (OSError, ValueError, subprocess.SubprocessError) as error:
            result[name] = dict(unavailable=str(error))
    return result
