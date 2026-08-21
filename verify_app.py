import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'edna_project.settings')
django.setup()

from django.test import Client
from core.models import Sample

def test_app():
    print("Testing eDNA Biodiversity Platform endpoints...")
    client = Client()

    endpoints = [
        '/',
        '/samples/',
        '/taxonomy/',
        '/unknowns/',
        '/biodiversity/',
        '/threats/',
        '/map/',
        '/reports/',
        '/methodology/',
    ]

    for ep in endpoints:
        resp = client.get(ep)
        print(f"Endpoint '{ep}' -> Status Code {resp.status_code}")
        assert resp.status_code == 200, f"Failed at {ep}"

    # Test Sample Detail and Reports for sample 1
    s = Sample.objects.first()
    if s:
        detail_url = f'/samples/{s.id}/'
        pdf_url = f'/samples/{s.id}/pdf/'
        csv_url = f'/samples/{s.id}/csv/'

        r_detail = client.get(detail_url)
        print(f"Sample Detail '{detail_url}' -> Status {r_detail.status_code}")
        assert r_detail.status_code == 200

        r_pdf = client.get(pdf_url)
        print(f"PDF Download '{pdf_url}' -> Status {r_pdf.status_code}, Bytes: {len(r_pdf.content)}")
        assert r_pdf.status_code == 200 and len(r_pdf.content) > 1000

        r_csv = client.get(csv_url)
        print(f"CSV Download '{csv_url}' -> Status {r_csv.status_code}, Length: {len(r_csv.content)}")
        assert r_csv.status_code == 200 and len(r_csv.content) > 100

    print("ALL ENDPOINT VERIFICATIONS PASSED SUCCESSFULLY!")

if __name__ == "__main__":
    test_app()
