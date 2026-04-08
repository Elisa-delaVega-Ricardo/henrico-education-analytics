"""
Download Real VDOE SOL Data
============================
Run this script locally to download actual Virginia Department of Education
SOL test results. Downloads Division Subject-Area files for multiple years.

Source: https://www.doe.virginia.gov/data-policy-funding/data-reports/statistics-reports/sol-test-pass-rates-other-results
"""

import os
import urllib.request
import ssl

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), '..', 'data', 'raw')
os.makedirs(OUTPUT_DIR, exist_ok=True)

# VDOE direct download links (Division Subject-Area & Division Test-by-Test)
DOWNLOADS = {
    # Division Subject-Area (aggregated by subject)
    'division_subject_2024_2025.xls': 'https://www.doe.virginia.gov/home/showpublisheddocument/65231/638918222349300000',
    'division_subject_2023_2024.xls': 'https://www.doe.virginia.gov/home/showpublisheddocument/56492/638632943529970000',
    'division_subject_2022_2023.xls': 'https://www.doe.virginia.gov/home/showpublisheddocument/48939/638379725468370000',
    'division_subject_2021_2022.xls': 'https://www.doe.virginia.gov/home/showpublisheddocument/32594/638047216265870000',
    'division_subject_2020_2021.xls': 'https://www.doe.virginia.gov/home/showpublisheddocument/32568/638047216189130000',
    'division_subject_2018_2019.xls': 'https://www.doe.virginia.gov/home/showpublisheddocument/32592/638047216260530000',
    'division_subject_2017_2018.xls': 'https://www.doe.virginia.gov/home/showpublisheddocument/32556/638047215139530000',
    'division_subject_2016_2017.xls': 'https://www.doe.virginia.gov/home/showpublisheddocument/32544/638047215098900000',
    'division_subject_2015_2016.xls': 'https://www.doe.virginia.gov/home/showpublisheddocument/32532/638047215054830000',

    # Division Test-by-Test (detailed by test)
    'division_test_2024_2025.xls': 'https://www.doe.virginia.gov/home/showpublisheddocument/65225/638919009267630000',
    'division_test_2023_2024.xls': 'https://www.doe.virginia.gov/home/showpublisheddocument/56488/638632944185430000',
    'division_test_2022_2023.xls': 'https://www.doe.virginia.gov/home/showpublisheddocument/48904/638306336347830000',
    'division_test_2021_2022.xls': 'https://www.doe.virginia.gov/home/showpublisheddocument/32598/638047216275870000',

    # School Accreditation
    'accreditation_2024_2025.xlsx': 'https://www.doe.virginia.gov/home/showpublisheddocument/57720/638638962832830000',
    'accreditation_2023_2024.xlsx': 'https://www.doe.virginia.gov/home/showpublisheddocument/50022/638633143089700000',
}


def download_files():
    """Download all VDOE data files."""
    ctx = ssl.create_default_context()

    print("=" * 60)
    print("  VDOE SOL Data Downloader")
    print("=" * 60)

    for filename, url in DOWNLOADS.items():
        filepath = os.path.join(OUTPUT_DIR, filename)
        if os.path.exists(filepath):
            print(f"  ⏭  {filename} (already exists)")
            continue

        print(f"  ⬇  Downloading {filename}...")
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, context=ctx) as response:
                with open(filepath, 'wb') as f:
                    f.write(response.read())
            size_kb = os.path.getsize(filepath) / 1024
            print(f"      ✓ {size_kb:.0f} KB")
        except Exception as e:
            print(f"      ✗ Failed: {e}")

    print("\n" + "=" * 60)
    print(f"  Files saved to: {os.path.abspath(OUTPUT_DIR)}")
    print("=" * 60)
    print("\nNext step: Run the analysis pipeline")
    print("  python src/analysis_pipeline.py")


if __name__ == '__main__':
    download_files()
