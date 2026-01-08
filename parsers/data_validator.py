"""
Data validation component for CAMS B30 analytics.

This module provides comprehensive data validation with completeness checking,
data quality assessment, and validation flag generation.
"""

import logging
from typing import Dict, Any, List, Tuple, Optional
from models.data_models import GeographicData, GenderData, SIPData
from utils.logging_setup import get_logger


class CAMSB30DataValidator:
    """
    Data validator implementation for CAMS B30 data.
    
    Provides comprehensive validation with completeness checking,
    data quality assessment, and detailed validation reporting.
    """
    
    def __init__(self, config: Dict[str, Any] = None):
        """
        Initialize the data validator.
        
        Args:
            config: Validator configuration dictionary
        """
        self.logger = get_logger(__name__)
        self.config = config or {}
        
        # Get validation thresholds from config
        analysis_params = self.config.get('analysis_parameters', {})
        self.minimum_data_threshold = analysis_params.get('minimum_data_threshold', 0.7)
        
        # Define required fields for each data category
        self.required_fields = {
            'geographic_data': [
                't30_aaum', 'b30_aaum', 't30_gross_sales', 'b30_gross_sales',
                't30_net_sales', 'b30_net_sales', 't30_investor_base', 'b30_investor_base'
            ],
            'gender_data': [
                'male_aaum_t30', 'female_aaum_t30', 'male_aaum_b30', 'female_aaum_b30',
                'male_investor_base_t30', 'female_investor_base_t30',
                'male_investor_base_b30', 'female_investor_base_b30'
            ],
            'sip_data': [
                'new_registrations_t30', 'new_registrations_b30',
                'sip_inflows_t30', 'sip_inflows_b30'
            ]
        }
        
        # Define critical fields that must be present
        self.critical_fields = {
            'geographic_data': ['t30_aaum', 'b30_aaum'],
            'gender_data': ['male_aaum_t30', 'female_aaum_t30'],
            'sip_data': ['new_registrations_t30', 'new_registrations_b30']
        }
        
        self.logger.info("Data validator initialized")
    
    def validate_data(self, raw_data: Dict[str, Any]) -> Tuple[Dict[str, Any], List[str]]:
        """
        Validate extracted data and flag missing segments.
        
        Args:
            raw_data: Raw extracted data dictionary
            
        Returns:
            Tuple of (validated_data, validation_flags)
        """
        self.logger.info("Starting data validation")
        
        validation_flags = []
        validated_data = {}
        
        # Validate each data category
        for category in ['geographic_data', 'gender_data', 'sip_data']:
            if category in raw_data:
                validated_category, category_flags = self._validate_category(
                    raw_data[category], category
                )
                validated_data[category] = validated_category
                validation_flags.extend(category_flags)
            else:
                validation_flags.append(f"Missing entire {category} section")
                validated_data[category] = {}
        
        # Validate metadata if present
        if 'metadata' in raw_data:
            validated_data['metadata'] = raw_data['metadata']
            metadata_flags = self._validate_metadata(raw_data['metadata'])
            validation_flags.extend(metadata_flags)
        else:
            validation_flags.append("Missing metadata section")
        
        # Preserve raw text for debugging
        if 'raw_text' in raw_data:
            validated_data['raw_text'] = raw_data['raw_text']
        
        # Overall data quality assessment
        quality_flags = self._assess_data_quality(validated_data)
        validation_flags.extend(quality_flags)
        
        # Add validation summary
        validated_data['validation_summary'] = self._create_validation_summary(
            validated_data, validation_flags
        )
        
        self.logger.info(f"Data validation completed with {len(validation_flags)} flags")
        return validated_data, validation_flags
    
    def _validate_category(self, category_data: Dict[str, Any], 
                          category_name: str) -> Tuple[Dict[str, Any], List[str]]:
        """
        Validate a specific data category.
        
        Args:
            category_data: Data for the category
            category_name: Name of the category
            
        Returns:
            Tuple of (validated_data, validation_flags)
        """
        flags = []
        validated = {}
        
        required_fields = self.required_fields.get(category_name, [])
        critical_fields = self.critical_fields.get(category_name, [])
        
        # Check for missing fields
        missing_fields = []
        missing_critical = []
        
        for field in required_fields:
            if field not in category_data or category_data[field] is None:
                missing_fields.append(field)
                if field in critical_fields:
                    missing_critical.append(field)
            else:
                # Validate numeric values
                value = category_data[field]
                validated_value, value_flags = self._validate_numeric_value(value, field)
                validated[field] = validated_value
                flags.extend(value_flags)
        
        # Report missing fields
        if missing_fields:
            flags.append(f"{category_name}: Missing fields - {', '.join(missing_fields)}")
        
        if missing_critical:
            flags.append(f"{category_name}: Missing critical fields - {', '.join(missing_critical)}")
        
        # Check data completeness percentage
        completeness = (len(required_fields) - len(missing_fields)) / len(required_fields)
        if completeness < self.minimum_data_threshold:
            flags.append(
                f"{category_name}: Data completeness {completeness:.1%} below threshold "
                f"{self.minimum_data_threshold:.1%}"
            )
        
        # Add any additional fields that weren't in required list
        for field, value in category_data.items():
            if field not in required_fields and value is not None:
                validated_value, value_flags = self._validate_numeric_value(value, field)
                validated[field] = validated_value
                flags.extend(value_flags)
        
        return validated, flags
    
    def _validate_numeric_value(self, value: Any, field_name: str) -> Tuple[Optional[float], List[str]]:
        """
        Validate a numeric value.
        
        Args:
            value: Value to validate
            field_name: Name of the field
            
        Returns:
            Tuple of (validated_value, validation_flags)
        """
        flags = []
        
        if value is None:
            return None, []
        
        try:
            # Convert to float
            numeric_value = float(value)
            
            # Check for negative values where they shouldn't be
            if numeric_value < 0:
                flags.append(f"{field_name}: Negative value {numeric_value} may be invalid")
            
            # Check for unreasonably large values (basic sanity check)
            if numeric_value > 1e12:  # 1 trillion
                flags.append(f"{field_name}: Very large value {numeric_value} may be invalid")
            
            # Check for zero values in key metrics
            if numeric_value == 0 and any(keyword in field_name.lower() 
                                        for keyword in ['aaum', 'sales', 'inflow']):
                flags.append(f"{field_name}: Zero value may indicate missing data")
            
            return numeric_value, flags
            
        except (ValueError, TypeError):
            flags.append(f"{field_name}: Invalid numeric value '{value}'")
            return None, flags
    
    def _validate_metadata(self, metadata: Any) -> List[str]:
        """
        Validate metadata information.
        
        Args:
            metadata: Metadata object or dictionary
            
        Returns:
            List of validation flags
        """
        flags = []
        
        if not metadata:
            return ["Metadata is empty"]
        
        # Check if metadata has required attributes
        required_attrs = ['report_title', 'publication_date', 'data_completeness']
        
        for attr in required_attrs:
            if not hasattr(metadata, attr) and attr not in metadata:
                flags.append(f"Metadata missing {attr}")
        
        # Validate publication date format
        if hasattr(metadata, 'publication_date'):
            pub_date = metadata.publication_date
        elif 'publication_date' in metadata:
            pub_date = metadata['publication_date']
        else:
            pub_date = None
        
        if pub_date and pub_date == "Not available in report":
            flags.append("Publication date not found in report")
        
        return flags
    
    def _assess_data_quality(self, validated_data: Dict[str, Any]) -> List[str]:
        """
        Assess overall data quality.
        
        Args:
            validated_data: Validated data dictionary
            
        Returns:
            List of quality assessment flags
        """
        flags = []
        
        # Check for data consistency
        geographic_data = validated_data.get('geographic_data', {})
        
        # Check T30 vs B30 consistency
        t30_aaum = geographic_data.get('t30_aaum')
        b30_aaum = geographic_data.get('b30_aaum')
        
        if t30_aaum and b30_aaum:
            if b30_aaum > t30_aaum:
                flags.append("Data quality: B30 AAUM higher than T30 AAUM - unusual pattern")
        
        # Check for data relationships
        gender_data = validated_data.get('gender_data', {})
        male_t30 = gender_data.get('male_aaum_t30')
        female_t30 = gender_data.get('female_aaum_t30')
        
        if male_t30 and female_t30 and t30_aaum:
            total_gender = male_t30 + female_t30
            if abs(total_gender - t30_aaum) / t30_aaum > 0.1:  # 10% tolerance
                flags.append("Data quality: Gender breakdown doesn't match total T30 AAUM")
        
        # Check SIP data consistency
        sip_data = validated_data.get('sip_data', {})
        sip_t30 = sip_data.get('new_registrations_t30')
        sip_b30 = sip_data.get('new_registrations_b30')
        
        if sip_t30 and sip_b30:
            if sip_b30 > sip_t30 * 2:  # B30 registrations more than 2x T30
                flags.append("Data quality: B30 SIP registrations unusually high compared to T30")
        
        return flags
    
    def _create_validation_summary(self, validated_data: Dict[str, Any], 
                                 validation_flags: List[str]) -> Dict[str, Any]:
        """
        Create validation summary.
        
        Args:
            validated_data: Validated data
            validation_flags: All validation flags
            
        Returns:
            Validation summary dictionary
        """
        summary = {
            'total_flags': len(validation_flags),
            'critical_issues': 0,
            'warnings': 0,
            'data_completeness': {},
            'validation_status': 'passed'
        }
        
        # Categorize flags
        for flag in validation_flags:
            if any(keyword in flag.lower() for keyword in ['critical', 'missing critical', 'invalid']):
                summary['critical_issues'] += 1
            else:
                summary['warnings'] += 1
        
        # Calculate completeness for each category
        for category in ['geographic_data', 'gender_data', 'sip_data']:
            if category in validated_data:
                category_data = validated_data[category]
                required_fields = self.required_fields.get(category, [])
                
                if required_fields:
                    present_fields = sum(1 for field in required_fields 
                                       if field in category_data and category_data[field] is not None)
                    completeness = present_fields / len(required_fields)
                    summary['data_completeness'][category] = completeness
        
        # Determine overall validation status
        if summary['critical_issues'] > 0:
            summary['validation_status'] = 'failed'
        elif summary['warnings'] > 5:  # Arbitrary threshold
            summary['validation_status'] = 'warning'
        
        return summary
    
    def get_data_quality_score(self, validated_data: Dict[str, Any], 
                              validation_flags: List[str]) -> float:
        """
        Calculate overall data quality score.
        
        Args:
            validated_data: Validated data
            validation_flags: Validation flags
            
        Returns:
            Quality score between 0.0 and 1.0
        """
        base_score = 1.0
        
        # Deduct for missing data
        for category in ['geographic_data', 'gender_data', 'sip_data']:
            if category in validated_data:
                category_data = validated_data[category]
                required_fields = self.required_fields.get(category, [])
                
                if required_fields:
                    missing_count = sum(1 for field in required_fields 
                                      if field not in category_data or category_data[field] is None)
                    missing_ratio = missing_count / len(required_fields)
                    base_score -= missing_ratio * 0.2  # Max 20% deduction per category
        
        # Deduct for validation issues
        critical_issues = sum(1 for flag in validation_flags 
                            if any(keyword in flag.lower() 
                                 for keyword in ['critical', 'invalid', 'missing critical']))
        warnings = len(validation_flags) - critical_issues
        
        base_score -= critical_issues * 0.1  # 10% per critical issue
        base_score -= warnings * 0.02       # 2% per warning
        
        return max(0.0, min(1.0, base_score))  # Clamp between 0 and 1