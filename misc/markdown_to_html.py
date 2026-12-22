import markdown
import subprocess
import sys
from pathlib import Path


def convert_readme():
    # First rename the file to .md since it's actually markdown

    md_file = Path("README.md")
    
    # Read markdown content
    with open("README.md", 'r', encoding='utf-8') as f:
        md_content = f.read()
    
    # Convert to HTML
    html = markdown.markdown(
        md_content, 
        extensions=['extra', 'codehilite', 'toc']
    )
    
    # Add styling
    styled_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <style>
            @page {{
                margin: 0.75in;
                size: letter;
                @bottom-right {{
                    content: counter(page);
                }}
            }}
            body {{
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', sans-serif;
                line-height: 1.6;
                color: #24292e;
                max-width: none;
            }}
            h1 {{
                color: #0366d6;
                border-bottom: 3px solid #0366d6;
                padding-bottom: 8px;
                font-size: 32px;
                margin-bottom: 20px;
            }}
            h2 {{
                color: #d73a49;
                margin-top: 32px;
                margin-bottom: 16px;
                font-size: 24px;
                font-weight: 600;
            }}
            h3 {{
                color: #28a745;
                font-size: 20px;
                margin-top: 24px;
                margin-bottom: 12px;
            }}
            code {{
                background-color: rgba(27,31,35,0.05);
                padding: 3px 6px;
                border-radius: 3px;
                font-family: 'SFMono-Regular', 'Consolas', 'Liberation Mono', 'Menlo', monospace;
                font-size: 85%;
                color: #e36209;
            }}
            pre {{
                background-color: #f6f8fa;
                border-radius: 6px;
                padding: 16px;
                overflow: auto;
                font-family: 'SFMono-Regular', 'Consolas', 'Liberation Mono', 'Menlo', monospace;
                font-size: 85%;
                line-height: 1.45;
                border: 1px solid #e1e4e8;
            }}
            ul, ol {{
                padding-left: 30px;
            }}
            li {{
                margin-bottom: 4px;
            }}
            strong {{
                color: #24292e;
                font-weight: 600;
            }}
            a {{
                color: #0366d6;
                text-decoration: none;
            }}
            a:hover {{
                text-decoration: underline;
            }}
            blockquote {{
                padding: 0 1em;
                color: #6a737d;
                border-left: 0.25em solid #dfe2e5;
                margin: 0;
            }}
            table {{
                border-collapse: collapse;
                width: 100%;
            }}
            th, td {{
                border: 1px solid #dfe2e5;
                padding: 6px 13px;
                text-align: left;
            }}
            th {{
                background-color: #f6f8fa;
                font-weight: 600;
            }}
        </style>
    </head>
    <body>
        {html}
    </body>
    </html>
    """
    
    # Convert to PDF
    pdf_file = "DaVinci_Resolve_Framework_Documentation.pdf"
    weasyprint.HTML(string=styled_html).write_pdf(pdf_file)
    print(f"✅ Successfully created: {pdf_file}")

if __name__ == "__main__":
    convert_readme()