"""
Data Export Module

This module provides data export functionality in various formats
including Excel, PDF, and CSV for the Vehicle Counter Framework.
"""

import os
from datetime import date, datetime
from pathlib import Path
from typing import Dict, List, Any, Optional, Union

try:
    import pandas as pd
except ImportError:
    pd = None

try:
    from fpdf import FPDF
except ImportError:
    FPDF = None

from ..database.repository import VehicleRepository
from .report_service import ReportService


class DataExporter:
    """
    Data exporter class for generating various export formats.
    
    Supports Excel, PDF, and CSV exports with customizable formatting
    and comprehensive data inclusion.
    """
    
    def __init__(self, output_dir: str = "exports"):
        """Initialize the data exporter.
        
        Args:
            output_dir: Directory to save export files
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        self.repository = VehicleRepository()
        self.report_service = ReportService()
    
    def export_daily_excel(self, target_date: Optional[date] = None, 
                          filename: Optional[str] = None) -> str:
        """
        Export daily report to Excel format.
        
        Args:
            target_date: Date to export (defaults to today)
            filename: Output filename (auto-generated if None)
            
        Returns:
            Path to the exported file
        """
        if pd is None:
            raise ImportError("pandas is required for Excel export. Install with: pip install pandas openpyxl")
        
        if target_date is None:
            target_date = date.today()
        
        if filename is None:
            filename = f"vehicle_count_daily_{target_date.strftime('%Y%m%d')}.xlsx"
        
        filepath = self.output_dir / filename
        
        # Get report data
        report = self.report_service.generate_daily_report(target_date)
        
        # Create Excel writer
        with pd.ExcelWriter(str(filepath), engine='openpyxl') as writer:
            # Summary sheet
            summary_data = {
                'Metric': ['Total Vehicles', 'Vehicles Up', 'Vehicles Down', 'Net Flow'],
                'Count': [
                    report['summary']['total_vehicles'],
                    report['summary']['vehicles_up'], 
                    report['summary']['vehicles_down'],
                    report['summary']['net_flow']
                ]
            }
            pd.DataFrame(summary_data).to_excel(writer, sheet_name='Summary', index=False)
            
            # Vehicle breakdown sheet
            if report['breakdown_by_type']:
                breakdown_rows = []
                for vehicle_type, counts in report['breakdown_by_type'].items():
                    breakdown_rows.append({
                        'Vehicle Type': vehicle_type,
                        'Total': counts['total'],
                        'Up': counts['up'],
                        'Down': counts['down']
                    })
                pd.DataFrame(breakdown_rows).to_excel(writer, sheet_name='Vehicle Breakdown', index=False)
            
            # Hourly breakdown sheet
            if report['hourly_data']:
                pd.DataFrame(report['hourly_data']).to_excel(writer, sheet_name='Hourly Data', index=False)
        
        return str(filepath)
    
    def export_period_excel(self, start_date: date, end_date: date, 
                           filename: Optional[str] = None) -> str:
        """
        Export period data to Excel format.
        
        Args:
            start_date: Start date of period
            end_date: End date of period  
            filename: Output filename (auto-generated if None)
            
        Returns:
            Path to the exported file
        """
        if pd is None:
            raise ImportError("pandas is required for Excel export")
        
        if filename is None:
            filename = f"vehicle_count_period_{start_date.strftime('%Y%m%d')}_to_{end_date.strftime('%Y%m%d')}.xlsx"
        
        filepath = self.output_dir / filename
        
        # Get data
        report = self.report_service.generate_summary_report(start_date, end_date)
        counts = self.repository.get_counts_by_date_range(start_date, end_date)
        
        with pd.ExcelWriter(str(filepath), engine='openpyxl') as writer:
            # Summary
            summary_data = {
                'Metric': ['Total Vehicles', 'Vehicles Up', 'Vehicles Down', 'Net Flow', 'Daily Average'],
                'Value': [
                    report['summary']['total_vehicles'],
                    report['summary']['vehicles_up'],
                    report['summary']['vehicles_down'],
                    report['summary']['net_flow'],
                    round(report['summary']['daily_average'], 2)
                ]
            }
            pd.DataFrame(summary_data).to_excel(writer, sheet_name='Summary', index=False)
            
            # Detailed data
            if counts:
                detailed_rows = []
                for count in counts:
                    detailed_rows.append({
                        'Date': count.date,
                        'Time Period Start': count.period_start,
                        'Time Period End': count.period_end,
                        'Total Vehicles': count.total_vehicles,
                        'Up': count.up_total,
                        'Down': count.down_total,
                        'Details': str(count.details_dict)
                    })
                pd.DataFrame(detailed_rows).to_excel(writer, sheet_name='Detailed Data', index=False)
        
        return str(filepath)
    
    def export_daily_pdf(self, target_date: Optional[date] = None, 
                        filename: Optional[str] = None) -> str:
        """
        Export daily report to PDF format.
        
        Args:
            target_date: Date to export (defaults to today)
            filename: Output filename (auto-generated if None)
            
        Returns:
            Path to the exported file
        """
        if FPDF is None:
            raise ImportError("fpdf2 is required for PDF export. Install with: pip install fpdf2")
        
        if target_date is None:
            target_date = date.today()
        
        if filename is None:
            filename = f"vehicle_count_daily_{target_date.strftime('%Y%m%d')}.pdf"
        
        filepath = self.output_dir / filename
        
        # Get report data
        report = self.report_service.generate_daily_report(target_date)
        
        # Create PDF
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font('Arial', 'B', 16)
        
        # Title
        pdf.cell(0, 10, f'Daily Vehicle Count Report - {target_date.strftime("%Y-%m-%d")}', ln=True, align='C')
        pdf.ln(10)
        
        # Summary section
        pdf.set_font('Arial', 'B', 14)
        pdf.cell(0, 8, 'Summary', ln=True)
        pdf.set_font('Arial', '', 12)
        
        summary_lines = [
            f"Total Vehicles: {report['summary']['total_vehicles']}",
            f"Vehicles Up: {report['summary']['vehicles_up']}", 
            f"Vehicles Down: {report['summary']['vehicles_down']}",
            f"Net Flow: {report['summary']['net_flow']}"
        ]
        
        for line in summary_lines:
            pdf.cell(0, 6, line, ln=True)
        
        pdf.ln(5)
        
        # Vehicle breakdown
        if report['breakdown_by_type']:
            pdf.set_font('Arial', 'B', 14)
            pdf.cell(0, 8, 'Vehicle Type Breakdown', ln=True)
            pdf.set_font('Arial', '', 12)
            
            for vehicle_type, counts in report['breakdown_by_type'].items():
                pdf.cell(0, 6, f"{vehicle_type.title()}: {counts['total']} (Up: {counts['up']}, Down: {counts['down']})", ln=True)
        
        # Peak hour
        if report['peak_hour']:
            pdf.ln(5)
            pdf.set_font('Arial', 'B', 14)
            pdf.cell(0, 8, 'Peak Hour', ln=True)
            pdf.set_font('Arial', '', 12)
            pdf.cell(0, 6, f"Hour {report['peak_hour']['hour']}:00 - {report['peak_hour']['total_vehicles']} vehicles", ln=True)
        
        # Footer
        pdf.ln(10)
        pdf.set_font('Arial', 'I', 10)
        pdf.cell(0, 6, f"Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", ln=True, align='C')
        
        pdf.output(str(filepath))
        
        return str(filepath)
    
    def export_csv(self, start_date: date, end_date: date, 
                  filename: Optional[str] = None) -> str:
        """
        Export raw data to CSV format.
        
        Args:
            start_date: Start date of period
            end_date: End date of period
            filename: Output filename (auto-generated if None)
            
        Returns:
            Path to the exported file
        """
        if filename is None:
            filename = f"vehicle_count_raw_{start_date.strftime('%Y%m%d')}_to_{end_date.strftime('%Y%m%d')}.csv"
        
        filepath = self.output_dir / filename
        
        # Get raw data
        counts = self.repository.get_counts_by_date_range(start_date, end_date)
        
        # Write CSV
        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            # Header
            f.write('Date,Period Start,Period End,Total Vehicles,Up,Down,Vehicle Details\n')
            
            # Data rows
            for count in counts:
                f.write(f'{count.date},{count.period_start},{count.period_end},')
                f.write(f'{count.total_vehicles},{count.up_total},{count.down_total},')
                f.write(f'"{str(count.details_dict).replace(",", ";")}"\n')
        
        return str(filepath)


# Standalone export functions for backward compatibility
def export_excel(start_date: Optional[date] = None, end_date: Optional[date] = None, 
                filename: Optional[str] = None) -> str:
    """
    Export data to Excel format (legacy function).
    
    Args:
        start_date: Start date (defaults to today)
        end_date: End date (defaults to start_date)
        filename: Output filename
        
    Returns:
        Path to exported file
    """
    exporter = DataExporter()
    
    if start_date is None:
        start_date = date.today()
    if end_date is None:
        end_date = start_date
    
    if start_date == end_date:
        return exporter.export_daily_excel(start_date, filename)
    else:
        return exporter.export_period_excel(start_date, end_date, filename)


def export_pdf(start_date: Optional[date] = None, end_date: Optional[date] = None,
              filename: Optional[str] = None) -> str:
    """
    Export data to PDF format (legacy function).
    
    Args:
        start_date: Start date (defaults to today)
        end_date: End date (defaults to start_date) 
        filename: Output filename
        
    Returns:
        Path to exported file
    """
    exporter = DataExporter()
    
    if start_date is None:
        start_date = date.today()
    
    return exporter.export_daily_pdf(start_date, filename)
