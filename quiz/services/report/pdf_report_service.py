from io import BytesIO
from django.template.loader import render_to_string
from django.conf import settings

import pdfkit
from decouple import config



# Remove global path configuration because it breaks when imported


from django.conf import settings
import os

class PDFReportService:
    
    @staticmethod
    def generate(report_data):
        # Ensure date is string-formatted for the template
        completed_at_dt = report_data.get('completed_at')
        completed_at_str = completed_at_dt.strftime('%d %b %Y') if completed_at_dt else "N/A"

        # Construct absolute path for the logo
        # Try finding it in STATICFILES_DIRS first (dev), then STATIC_ROOT (prod)
        logo_path = os.path.join(settings.BASE_DIR, 'static', 'images', 'logo.png')
        if not os.path.exists(logo_path):
             logo_path = os.path.join(settings.STATIC_ROOT, 'images', 'logo.png')

        # Convert to file URI for safety with some wkhtmltopdf versions
        # Windows paths need forward slashes and a specific URI format
        logo_uri = f"file:///" + logo_path.replace('\\', '/') 

        html_string = render_to_string('reports/financial_report.html', {
            'report': report_data,
            'completed_at': completed_at_str,
            'logo_path': logo_uri,
        })
        # 2. Configure pdfkit to find wkhtmltopdf executable
        # Update this path if you installed it elsewhere
        path_wkhtmltopdf = settings.WKHTML_PATH
        config = pdfkit.configuration(wkhtmltopdf=path_wkhtmltopdf)

        # 3. PDF Options (Margins, Encoding, etc.)
        options = {
            'page-size': 'A4',
            'encoding': 'UTF-8',
            'enable-local-file-access': '',      # CRITICAL — allows local CSS/images
            'no-stop-slow-scripts': '',
            'javascript-delay': '500',           # wait for any JS to settle
            'disable-smart-shrinking': '',
            'zoom': '1.0',
            'margin-top': '10mm',
            'margin-right': '20mm',
            'margin-bottom': '20mm',
            'margin-left': '20mm',
            'print-media-type': '',              # use @media print styles
            'disable-external-links': '',
            'load-error-handling': 'ignore',     # ignore font/resource 404s
            'load-media-error-handling': 'ignore',
        }

        # 4. Generate PDF to bytes
        pdf_bytes = pdfkit.from_string(html_string, False, configuration=config, options=options)
        
        return BytesIO(pdf_bytes)