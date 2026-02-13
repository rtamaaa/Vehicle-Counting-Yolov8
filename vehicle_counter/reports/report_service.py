"""
Report Service Module

This module provides comprehensive reporting services for vehicle counting data,
including daily, weekly, monthly reports and data analysis.
"""

from datetime import date, datetime, timedelta
from typing import Dict, List, Any, Optional, Tuple
from collections import defaultdict

from ..database.models import VehicleCount, Detection
from ..database.repository import VehicleRepository
from ..database.db import db


class ReportService:
    """
    Service class for generating various reports and analytics.
    
    Provides methods for generating daily, weekly, monthly reports,
    as well as trend analysis and data visualization support.
    """
    
    def __init__(self):
        """Initialize the report service."""
        self.repository = VehicleRepository()
    
    def generate_daily_report(self, target_date: Optional[date] = None) -> Dict[str, Any]:
        """
        Generate comprehensive daily report.
        
        Args:
            target_date: Date to generate report for (defaults to today)
            
        Returns:
            Dictionary with daily report data
        """
        if target_date is None:
            target_date = date.today()
        
        # Get daily counts
        daily_data = self.repository.get_today_counts() if target_date == date.today() else self.repository.get_counts_by_date(target_date)
        
        # Get hourly breakdown
        hourly_data = self.repository.get_hourly_summary(target_date)
        
        # Calculate peak hours
        peak_hour = None
        if hourly_data:
            peak_hour = max(hourly_data, key=lambda x: x['total'])
        
        # Generate summary
        report = {
            'report_type': 'daily',
            'date': target_date.isoformat(),
            'generated_at': datetime.now().isoformat(),
            'summary': {
                'total_vehicles': daily_data['total'],
                'vehicles_up': daily_data['up'],
                'vehicles_down': daily_data['down'],
                'net_flow': daily_data['up'] - daily_data['down']
            },
            'breakdown_by_type': daily_data.get('by_class', {}),
            'hourly_data': hourly_data,
            'peak_hour': peak_hour,
            'statistics': {
                'recording_periods': daily_data.get('record_count', 0),
                'average_per_hour': daily_data['total'] / 24 if daily_data['total'] > 0 else 0
            }
        }
        
        return report
    
    def generate_weekly_report(self, start_date: Optional[date] = None) -> Dict[str, Any]:
        """
        Generate weekly report.
        
        Args:
            start_date: Start of week (defaults to current week Monday)
            
        Returns:
            Dictionary with weekly report data
        """
        if start_date is None:
            today = date.today()
            start_date = today - timedelta(days=today.weekday())  # Monday
        
        end_date = start_date + timedelta(days=6)  # Sunday
        
        # Get data for the week
        week_counts = self.repository.get_counts_range(start_date, end_date)
        
        # Aggregate by day
        daily_totals = defaultdict(lambda: {'total': 0, 'up': 0, 'down': 0})
        vehicle_breakdown = defaultdict(lambda: {'total': 0, 'up': 0, 'down': 0})
        
        for count_dict in week_counts:
            day_key = count_dict['timestamp'][:10]
            daily_totals[day_key]['total'] += count_dict['total_count']
            daily_totals[day_key]['up'] += count_dict['count_up']
            daily_totals[day_key]['down'] += count_dict['count_down']
            
            # Aggregate by vehicle type
            details = count_dict.get('details', {})
            for vehicle_type, data in details.items():
                if isinstance(data, dict):
                    vehicle_breakdown[vehicle_type]['total'] += data.get('total', data.get('up', 0) + data.get('down', 0))
                    vehicle_breakdown[vehicle_type]['up'] += data.get('up', 0)
                    vehicle_breakdown[vehicle_type]['down'] += data.get('down', 0)
        
        # Calculate totals
        week_total = sum(day['total'] for day in daily_totals.values())
        week_up = sum(day['up'] for day in daily_totals.values())
        week_down = sum(day['down'] for day in daily_totals.values())
        
        # Find busiest day
        busiest_day = None
        if daily_totals:
            busiest_day = max(daily_totals.items(), key=lambda x: x[1]['total'])
        
        report = {
            'report_type': 'weekly',
            'period': {
                'start_date': start_date.isoformat(),
                'end_date': end_date.isoformat()
            },
            'generated_at': datetime.now().isoformat(),
            'summary': {
                'total_vehicles': week_total,
                'vehicles_up': week_up,
                'vehicles_down': week_down,
                'net_flow': week_up - week_down,
                'daily_average': week_total / 7 if week_total > 0 else 0
            },
            'daily_breakdown': dict(daily_totals),
            'vehicle_breakdown': dict(vehicle_breakdown),
            'busiest_day': {
                'date': busiest_day[0],
                'count': busiest_day[1]['total']
            } if busiest_day else None
        }
        
        return report
    
    def generate_monthly_report(self, year: int, month: int) -> Dict[str, Any]:
        """
        Generate monthly report.
        
        Args:
            year: Year for the report
            month: Month for the report (1-12)
            
        Returns:
            Dictionary with monthly report data
        """
        # Calculate date range
        start_date = date(year, month, 1)
        if month == 12:
            end_date = date(year + 1, 1, 1) - timedelta(days=1)
        else:
            end_date = date(year, month + 1, 1) - timedelta(days=1)
        
        # Get data for the month
        month_counts = self.repository.get_counts_range(start_date, end_date)
        
        # Aggregate data
        daily_totals = defaultdict(lambda: {'total': 0, 'up': 0, 'down': 0})
        vehicle_breakdown = defaultdict(lambda: {'total': 0, 'up': 0, 'down': 0})
        
        for count_dict in month_counts:
            day_key = count_dict['timestamp'][:10]
            daily_totals[day_key]['total'] += count_dict['total_count']
            daily_totals[day_key]['up'] += count_dict['count_up']
            daily_totals[day_key]['down'] += count_dict['count_down']
            
            details = count_dict.get('details', {})
            for vehicle_type, data in details.items():
                if isinstance(data, dict):
                    vehicle_breakdown[vehicle_type]['total'] += data.get('total', data.get('up', 0) + data.get('down', 0))
                    vehicle_breakdown[vehicle_type]['up'] += data.get('up', 0)
                    vehicle_breakdown[vehicle_type]['down'] += data.get('down', 0)
        
        # Calculate totals
        month_total = sum(day['total'] for day in daily_totals.values())
        month_up = sum(day['up'] for day in daily_totals.values())
        month_down = sum(day['down'] for day in daily_totals.values())
        
        days_in_month = (end_date - start_date).days + 1
        
        report = {
            'report_type': 'monthly',
            'period': {
                'year': year,
                'month': month,
                'start_date': start_date.isoformat(),
                'end_date': end_date.isoformat(),
                'days_in_month': days_in_month
            },
            'generated_at': datetime.now().isoformat(),
            'summary': {
                'total_vehicles': month_total,
                'vehicles_up': month_up,
                'vehicles_down': month_down,
                'net_flow': month_up - month_down,
                'daily_average': month_total / days_in_month if month_total > 0 else 0
            },
            'daily_breakdown': dict(daily_totals),
            'vehicle_breakdown': dict(vehicle_breakdown)
        }
        
        return report
    
    def generate_summary_report(self, start_date: Optional[date] = None, 
                              end_date: Optional[date] = None) -> Dict[str, Any]:
        """
        Generate summary report for any date range.
        
        Args:
            start_date: Start date (defaults to 30 days ago)
            end_date: End date (defaults to today)
            
        Returns:
            Dictionary with summary report data
        """
        if end_date is None:
            end_date = date.today()
        if start_date is None:
            start_date = end_date - timedelta(days=30)
        
        # Get data for the period
        period_counts = self.repository.get_counts_range(start_date, end_date)
        
        if not period_counts:
            return {
                'report_type': 'summary',
                'period': {
                    'start_date': start_date.isoformat(),
                    'end_date': end_date.isoformat()
                },
                'summary': {
                    'total_vehicles': 0,
                    'vehicles_up': 0,
                    'vehicles_down': 0,
                    'net_flow': 0
                },
                'message': 'No data available for the specified period'
            }
        
        # Calculate totals
        total_vehicles = sum(count['total_count'] for count in period_counts)
        total_up = sum(count['count_up'] for count in period_counts)
        total_down = sum(count['count_down'] for count in period_counts)
        
        days_in_period = (end_date - start_date).days + 1
        
        # Vehicle type breakdown
        vehicle_breakdown = defaultdict(lambda: {'total': 0, 'up': 0, 'down': 0})
        for count_dict in period_counts:
            details = count_dict.get('details', {})
            for vehicle_type, data in details.items():
                if isinstance(data, dict):
                    vehicle_breakdown[vehicle_type]['total'] += data.get('total', data.get('up', 0) + data.get('down', 0))
                    vehicle_breakdown[vehicle_type]['up'] += data.get('up', 0)
                    vehicle_breakdown[vehicle_type]['down'] += data.get('down', 0)
        
        report = {
            'report_type': 'summary',
            'period': {
                'start_date': start_date.isoformat(),
                'end_date': end_date.isoformat(),
                'days': days_in_period
            },
            'generated_at': datetime.now().isoformat(),
            'summary': {
                'total_vehicles': total_vehicles,
                'vehicles_up': total_up,
                'vehicles_down': total_down,
                'net_flow': total_up - total_down,
                'daily_average': total_vehicles / days_in_period if total_vehicles > 0 else 0,
                'records_processed': len(period_counts)
            },
            'vehicle_breakdown': dict(vehicle_breakdown)
        }
        
        return report
    
    def get_trend_analysis(self, days: int = 30) -> Dict[str, Any]:
        """
        Generate trend analysis for the specified number of days.
        
        Args:
            days: Number of days to analyze
            
        Returns:
            Dictionary with trend analysis data
        """
        end_date = date.today()
        start_date = end_date - timedelta(days=days)
        
        period_counts = self.repository.get_counts_range(start_date, end_date)
        
        if not period_counts:
            return {'message': 'Insufficient data for trend analysis'}
        
        # Daily totals for trend calculation
        daily_totals = defaultdict(int)
        for count_dict in period_counts:
            day_key = count_dict['timestamp'][:10]
            daily_totals[day_key] += count_dict['total_count']
        
        # Calculate trend (simple linear trend)
        values = list(daily_totals.values())
        if len(values) > 1:
            # Simple trend calculation
            first_half_avg = sum(values[:len(values)//2]) / (len(values)//2)
            second_half_avg = sum(values[len(values)//2:]) / (len(values) - len(values)//2)
            trend_direction = 'increasing' if second_half_avg > first_half_avg else 'decreasing'
            trend_percentage = ((second_half_avg - first_half_avg) / first_half_avg * 100) if first_half_avg > 0 else 0
        else:
            trend_direction = 'stable'
            trend_percentage = 0
        
        return {
            'analysis_period': f'{days} days',
            'trend_direction': trend_direction,
            'trend_percentage': round(trend_percentage, 2),
            'daily_average': sum(values) / len(values) if values else 0,
            'max_daily_count': max(values) if values else 0,
            'min_daily_count': min(values) if values else 0
        }
    
    # Legacy method for backward compatibility
    def daily_report(self, date_param):
        """
        Legacy method for generating daily reports.
        """
        return self.generate_daily_report(date_param)
