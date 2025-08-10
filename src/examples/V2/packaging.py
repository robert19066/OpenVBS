import os
from openvbs import package

# Define the OpenVBS root directory
openvbs_root = "c:\\Users\\Lenovo\\Desktop\\openVBS"

# Use compiled_output directory for both .sed and .exe files
output_dir = os.path.join(openvbs_root, "files", "compiled_output")
exe_name = os.path.join(output_dir, "installer.exe")
vbs_filename = os.path.basename(package.VBS_OUTPUT_PATH)

# Create the .sed file and run IExpress
sed_path = package.create_sed_file(output_dir, exe_name, vbs_filename, openvbs_root)
package.run_iexpress(sed_path)