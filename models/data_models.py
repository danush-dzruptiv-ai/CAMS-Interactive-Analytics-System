"""
Core data models for the CAMS B30 Analytics System.

These models define the structure for geographic, gender, SIP data,
business insights, and report metadata.
"""

from dataclasses import dataclass
from typing import Optional, List, Dict, Any


@dataclass
class GeographicData:
    """Geographic segmentation data model."""
    t30_aaum: Optional[float] = None
    b30_aaum: Optional[float] = None
    t10_aaum: Optional[float] = None
    n100_aaum: Optional[float] = None
    t30_gross_sales: Optional[float] = None
    b30_gross_sales: Optional[float] = None
    t30_net_sales: Optional[float] = None
    b30_net_sales: Optional[float] = None
    t30_investor_base: Optional[int] = None
    b30_investor_base: Optional[int] = None


@dataclass
class GenderData:
    """Gender-wise investment data model."""
    male_aaum_t30: Optional[float] = None
    female_aaum_t30: Optional[float] = None
    male_aaum_b30: Optional[float] = None
    female_aaum_b30: Optional[float] = None
    male_gross_sales_t30: Optional[float] = None
    female_gross_sales_t30: Optional[float] = None
    male_gross_sales_b30: Optional[float] = None
    female_gross_sales_b30: Optional[float] = None
    male_investor_base_t30: Optional[int] = None
    female_investor_base_t30: Optional[int] = None
    male_investor_base_b30: Optional[int] = None
    female_investor_base_b30: Optional[int] = None


@dataclass
class SIPData:
    """SIP behavior and registration data model."""
    new_registrations_t30: Optional[int] = None
    new_registrations_b30: Optional[int] = None
    sip_inflows_t30: Optional[float] = None
    sip_inflows_b30: Optional[float] = None
    sip_contribution_t30: Optional[float] = None
    sip_contribution_b30: Optional[float] = None


@dataclass
class BusinessInsight:
    """Business insight with recommendations model."""
    title: str
    data_evidence: List[str]
    business_interpretation: str
    action_recommendation: str
    category: str  # 'distribution', 'gender', 'sip', 'risk'
    confidence_level: str  # 'high', 'medium', 'low'
    
    def __post_init__(self):
        """Validate category and confidence level values."""
        valid_categories = {'distribution', 'gender', 'sip', 'risk'}
        valid_confidence = {'high', 'medium', 'low'}
        
        if self.category not in valid_categories:
            raise ValueError(f"Invalid category: {self.category}. Must be one of {valid_categories}")
        
        if self.confidence_level not in valid_confidence:
            raise ValueError(f"Invalid confidence level: {self.confidence_level}. Must be one of {valid_confidence}")


@dataclass
class ReportMetadata:
    """CAMS B30 report metadata model."""
    report_title: str
    publication_date: str
    reporting_frequency: str
    report_scope: str
    data_completeness: Dict[str, bool]


@dataclass
class AnalysisResults:
    """Container for all analysis results."""
    geographic_analysis: Dict[str, Any]
    gender_analysis: Dict[str, Any]
    sip_analysis: Dict[str, Any]
    metadata: ReportMetadata
    raw_data: Dict[str, Any]
    validation_flags: List[str]