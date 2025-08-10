import os
import subprocess
import sys

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
VBS_OUTPUT_PATH = os.path.join(BASE_DIR, 'files', 'windows', 'output.vbs')

if len(sys.argv) > 1:
    openvbs_root = sys.argv[1]
else:
    # fallback: current script's grandparent dir
    openvbs_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))

# Source VBS file location
vbs_path = os.path.join(openvbs_root, "files", "windows", "output.vbs")
vbs_filename = os.path.basename(vbs_path)

# Output directory for compiled files (.sed and .exe)
output_dir = os.path.join(openvbs_root, "files", "compiled_output")
exe_name = os.path.join(output_dir, "installer.exe")

def create_sed_file(output_dir, exe_name, vbs_filename, openvbs_root, sed_filename="package.sed"):
    """
    Creates a .sed file for IExpress packaging.
    
    - output_dir: directory to save the .sed file and .exe file
    - exe_name: full path of the installer exe to be created
    - vbs_filename: name of the VBS file (just the filename)
    - openvbs_root: root directory of OpenVBS where files/windows/output.vbs lives
    """
    # SourceFiles0 = folder containing the VBS file, for IExpress source
    source_folder = os.path.join(openvbs_root, "files", "windows")
    
    sed_content = f"""[Version]
Class=IEXPRESS
SEDVersion=3
[Options]
PackagePurpose=InstallApp
ShowInstallProgramWindow=1
HideExtractAnimation=0
UseLongFileName=1
InsideCompressed=0
CAB_FixedSize=0
CAB_ResvCode=0
RebootMode=NoRestart
InstallPrompt=
DisplayLicense=
FinishMessage=Installation complete.
TargetName={exe_name}
FriendlyName=OpenVBS Package
AppLaunched={vbs_filename}
PostInstallCmd=<None>
AdminQuietInstCmd=
UserQuietInstCmd=
SourceFiles=SourceFiles
[SourceFiles]
SourceFiles0={source_folder}
[SourceFiles0]
{vbs_filename}=
[InstallExecuteSequence]
"""
    
    # Create the .sed file in the output_dir (compiled_output)
    sed_path = os.path.join(output_dir, sed_filename)
    
    # Ensure the output directory exists
    os.makedirs(output_dir, exist_ok=True)
    
    with open(sed_path, "w", encoding="utf-8") as f:
        f.write(sed_content)
    
    return sed_path

def run_iexpress(sed_path):
    result = subprocess.run(['iexpress', '/N', sed_path], capture_output=True, text=True)
    if result.returncode == 0:
        print("[OpenVBS] Package created successfully!")
        print(f"[OpenVBS] Output directory: {output_dir}")
        print(f"[OpenVBS] Installer path: {exe_name}")
        print(f"[OpenVBS] SED file path: {sed_path}")
    else:
        print("[OpenVBS] IExpress error:", result.stderr)
        print("[OpenVBS] IExpress stdout:", result.stdout)

if __name__ == "__main__":
    # Check if VBS file exists
    if not os.path.isfile(vbs_path):
        print(f"[Error] Cannot find VBS file at: {vbs_path}")
        sys.exit(1)
    
    # Create .sed file and run IExpress
    sed_path = create_sed_file(output_dir, exe_name, vbs_filename, openvbs_root)
    run_iexpress(sed_path)