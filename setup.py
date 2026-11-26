import os
import requests
from pathlib import Path
import zipfile, shutil, tempfile

PLUGIN_FOLDER = (
    Path(os.environ["ProgramData"])
    / "Autodesk"
    / "ApplicationPlugins"
    / "BHUTUU.bundle"
)
streetViewBundlePath = None
CONTENTS_FOLDER = PLUGIN_FOLDER / "Contents"

DLLS = {
    "PLBORDER.dll":
    "https://github.com/BHUTUU/PLBORDER/raw/refs/heads/main/bin/x64/Debug/net10.0-windows/PLBORDER.dll",

    "FixPlOverlap.dll":
    "https://github.com/BHUTUU/FixPlOverlap/raw/refs/heads/main/bin/x64/Debug/net8.0-windows/FixPlOverlap.dll",

    "PlIntersect.dll":
    "https://github.com/BHUTUU/PlIntersect/raw/refs/heads/main/bin/x64/Debug/net8.0-windows/PlIntersect.dll",

    "RotateViewport.dll":
    "https://github.com/BHUTUU/RotateViewport/raw/refs/heads/main/bin/x64/Debug/net8.0-windows/RotateViewport.dll",

    "ArcSegs.dll":
    "https://github.com/BHUTUU/ArcSegs/raw/refs/heads/main/bin/x64/Debug/net8.0-windows/ArcSegs.dll",

    "CoordinateLeader.dll":
    "https://github.com/BHUTUU/CoordinateLeader/raw/refs/heads/main/bin/Debug/CoordinateLeader.dll",

    "ACADMAKELINETYPE.dll":
    "https://github.com/BHUTUU/AcadMakeLinetype/raw/refs/heads/main/bin/x64/Debug/net8.0-windows/ACADMAKELINETYPE.dll",

    "AcadLineTypeSolution.dll":
    "https://github.com/BHUTUU/acadlinetype/raw/refs/heads/main/AcadLineTypeSolution/compiled_dll_for_direct_users/AcadLineTypeSolution.dll",
}

PACKAGE_XML = """<?xml version="1.0" encoding="utf-8"?>
<ApplicationPackage
    SchemaVersion="1.0"
    AutodeskProduct="AutoCAD"
    Name="BHUTUU Plugins"
    Description="BHUTUU AutoCAD Plugins"
    Author="Suman Kumar"
    Version="1.0.0">

    <CompanyDetails
        Name="BHUTUU"
        Url="https://github.com/BHUTUU"/>

    <Components>
"""

for dll in DLLS:
    PACKAGE_XML += f"""
        <ComponentEntry
            AppName="{dll[:-4]}"
            ModuleName="./Contents/{dll}"
            AppType=".Net"
            LoadOnAutoCADStartup="true">

            <RuntimeRequirements
                OS="Win64"
                Platform="AutoCAD*|C3D*"
                SeriesMin="R25"
                SeriesMax="R25.2"/>

        </ComponentEntry>
"""

PACKAGE_XML += """
    </Components>

</ApplicationPackage>
"""

def download(url, file):
    try:
        r = requests.get(url, timeout=30)
        r.raise_for_status()

        with open(file, "wb") as f:
            f.write(r.content)

        print(f"Downloaded {file.name}")

    except Exception as e:
        print(f"Failed: {file.name}")
        print(e)

# download and install streetViewlocate (dotnet framework 4.8) version: StreetViewLocate_V2.0.0
def download_and_setup_streetViewLocate():
    global streetViewBundlePath
    username = os.getenv("USERNAME")
    APP_NAME = "StreetViewLocate"
    local_appdata = os.path.join("C:\\Users", username, "AppData", "Local")
    programdata = "C:\\ProgramData\\Autodesk\\ApplicationPlugins"
    bundle_path = os.path.join(programdata, APP_NAME + ".bundle")
    streetViewBundlePath = bundle_path
    win64_path = os.path.join(bundle_path, "Contents", "Win64")
    compiled_dlls_zip_url = "https://github.com/BHUTUU/streetViewLocate/releases/download/StreetViewLocate_V2.0.0/StreetViewLocate_V2.0.0.zip"
    streetViewLocateDWGblock_url = "https://github.com/BHUTUU/streetViewLocate/releases/download/StreetViewLocate_V2.0.0/StreetViewBySumanKumarBHUTUU.zip"
    
    # if path bundle exist lets remove it.
    if bundle_path and os.path.exists(bundle_path):
        shutil.rmtree(bundle_path)

    # create the folder tree for bundle content
    os.makedirs(win64_path, exist_ok=True)

    # download the zip files at some temp location and extract into correct paths respectively.
    tempfoder = tempfile.mkdtemp()
    zip1 = os.path.join(tempfoder, "file1.zip")
    zip2 = os.path.join(tempfoder, "file2.zip")

    # Download
    d_zip1 = requests.get(compiled_dlls_zip_url, stream=True)
    with open(zip1, "wb") as zip_entry:
        zip_entry.write(d_zip1.content)
    zip_entry.close()

    d_zip2 = requests.get(streetViewLocateDWGblock_url, stream=True)
    with open(zip2, "wb") as zip_entry:
        zip_entry.write(d_zip2.content)
    zip_entry.close()

    # Extract
    with zipfile.ZipFile(zip1) as z:
        z.extractall(win64_path)
    
    with zipfile.ZipFile(zip2) as z:
        z.extractall(local_appdata)
    
    # Delete temp zip files after extraction
    shutil.rmtree(tempfoder)
    write_streetViewLocate_package_xml(bundle_path, APP_NAME, "2.0.0")
def write_streetViewLocate_package_xml(bundle_path, APP_NAME, APP_VERSION):

    xml_content = f"""<?xml version="1.0" encoding="utf-8"?>
<ApplicationPackage
SchemaVersion="1.0"
AutodeskProduct="AutoCAD|Civil3D"
Name="{APP_NAME}"
Description="Street View Locate Plugin for AutoCAD/CIVIL 3D"
AppVersion="{APP_VERSION}"
Author="Suman Kumar"
ProductType="Application">

<CompanyDetails Name="BHUTUU Technologies" Url="https://github.com/BHUTUU" />

<Components>

<RuntimeRequirements
    OS="Win64"
    SeriesMin="R24.2"
    SeriesMax="R25.1" />

<ComponentEntry
    AppName="{APP_NAME}"
    ModuleName="./Contents/Win64/StreetViewLocate_V{APP_VERSION}/StreetViewLocate.dll"
    AppDescription="StreetView Locate"
    LoadOnAutoCADStartup="True" />

</Components>

</ApplicationPackage>
"""

    with open(os.path.join(bundle_path, "PackageContents.xml"), "w", encoding="utf-8") as f:
        f.write(xml_content)
    f.close()


def main():

    CONTENTS_FOLDER.mkdir(parents=True, exist_ok=True)

    for name, url in DLLS.items():

        file = CONTENTS_FOLDER / name

        if file.exists():
            print(f"Exists: {name}")
            continue

        download(url, file)

    xml_file = PLUGIN_FOLDER / "PackageContents.xml"

    with open(xml_file, "w", encoding="utf8") as f:
        f.write(PACKAGE_XML)
    print("Downloading and configuring StreetViewLocate")
    download_and_setup_streetViewLocate()
    print()
    print("Installation completed.")
    print(f"Bundle location:\n{PLUGIN_FOLDER}\n{streetViewBundlePath}")


if __name__ == "__main__":
    main()
