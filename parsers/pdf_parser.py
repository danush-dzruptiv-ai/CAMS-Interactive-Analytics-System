"""
PDF Parser implementation for CAMS B30 reports.

This module provides robust PDF parsing capabilities with fallback methods
and comprehensive data extraction for geographic, gender, and SIP data.
"""

import re
import logging
from typing import Dict, Any, List, Optional, Tuple
from pathlib import Path

try:
    import pdfplumber
    PDFPLUMBER_AVAILABLE = True
except ImportError:
    PDFPLUMBER_AVAILABLE = False

try:
    import PyPDF2
    PYPDF2_AVAILABLE = True
except ImportError:
    PYPDF2_AVAILABLE = False

from models.data_models import ReportMetadata
from utils.logging_setup import get_logger


class CAMSB30PDFParser:
    """
    PDF parser implementation for CAMS B30 reports.
    
    Supports multiple extraction methods with fallback capabilities
    and comprehensive data validation.
    """
    
    def __init__(self, config: Dict[str, Any] = None):
        """
        Initialize the PDF parser.
        
        Args:
            config: Parser configuration dictionary
        """
        self.logger = get_logger(__name__)
        self.config = config or {}
        
        # Get parsing settings from config
        parsing_settings = self.config.get('parsing_settings', {})
        self.primary_method = parsing_settings.get('pdf_extraction_method', 'pdfplumber')
        self.fallback_method = parsing_settings.get('fallback_method', 'PyPDF2')
        self.retry_attempts = parsing_settings.get('retry_attempts', 3)
        self.timeout_seconds = parsing_settings.get('timeout_seconds', 30)
        
        # Text cleaning settings
        text_cleaning = parsing_settings.get('text_cleaning', {})
        self.remove_extra_whitespace = text_cleaning.get('remove_extra_whitespace', True)
        self.normalize_currency = text_cleaning.get('normalize_currency', True)
        self.standardize_numbers = text_cleaning.get('standardize_numbers', True)
        
        # Data extraction patterns
        self._init_extraction_patterns()
        
        self.logger.info(f"PDF Parser initialized with primary method: {self.primary_method}")
    
    def _init_extraction_patterns(self):
        """Initialize regex patterns for data extraction."""
        # Geographic patterns
        self.geographic_patterns = {
            't30_aaum': [
                r'T30.*?AAUM.*?(\d+(?:,\d+)*(?:\.\d+)?)',
                r'Top\s*30.*?Assets.*?(\d+(?:,\d+)*(?:\.\d+)?)',
                r'T-30.*?AUM.*?(\d+(?:,\d+)*(?:\.\d+)?)'
            ],
            'b30_aaum': [
                r'B30.*?AAUM.*?(\d+(?:,\d+)*(?:\.\d+)?)',
                r'Beyond.*?30.*?Assets.*?(\d+(?:,\d+)*(?:\.\d+)?)',
                r'B-30.*?AUM.*?(\d+(?:,\d+)*(?:\.\d+)?)'
            ],
            't10_aaum': [
                r'T10.*?AAUM.*?(\d+(?:,\d+)*(?:\.\d+)?)',
                r'Top\s*10.*?Assets.*?(\d+(?:,\d+)*(?:\.\d+)?)'
            ],
            'n100_aaum': [
                r'N100.*?AAUM.*?(\d+(?:,\d+)*(?:\.\d+)?)',
                r'Next\s*100.*?Assets.*?(\d+(?:,\d+)*(?:\.\d+)?)'
            ]
        }
        
        # Gender patterns
        self.gender_patterns = {
            'male_aaum': [
                r'Male.*?AAUM.*?(\d+(?:,\d+)*(?:\.\d+)?)',
                r'Men.*?Assets.*?(\d+(?:,\d+)*(?:\.\d+)?)'
            ],
            'female_aaum': [
                r'Female.*?AAUM.*?(\d+(?:,\d+)*(?:\.\d+)?)',
                r'Women.*?Assets.*?(\d+(?:,\d+)*(?:\.\d+)?)'
            ]
        }
        
        # SIP patterns
        self.sip_patterns = {
            'new_registrations': [
                r'New.*?SIP.*?Registration.*?(\d+(?:,\d+)*)',
                r'SIP.*?New.*?(\d+(?:,\d+)*)',
                r'Fresh.*?SIP.*?(\d+(?:,\d+)*)'
            ],
            'sip_inflows': [
                r'SIP.*?Inflow.*?(\d+(?:,\d+)*(?:\.\d+)?)',
                r'SIP.*?Collection.*?(\d+(?:,\d+)*(?:\.\d+)?)'
            ]
        }
        
        # Metadata patterns
        self.metadata_patterns = {
            'publication_date': [
                r'Date.*?(\d{1,2}[-/]\d{1,2}[-/]\d{4})',
                r'Published.*?(\d{1,2}[-/]\d{1,2}[-/]\d{4})',
                r'(\d{4}[-/]\d{1,2}[-/]\d{1,2})'
            ],
            'report_title': [
                r'(CAMS.*?B30.*?Report)',
                r'(B30.*?Location.*?Performance)',
                r'(Beyond.*?30.*?Cities)'
            ]
        }
    
    def extract_data(self, pdf_path: str) -> Dict[str, Any]:
        """
        Extract structured data from CAMS B30 PDF report.
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            Dictionary containing extracted data
            
        Raises:
            FileNotFoundError: If PDF file doesn't exist
            ValueError: If PDF processing fails
        """
        self.logger.info(f"Starting PDF extraction from: {pdf_path}")
        
        # Validate file exists
        if not Path(pdf_path).exists():
            raise FileNotFoundError(f"PDF file not found: {pdf_path}")
        
        # Try extraction with retry logic
        for attempt in range(self.retry_attempts):
            try:
                self.logger.info(f"Extraction attempt {attempt + 1}/{self.retry_attempts}")
                
                # Extract text using primary method
                text_content = self._extract_text_content(pdf_path, self.primary_method)
                
                if not text_content:
                    self.logger.warning(f"Primary method {self.primary_method} failed, trying fallback")
                    text_content = self._extract_text_content(pdf_path, self.fallback_method)
                
                if not text_content:
                    raise ValueError("Failed to extract text content from PDF")
                
                # Clean and process text
                cleaned_text = self._clean_text(text_content)
                
                # Extract structured data
                extracted_data = self._extract_structured_data(cleaned_text)
                
                # Extract metadata
                metadata = self._extract_metadata(cleaned_text, pdf_path)
                extracted_data['metadata'] = metadata
                
                self.logger.info("PDF extraction completed successfully")
                return extracted_data
                
            except Exception as e:
                self.logger.warning(f"Extraction attempt {attempt + 1} failed: {str(e)}")
                if attempt == self.retry_attempts - 1:
                    raise ValueError(f"PDF extraction failed after {self.retry_attempts} attempts: {str(e)}")
        
        raise ValueError("PDF extraction failed")
    
    def _extract_text_content(self, pdf_path: str, method: str) -> str:
        """
        Extract text content using specified method.
        
        Args:
            pdf_path: Path to PDF file
            method: Extraction method ('pdfplumber' or 'PyPDF2')
            
        Returns:
            Extracted text content
        """
        if method == 'pdfplumber' and PDFPLUMBER_AVAILABLE:
            return self._extract_with_pdfplumber(pdf_path)
        elif method == 'PyPDF2' and PYPDF2_AVAILABLE:
            return self._extract_with_pypdf2(pdf_path)
        else:
            self.logger.error(f"Method {method} not available or not supported")
            return ""
    
    def _extract_with_pdfplumber(self, pdf_path: str) -> str:
        """Extract text using pdfplumber."""
        try:
            text_content = []
            with pdfplumber.open(pdf_path) as pdf:
                for page_num, page in enumerate(pdf.pages):
                    try:
                        text = page.extract_text()
                        if text:
                            text_content.append(text)
                            self.logger.debug(f"Extracted text from page {page_num + 1}")
                    except Exception as e:
                        self.logger.warning(f"Failed to extract page {page_num + 1}: {str(e)}")
                        continue
            
            return '\n'.join(text_content)
            
        except Exception as e:
            self.logger.error(f"pdfplumber extraction failed: {str(e)}")
            return ""
    
    def _extract_with_pypdf2(self, pdf_path: str) -> str:
        """Extract text using PyPDF2."""
        try:
            text_content = []
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                
                for page_num, page in enumerate(pdf_reader.pages):
                    try:
                        text = page.extract_text()
                        if text:
                            text_content.append(text)
                            self.logger.debug(f"Extracted text from page {page_num + 1}")
                    except Exception as e:
                        self.logger.warning(f"Failed to extract page {page_num + 1}: {str(e)}")
                        continue
            
            return '\n'.join(text_content)
            
        except Exception as e:
            self.logger.error(f"PyPDF2 extraction failed: {str(e)}")
            return ""
    
    def _clean_text(self, text: str) -> str:
        """
        Clean and normalize extracted text.
        
        Args:
            text: Raw extracted text
            
        Returns:
            Cleaned text
        """
        if not text:
            return ""
        
        cleaned = text
        
        if self.remove_extra_whitespace:
            # Remove extra whitespace and normalize line breaks
            cleaned = re.sub(r'\s+', ' ', cleaned)
            cleaned = re.sub(r'\n\s*\n', '\n', cleaned)
        
        if self.normalize_currency:
            # Normalize currency symbols and formats
            cleaned = re.sub(r'₹\s*', '₹', cleaned)
            cleaned = re.sub(r'Rs\.?\s*', '₹', cleaned)
            cleaned = re.sub(r'INR\s*', '₹', cleaned)
        
        if self.standardize_numbers:
            # Standardize number formats
            cleaned = re.sub(r'(\d+),(\d+)', r'\1\2', cleaned)  # Remove commas in numbers
            cleaned = re.sub(r'(\d+)\s+crore', r'\1 crore', cleaned)
            cleaned = re.sub(r'(\d+)\s+lakh', r'\1 lakh', cleaned)
        
        return cleaned.strip()
    
    def _extract_structured_data(self, text: str) -> Dict[str, Any]:
        """
        Extract structured data from cleaned text.
        
        Args:
            text: Cleaned text content
            
        Returns:
            Dictionary with extracted data
        """
        extracted_data = {
            'geographic_data': self._extract_geographic_data(text),
            'gender_data': self._extract_gender_data(text),
            'sip_data': self._extract_sip_data(text),
            'raw_text': text[:1000] + "..." if len(text) > 1000 else text  # Store sample for debugging
        }
        
        return extracted_data
    
    def _extract_geographic_data(self, text: str) -> Dict[str, Optional[float]]:
        """Extract geographic segmentation data."""
        geographic_data = {}
        
        for field, patterns in self.geographic_patterns.items():
            value = self._extract_numeric_value(text, patterns)
            geographic_data[field] = value
            if value:
                self.logger.debug(f"Extracted {field}: {value}")
        
        return geographic_data
    
    def _extract_gender_data(self, text: str) -> Dict[str, Optional[float]]:
        """Extract gender-wise data."""
        gender_data = {}
        
        for field, patterns in self.gender_patterns.items():
            value = self._extract_numeric_value(text, patterns)
            gender_data[field] = value
            if value:
                self.logger.debug(f"Extracted {field}: {value}")
        
        return gender_data
    
    def _extract_sip_data(self, text: str) -> Dict[str, Optional[float]]:
        """Extract SIP behavior data."""
        sip_data = {}
        
        for field, patterns in self.sip_patterns.items():
            value = self._extract_numeric_value(text, patterns)
            sip_data[field] = value
            if value:
                self.logger.debug(f"Extracted {field}: {value}")
        
        return sip_data
    
    def _extract_numeric_value(self, text: str, patterns: List[str]) -> Optional[float]:
        """
        Extract numeric value using multiple patterns.
        
        Args:
            text: Text to search in
            patterns: List of regex patterns to try
            
        Returns:
            Extracted numeric value or None
        """
        for pattern in patterns:
            try:
                matches = re.finditer(pattern, text, re.IGNORECASE | re.DOTALL)
                for match in matches:
                    value_str = match.group(1)
                    # Clean and convert to float
                    cleaned_value = re.sub(r'[,\s]', '', value_str)
                    return float(cleaned_value)
            except (ValueError, AttributeError, IndexError):
                continue
        
        return None
    
    def _extract_metadata(self, text: str, pdf_path: str) -> ReportMetadata:
        """
        Extract report metadata.
        
        Args:
            text: Cleaned text content
            pdf_path: Path to PDF file
            
        Returns:
            ReportMetadata object
        """
        # Extract publication date
        publication_date = "Not available in report"
        for pattern in self.metadata_patterns['publication_date']:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                publication_date = match.group(1)
                break
        
        # Extract report title
        report_title = "CAMS B30 Report"
        for pattern in self.metadata_patterns['report_title']:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                report_title = match.group(1)
                break
        
        # Determine data completeness
        data_completeness = {
            'geographic': any(self._extract_geographic_data(text).values()),
            'gender': any(self._extract_gender_data(text).values()),
            'sip': any(self._extract_sip_data(text).values())
        }
        
        return ReportMetadata(
            report_title=report_title,
            publication_date=publication_date,
            reporting_frequency="Monthly",  # Default assumption
            report_scope="B30 Locations Performance and Potential",
            data_completeness=data_completeness
        )
    
    def get_extraction_summary(self, extracted_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Get summary of extraction results.
        
        Args:
            extracted_data: Extracted data dictionary
            
        Returns:
            Summary dictionary
        """
        summary = {
            'total_fields_extracted': 0,
            'geographic_fields': 0,
            'gender_fields': 0,
            'sip_fields': 0,
            'data_completeness': {}
        }
        
        # Count extracted fields
        for category in ['geographic_data', 'gender_data', 'sip_data']:
            if category in extracted_data:
                category_data = extracted_data[category]
                non_null_count = sum(1 for v in category_data.values() if v is not None)
                
                if category == 'geographic_data':
                    summary['geographic_fields'] = non_null_count
                elif category == 'gender_data':
                    summary['gender_fields'] = non_null_count
                elif category == 'sip_data':
                    summary['sip_fields'] = non_null_count
                
                summary['total_fields_extracted'] += non_null_count
        
        # Data completeness
        if 'metadata' in extracted_data:
            summary['data_completeness'] = extracted_data['metadata'].data_completeness
        
        return summary