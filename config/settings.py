"""
Configuration management for the CAMS B30 Analytics System.

Handles loading and managing system configuration parameters,
analysis settings, output formatting options, and customizable templates.
"""

import json
import os
from typing import Dict, Any, List, Optional
from pathlib import Path
import logging

logger = logging.getLogger(__name__)


class ConfigurationManager:
    """Enhanced configuration manager with customization features."""
    
    def __init__(self, config_path: str = None):
        """
        Initialize configuration manager.
        
        Args:
            config_path: Optional path to configuration file
        """
        self.config_path = config_path or self._get_default_config_path()
        self.config = self.load_config()
        self.templates = self._load_insight_templates()
        self.client_profiles = self._load_client_profiles()
    
    def _get_default_config_path(self) -> str:
        """Get default configuration file path."""
        current_dir = os.path.dirname(os.path.abspath(__file__))
        return os.path.join(current_dir, 'default_config.json')
    
    def load_config(self, config_path: str = None) -> Dict[str, Any]:
        """
        Load system configuration from JSON file.
        
        Args:
            config_path: Optional path to configuration file
            
        Returns:
            Configuration dictionary
        """
        path = config_path or self.config_path
        
        try:
            with open(path, 'r', encoding='utf-8') as f:
                config = json.load(f)
            logger.info(f"Configuration loaded from: {path}")
            return config
        except FileNotFoundError:
            logger.warning(f"Configuration file not found: {path}. Using defaults.")
            return self._get_default_config()
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON in configuration file {path}: {e}")
    
    def _get_default_config(self) -> Dict[str, Any]:
        """Get default configuration settings."""
        return {
            "analysis_parameters": {
                "minimum_data_threshold": 0.7,
                "confidence_thresholds": {
                    "high": 0.9,
                    "medium": 0.7,
                    "low": 0.5
                },
                "geographic_segments": ["T30", "B30", "T10", "N100"],
                "gender_categories": ["male", "female"],
                "sip_metrics": ["registrations", "inflows", "contributions"],
                "pattern_recognition": {
                    "underserved_threshold": 0.3,
                    "high_discipline_threshold": 0.8,
                    "penetration_gap_threshold": 0.2
                },
                "graceful_degradation": {
                    "minimum_coverage": {
                        "geographic": 0.5,
                        "gender": 0.4,
                        "sip": 0.3
                    },
                    "alternative_methods_enabled": True
                }
            },
            "output_settings": {
                "excel_filename": "CAMS_B30_Actionable_Insights_{client_name}.xlsx",
                "sheet_names": {
                    "summary": "Report Summary",
                    "geography": "Geography Insights",
                    "gender": "Gender-wise Insights", 
                    "investor": "Investor Base Analysis",
                    "sip": "SIP & Discipline Insights",
                    "recommendations": "Key Actionable Recommendations"
                },
                "formatting": {
                    "header_style": {
                        "font_bold": True,
                        "bg_color": "#4472C4",
                        "font_color": "#FFFFFF",
                        "font_size": 12
                    },
                    "subheader_style": {
                        "font_bold": True,
                        "bg_color": "#D9E2F3",
                        "font_color": "#000000",
                        "font_size": 11
                    },
                    "data_style": {
                        "font_size": 10,
                        "alignment": "left",
                        "wrap_text": True
                    }
                },
                "column_widths": {
                    "default": 15,
                    "title": 25,
                    "evidence": 40,
                    "recommendation": 35
                }
            },
            "logging": {
                "level": "INFO",
                "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
                "file_path": "cams_b30_analytics.log",
                "max_file_size": "10MB",
                "backup_count": 5
            },
            "client_settings": {
                "client_name": "Nippon Mutual Fund",
                "report_type": "CAMS B30",
                "analysis_focus": ["geographic", "gender", "sip"],
                "custom_branding": {
                    "logo_path": None,
                    "color_scheme": "#4472C4",
                    "footer_text": "Generated by CAMS B30 Analytics System"
                }
            },
            "report_types": {
                "standard": {
                    "name": "Standard B30 Analysis",
                    "sections": ["geographic", "gender", "sip", "recommendations"],
                    "insight_categories": ["distribution", "gender", "sip", "risk"]
                },
                "geographic_focus": {
                    "name": "Geographic Distribution Focus",
                    "sections": ["geographic", "recommendations"],
                    "insight_categories": ["distribution", "risk"]
                },
                "gender_focus": {
                    "name": "Gender Penetration Focus",
                    "sections": ["gender", "recommendations"],
                    "insight_categories": ["gender", "risk"]
                },
                "sip_focus": {
                    "name": "SIP Discipline Focus",
                    "sections": ["sip", "recommendations"],
                    "insight_categories": ["sip", "risk"]
                }
            },
            "customization": {
                "insight_templates_enabled": True,
                "custom_calculations_enabled": True,
                "flexible_output_formats": ["excel", "json", "csv"],
                "multi_client_support": True
            }
        }
    
    def _load_insight_templates(self) -> Dict[str, Any]:
        """Load customizable insight templates."""
        templates_path = os.path.join(os.path.dirname(self.config_path), 'insight_templates.json')
        
        try:
            with open(templates_path, 'r', encoding='utf-8') as f:
                templates = json.load(f)
            logger.info(f"Insight templates loaded from: {templates_path}")
            return templates
        except FileNotFoundError:
            logger.info("No custom insight templates found. Using defaults.")
            return self._get_default_insight_templates()
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON in templates file: {e}")
            return self._get_default_insight_templates()
    
    def _get_default_insight_templates(self) -> Dict[str, Any]:
        """Get default insight templates."""
        return {
            "geographic": {
                "title_template": "{segment} Market Analysis - {metric}",
                "evidence_template": "{segment} shows {value} {unit} with {comparison} vs {baseline}",
                "interpretation_template": "This indicates {trend} in {segment} market performance",
                "recommendation_template": "Nippon MF should {action} in {segment} markets to {objective}"
            },
            "gender": {
                "title_template": "Gender Participation Gap - {metric}",
                "evidence_template": "{gender} participation is {value}% with gap of {gap}% vs {comparison}",
                "interpretation_template": "This reveals {trend} in {gender} investor engagement",
                "recommendation_template": "Nippon MF should {action} to improve {gender} participation"
            },
            "sip": {
                "title_template": "SIP Discipline Analysis - {metric}",
                "evidence_template": "SIP {metric} shows {value} with discipline score of {score}",
                "interpretation_template": "This demonstrates {trend} in systematic investment behavior",
                "recommendation_template": "Nippon MF should {action} to enhance SIP adoption"
            },
            "risk": {
                "title_template": "Risk Assessment - {area}",
                "evidence_template": "Risk indicators show {level} concern in {area}",
                "interpretation_template": "This suggests {implication} for portfolio management",
                "recommendation_template": "Nippon MF should {action} to mitigate {risk_type} risk"
            }
        }
    
    def _load_client_profiles(self) -> Dict[str, Any]:
        """Load client-specific configuration profiles."""
        profiles_path = os.path.join(os.path.dirname(self.config_path), 'client_profiles.json')
        
        try:
            with open(profiles_path, 'r', encoding='utf-8') as f:
                profiles = json.load(f)
            logger.info(f"Client profiles loaded from: {profiles_path}")
            return profiles
        except FileNotFoundError:
            logger.info("No client profiles found. Using defaults.")
            return self._get_default_client_profiles()
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON in client profiles: {e}")
            return self._get_default_client_profiles()
    
    def _get_default_client_profiles(self) -> Dict[str, Any]:
        """Get default client profiles."""
        return {
            "nippon_mf": {
                "name": "Nippon Mutual Fund",
                "focus_areas": ["geographic", "gender", "sip"],
                "report_preferences": {
                    "detail_level": "comprehensive",
                    "chart_types": ["bar", "pie", "trend"],
                    "color_scheme": "#4472C4"
                },
                "custom_metrics": {
                    "aum_growth_target": 0.15,
                    "gender_parity_target": 0.4,
                    "sip_penetration_target": 0.6
                }
            },
            "generic_amc": {
                "name": "Generic AMC",
                "focus_areas": ["geographic", "sip"],
                "report_preferences": {
                    "detail_level": "standard",
                    "chart_types": ["bar", "trend"],
                    "color_scheme": "#2F5597"
                },
                "custom_metrics": {
                    "aum_growth_target": 0.12,
                    "sip_penetration_target": 0.5
                }
            }
        }
    
    def get_analysis_parameters(self) -> Dict[str, Any]:
        """Get analysis parameters from configuration."""
        return self.config.get("analysis_parameters", {})
    
    def get_output_settings(self) -> Dict[str, Any]:
        """Get output formatting settings."""
        return self.config.get("output_settings", {})
    
    def get_logging_config(self) -> Dict[str, Any]:
        """Get logging configuration."""
        return self.config.get("logging", {})
    
    def get_client_settings(self) -> Dict[str, Any]:
        """Get client-specific settings."""
        return self.config.get("client_settings", {})
    
    def get_report_type_config(self, report_type: str = "standard") -> Dict[str, Any]:
        """
        Get configuration for specific report type.
        
        Args:
            report_type: Type of report to generate
            
        Returns:
            Report type configuration
        """
        report_types = self.config.get("report_types", {})
        return report_types.get(report_type, report_types.get("standard", {}))
    
    def get_insight_template(self, category: str) -> Dict[str, str]:
        """
        Get insight template for specific category.
        
        Args:
            category: Insight category (geographic, gender, sip, risk)
            
        Returns:
            Template dictionary
        """
        return self.templates.get(category, {})
    
    def get_client_profile(self, client_name: str = None) -> Dict[str, Any]:
        """
        Get client profile configuration.
        
        Args:
            client_name: Name of the client (defaults to current client)
            
        Returns:
            Client profile dictionary
        """
        if client_name is None:
            client_name = self.config.get("client_settings", {}).get("client_name", "").lower().replace(" ", "_")
        
        return self.client_profiles.get(client_name, self.client_profiles.get("generic_amc", {}))
    
    def set_client_profile(self, client_name: str) -> None:
        """
        Set active client profile and update configuration.
        
        Args:
            client_name: Name of the client to activate
        """
        profile = self.get_client_profile(client_name)
        if profile:
            # Update client settings
            self.config["client_settings"]["client_name"] = profile["name"]
            self.config["client_settings"]["analysis_focus"] = profile["focus_areas"]
            
            # Update output filename
            filename_template = self.config["output_settings"]["excel_filename"]
            self.config["output_settings"]["excel_filename"] = filename_template.format(
                client_name=profile["name"].replace(" ", "")
            )
            
            logger.info(f"Client profile set to: {profile['name']}")
        else:
            logger.warning(f"Client profile not found: {client_name}")
    
    def customize_analysis_parameters(self, **kwargs) -> None:
        """
        Customize analysis parameters.
        
        Args:
            **kwargs: Analysis parameter updates
        """
        analysis_params = self.config.setdefault("analysis_parameters", {})
        
        for key, value in kwargs.items():
            if key in ["minimum_data_threshold", "confidence_thresholds", "pattern_recognition"]:
                if isinstance(value, dict) and key in analysis_params:
                    analysis_params[key].update(value)
                else:
                    analysis_params[key] = value
                logger.info(f"Updated analysis parameter {key}: {value}")
    
    def customize_output_format(self, **kwargs) -> None:
        """
        Customize output formatting options.
        
        Args:
            **kwargs: Output formatting updates
        """
        output_settings = self.config.setdefault("output_settings", {})
        
        for key, value in kwargs.items():
            if key in ["sheet_names", "formatting", "column_widths"]:
                if isinstance(value, dict) and key in output_settings:
                    output_settings[key].update(value)
                else:
                    output_settings[key] = value
                logger.info(f"Updated output setting {key}: {value}")
    
    def add_custom_insight_template(self, category: str, template: Dict[str, str]) -> None:
        """
        Add or update custom insight template.
        
        Args:
            category: Insight category
            template: Template dictionary with title_template, evidence_template, etc.
        """
        self.templates[category] = template
        logger.info(f"Added custom insight template for category: {category}")
    
    def validate_configuration(self) -> List[str]:
        """
        Validate current configuration for completeness and correctness.
        
        Returns:
            List of validation issues found
        """
        issues = []
        
        # Check required sections
        required_sections = ["analysis_parameters", "output_settings", "client_settings"]
        for section in required_sections:
            if section not in self.config:
                issues.append(f"Missing required configuration section: {section}")
        
        # Validate analysis parameters
        analysis_params = self.config.get("analysis_parameters", {})
        if "confidence_thresholds" in analysis_params:
            thresholds = analysis_params["confidence_thresholds"]
            if not all(0 <= v <= 1 for v in thresholds.values()):
                issues.append("Confidence thresholds must be between 0 and 1")
        
        # Validate output settings
        output_settings = self.config.get("output_settings", {})
        if "excel_filename" in output_settings:
            filename = output_settings["excel_filename"]
            if not filename.endswith('.xlsx'):
                issues.append("Excel filename must end with .xlsx")
        
        # Validate client settings
        client_settings = self.config.get("client_settings", {})
        if "analysis_focus" in client_settings:
            valid_focus = ["geographic", "gender", "sip"]
            invalid_focus = [f for f in client_settings["analysis_focus"] if f not in valid_focus]
            if invalid_focus:
                issues.append(f"Invalid analysis focus areas: {invalid_focus}")
        
        return issues
    
    def export_configuration(self, export_path: str) -> None:
        """
        Export current configuration to file.
        
        Args:
            export_path: Path to export configuration
        """
        export_data = {
            "config": self.config,
            "templates": self.templates,
            "client_profiles": self.client_profiles
        }
        
        with open(export_path, 'w', encoding='utf-8') as f:
            json.dump(export_data, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Configuration exported to: {export_path}")
    
    def import_configuration(self, import_path: str) -> None:
        """
        Import configuration from file.
        
        Args:
            import_path: Path to import configuration from
        """
        with open(import_path, 'r', encoding='utf-8') as f:
            import_data = json.load(f)
        
        if "config" in import_data:
            self.config = import_data["config"]
        if "templates" in import_data:
            self.templates = import_data["templates"]
        if "client_profiles" in import_data:
            self.client_profiles = import_data["client_profiles"]
        
        logger.info(f"Configuration imported from: {import_path}")
    
    def update_config(self, updates: Dict[str, Any]) -> None:
        """
        Update configuration with new values.
        
        Args:
            updates: Dictionary of configuration updates
        """
        self._deep_update(self.config, updates)
        logger.info("Configuration updated")
    
    def _deep_update(self, base_dict: Dict[str, Any], update_dict: Dict[str, Any]) -> None:
        """
        Recursively update nested dictionary.
        
        Args:
            base_dict: Base dictionary to update
            update_dict: Updates to apply
        """
        for key, value in update_dict.items():
            if key in base_dict and isinstance(base_dict[key], dict) and isinstance(value, dict):
                self._deep_update(base_dict[key], value)
            else:
                base_dict[key] = value
    
    def save_config(self, config_path: str = None) -> None:
        """
        Save current configuration to file.
        
        Args:
            config_path: Optional path to save configuration
        """
        path = config_path or self.config_path
        
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(self.config, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Configuration saved to: {path}")
    
    def reset_to_defaults(self) -> None:
        """Reset configuration to default values."""
        self.config = self._get_default_config()
        self.templates = self._get_default_insight_templates()
        self.client_profiles = self._get_default_client_profiles()
        logger.info("Configuration reset to defaults")