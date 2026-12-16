def test_excel_report_export(client, sample_sales):
    response = client.get("/api/reports/excel")
    assert response.status_code == 200
    assert "spreadsheetml" in response.headers["content-type"]
    assert response.content.startswith(b"PK")


def test_pdf_report_export(client, sample_sales):
    response = client.get("/api/reports/pdf")
    assert response.status_code == 200
    assert response.headers["content-type"] == "application/pdf"
    assert response.content.startswith(b"%PDF")
