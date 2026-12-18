
import os
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas


def generate_report(test_results):

    os.makedirs("reports", exist_ok=True)

    file_name = "reports/API_Test_Report.pdf"

    passed = sum(1 for t in test_results if t.get("result") == "PASS")
    failed = sum(1 for t in test_results if t.get("result") == "FAIL")
    errors = sum(1 for t in test_results if t.get("result") == "ERROR")

    pdf = canvas.Canvas(file_name, pagesize=A4)

    width, height = A4

    pdf.setFont("Helvetica-Bold", 20)
    pdf.drawString(50, height - 50, "AI API TESTING REPORT")

    pdf.setFont("Helvetica", 11)
    pdf.drawString(
        50, height - 85,
        f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}"
    )

    pdf.drawString(50, height - 120, f"Total Tests: {len(test_results)}")
    pdf.drawString(50, height - 145, f"Passed: {passed}")
    pdf.drawString(50, height - 170, f"Failed: {failed}")
    pdf.drawString(50, height - 195, f"Errors: {errors}")

    y = height - 240

    pdf.setFont("Helvetica-Bold", 13)
    pdf.drawString(50, y, "TEST DETAILS")

    y -= 30

    pdf.setFont("Helvetica", 10)

    for test in test_results:

        line = (
            f"{test.get('test_name', 'Unknown')} - "
            f"{test.get('result', 'Unknown')}"
        )

        pdf.drawString(50, y, line)
        y -= 25

        if y < 60:
            pdf.showPage()
            y = height - 50
            pdf.setFont("Helvetica", 10)

    pdf.save()

    print("PDF Report Generated Successfully!")
    print("Saved at:", file_name)


if __name__ == "__main__":

    sample_results = [
        {"test_name": "Valid GET Request", "result": "PASS"},
        {"test_name": "Invalid GET Request", "result": "FAIL"},
        {"test_name": "Server Timeout", "result": "ERROR"}
    ]

    generate_report(sample_results)


