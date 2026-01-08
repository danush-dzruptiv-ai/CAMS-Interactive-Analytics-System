# CAMS AI Interactive Analytics System

An AI-driven interactive PDF analysis system for CAMS B30 reports. The system provides intelligent document understanding and reasoning through natural language questions, with professional Excel export capabilities.

## Features

- **AI Document Understanding**: Intelligent analysis of PDF content with reasoning capabilities
- **Interactive Q&A Mode**: Ask natural language questions about CAMS data
- **Professional Excel Export**: Generate formatted Excel reports with confirmed insights
- **Session Management**: Each session creates separate Excel files with unique naming
- **PDF Source Management**: Explicit PDF selection and switching
- **Grounded Responses**: Answers based only on document content with confidence scoring
- **Graceful Refusal**: Intelligent refusal with helpful alternatives for unanswerable questions

## Installation

### Prerequisites

- Python 3.8 or higher
- pip package manager

### Install Dependencies

```bash
git clone <repository-url>
cd cams-b30-analytics
pip install -r requirements.txt
```

### Required Dependencies

- `pandas` - Data manipulation and Excel export
- `openpyxl` - Excel file formatting and styling
- `pdfplumber` - PDF text extraction (primary method)
- `PyPDF2` - PDF text extraction (fallback method)

## Quick Start

### Interactive Mode

```bash
# Start AI interactive analysis mode
python interactive.py
```

### Complete Workflow Example

```bash
$ python interactive.py
============================================================
CAMS Analytics Interactive Mode
============================================================
✓ Session ID: 20260107_033337
✓ Active PDF: B30_Locations_-_The_Performance_and_Potential.pdf
✓ Available PDFs: 1

Commands:
  /list_pdfs          - Show available PDF files
  /use_pdf <file>     - Switch active PDF
  /current_pdf        - Show current active PDF
  /show_confirmed     - Show confirmed insights
  /go                 - Generate Excel file for this session
  /debug_data         - Show extracted data from active PDF
  /help               - Show this help
  /exit               - Exit interactive mode

Ready for questions...

> What is this report about?
Active Source: B30_Locations_-_The_Performance_and_Potential.pdf
Question: What is this report about?
Answer: This is a comprehensive analytical report by CAMS examining the performance and growth potential of B30 cities...

Supporting Evidence:
- Report Type: Multi-year analytical study
- Focus: B30 cities performance vs T30
- Scope: Mutual fund industry growth patterns

Interpretation: CAMS is demonstrating how the mutual fund industry is expanding beyond traditional metro markets
Confidence: High

Save this insight for final export? (y/n): y
✓ Insight confirmed and saved (1 total)

> How do B30 cities compare to T30?
Active Source: B30_Locations_-_The_Performance_and_Potential.pdf
Question: How do B30 cities compare to T30?
Answer: The report demonstrates that B30 cities are emerging as significant growth drivers...

Save this insight for final export? (y/n): y
✓ Insight confirmed and saved (2 total)

> /go
✓ Professional Excel report generated successfully!
📊 File: output/CAMS_Session_20260107_033337.xlsx
📈 Insights exported: 2
🎯 Features: Professional formatting, auto-sized columns, branded headers
🔄 Session buffer cleared.
```

## Available Commands

### PDF Management
- `/list_pdfs` - Show available PDF files
- `/use_pdf <filename>` - Switch active PDF
- `/current_pdf` - Show current active PDF

### Analysis & Export Commands  
- `/show_confirmed` - Show confirmed insights ready for export
- `/go` - Generate professional Excel report with all confirmed insights
- `/debug_data` - Show extracted data from active PDF (debugging)

### System Commands
- `/help` - Show available commands
- `/exit` - Exit interactive mode

## Excel Export Features

The `/go` command generates professional Excel reports with:

### Professional Formatting
- **Branded Headers**: CAMS B30 Analytics title with corporate styling
- **Color Scheme**: Professional blue headers with white text
- **Auto-sized Columns**: Optimal column widths for readability
- **Wrapped Text**: Multi-line content properly formatted
- **Session Metadata**: Session ID, generation timestamp, insight count

### Report Structure
- **No.**: Sequential numbering
- **Date & Time**: When each insight was captured
- **Source Document**: PDF filename
- **Question Asked**: Original user question
- **AI Analysis**: Structured answer from document understanding
- **Key Insights**: Extracted metrics and evidence
- **Confidence Level**: High/Medium/Low confidence scoring
- **Source Reference**: Document section references

### File Management
- **Output Location**: All Excel files saved to `/output/` directory
- **Unique Naming**: `CAMS_Session_YYYYMMDD_HHMMSS.xlsx`
- **Session Isolation**: Each session creates separate Excel file
- **Buffer Clearing**: Confirmed insights cleared after export

## System Architecture

The system operates as an **AI-driven document analyst** with two main modes:

### Mode 1: Interactive Analysis
- Real-time Q&A with document understanding
- No file operations during analysis
- Insight confirmation and storage
- Session-based workflow

### Mode 2: Excel Export
- Professional report generation on `/go` command
- Formatted Excel output with corporate styling
- Session isolation and unique file naming
- Automatic buffer clearing after export

### Document Understanding Pipeline
1. **PDF Loading**: Automatic discovery and parsing of CAMS reports
2. **Data Extraction**: Structured data extraction with validation
3. **AI Analysis**: Document comprehension and reasoning
4. **Question Processing**: Answerability checking and intelligent responses
5. **Insight Confirmation**: User-controlled insight selection
6. **Excel Generation**: Professional report formatting and export

### Intelligent Q&A Features
- Analyzes question answerability before responding
- Provides grounded answers from document understanding
- Refuses unanswerable questions with helpful alternatives
- Maintains confidence scoring for all responses
- Never hallucinates or uses external knowledge

### Response Format

Every answer includes:
1. Active Source PDF
2. Question
3. Direct Answer (from understanding, not text copying)
4. Supporting Evidence
5. Business Interpretation
6. Confidence Level (High/Medium/Low)

## PDF Selection Rules

1. **Default**: First available PDF at startup
2. **Explicit Switching**: Use `/use_pdf` command only
3. **No Auto-Switching**: System never changes PDFs automatically
4. **Missing Data Response**: Intelligent refusal with alternatives

## Recent Updates

### v2.0 - AI Interactive Mode with Excel Export
- ✅ **Fixed Excel Export**: Resolved timestamp parsing issues
- ✅ **Professional Formatting**: Corporate-style Excel reports with branding
- ✅ **Session Management**: Unique file naming and session isolation
- ✅ **AI Document Understanding**: Replaced text retrieval with intelligent analysis
- ✅ **Graceful Refusal**: Smart handling of unanswerable questions
- ✅ **Flattened Architecture**: Simplified directory structure
- ✅ **Enhanced Error Handling**: Robust timestamp parsing with fallbacks

### Key Improvements
- **Excel Export Command**: Use `/go` to generate professional reports
- **Timestamp Fix**: Handles ISO format timestamps correctly
- **Output Directory**: All Excel files saved to `/output/` folder
- **Session Isolation**: Each conversation creates separate Excel file
- **Professional Styling**: Branded headers, auto-sizing, and corporate colors

## Troubleshooting

### Common Issues

**Excel Export Fails**
```bash
# Ensure required dependencies are installed
pip install pandas openpyxl
```

**PDF Not Loading**
```bash
# Check PDF file exists in current directory
/list_pdfs
/use_pdf <filename>
```

**No Insights to Export**
```bash
# Ask questions and confirm insights before export
> What is this report about?
Save this insight for final export? (y/n): y
> /go
```

### Running the System

```bash
# Interactive mode with AI analysis and Excel export
python interactive.py
```

## Development

### Running the System

```bash
# Interactive mode with AI analysis and Excel export
python interactive.py
```

### Project Structure

```
cams-b30-analytics/
├── interactive.py              # Main interactive system
├── parsers/
│   ├── pdf_parser.py          # PDF text extraction
│   └── data_validator.py      # Data validation and quality checks
├── config/
│   ├── settings.py            # Configuration management
│   └── default_config.json    # Default system settings
├── models/
│   └── data_models.py         # Data structure definitions
├── utils/
│   └── logging_setup.py       # Logging configuration
├── output/                    # Generated Excel reports
├── requirements.txt           # Python dependencies
└── README.md                  # This file
```

### Code Quality

The system is designed for:
- **Minimalism**: Lean, focused codebase
- **AI-First**: Document understanding over text retrieval
- **Reliability**: Graceful handling of limitations
- **Professional Output**: Corporate-quality Excel reports
- **Session Management**: Clean workflow with proper isolation

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## Support

For support and questions:
- Create an issue in this repository
- Check the troubleshooting section above
- Review the system logs in `cams_interactive.log`

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.