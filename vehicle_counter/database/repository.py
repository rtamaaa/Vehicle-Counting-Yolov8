"""
Data Repository for Vehicle Counter System
Handles all database operations.
"""

from datetime import date, datetime, timedelta
from typing import List, Dict, Any, Optional
from sqlalchemy import func, desc
from sqlalchemy.exc import SQLAlchemyError

from .models import VehicleCount, DetectionLog, User
from .db import db


class VehicleRepository:
    """Repository for vehicle counting data operations"""
    
    def save_counts(self, counts_data: Dict[str, Dict[str, int]], 
                    source: Optional[str] = None) -> Optional[VehicleCount]:
        """
        Save aggregated counts to database.
        
        Args:
            counts_data: Dict like {"Motor": {"up": 5, "down": 3}, ...}
            source: Video source identifier
        
        Returns:
            Saved VehicleCount object or None
        """
        try:
            # Calculate totals
            total_up = sum(d.get('up', 0) for d in counts_data.values())
            total_down = sum(d.get('down', 0) for d in counts_data.values())
            total_count = total_up + total_down
            
            if total_count == 0:
                return None
            
            # Create record
            record = VehicleCount(
                total_count=total_count,
                count_up=total_up,
                count_down=total_down,
                details=counts_data,
                source=source
            )
            
            db.session.add(record)
            db.session.commit()
            print(f"💾 Saved: {total_count} vehicles ({total_up}↑ {total_down}↓)")
            return record
            
        except SQLAlchemyError as e:
            db.session.rollback()
            print(f"❌ Database error: {e}")
            return None
    
    def get_today_counts(self) -> Dict[str, Any]:
        """Get aggregated counts for today"""
        today = date.today()
        start = datetime.combine(today, datetime.min.time())
        end = datetime.combine(today, datetime.max.time())
        
        try:
            records = VehicleCount.query.filter(
                VehicleCount.timestamp.between(start, end)
            ).all()
            
            # Aggregate
            total = sum(r.total_count for r in records)
            total_up = sum(r.count_up for r in records)
            total_down = sum(r.count_down for r in records)
            
            # Aggregate by class
            by_class = {}
            for record in records:
                details = record.details_dict
                for vehicle_class, counts in details.items():
                    if vehicle_class not in by_class:
                        by_class[vehicle_class] = {'up': 0, 'down': 0, 'total': 0}
                    by_class[vehicle_class]['up'] += counts.get('up', 0)
                    by_class[vehicle_class]['down'] += counts.get('down', 0)
                    by_class[vehicle_class]['total'] += counts.get('up', 0) + counts.get('down', 0)
            
            return {
                'date': today.isoformat(),
                'total': total,
                'up': total_up,
                'down': total_down,
                'by_class': by_class,
                'record_count': len(records)
            }
            
        except SQLAlchemyError as e:
            print(f"❌ Error fetching today counts: {e}")
            return {'total': 0, 'up': 0, 'down': 0, 'by_class': {}}
    
    def get_counts_by_date(self, target_date: date) -> Dict[str, Any]:
        """Get counts for a specific date"""
        start = datetime.combine(target_date, datetime.min.time())
        end = datetime.combine(target_date, datetime.max.time())
        
        try:
            records = VehicleCount.query.filter(
                VehicleCount.timestamp.between(start, end)
            ).order_by(VehicleCount.timestamp).all()
            
            return {
                'date': target_date.isoformat(),
                'records': [r.to_dict() for r in records],
                'total': sum(r.total_count for r in records)
            }
            
        except SQLAlchemyError as e:
            print(f"❌ Error: {e}")
            return {'date': target_date.isoformat(), 'records': [], 'total': 0}
    
    def get_counts_range(self, start_date: date, end_date: date) -> List[Dict[str, Any]]:
        """Get counts for a date range"""
        start = datetime.combine(start_date, datetime.min.time())
        end = datetime.combine(end_date, datetime.max.time())
        
        try:
            records = VehicleCount.query.filter(
                VehicleCount.timestamp.between(start, end)
            ).order_by(VehicleCount.timestamp).all()
            
            return [r.to_dict() for r in records]
            
        except SQLAlchemyError as e:
            print(f"❌ Error: {e}")
            return []
    
    def get_hourly_summary(self, target_date: date = None) -> List[Dict[str, Any]]:
        """Get hourly summary for a date"""
        if target_date is None:
            target_date = date.today()
        
        start = datetime.combine(target_date, datetime.min.time())
        end = datetime.combine(target_date, datetime.max.time())
        
        try:
            results = db.session.query(
                func.hour(VehicleCount.timestamp).label('hour'),
                func.sum(VehicleCount.total_count).label('total'),
                func.sum(VehicleCount.count_up).label('up'),
                func.sum(VehicleCount.count_down).label('down')
            ).filter(
                VehicleCount.timestamp.between(start, end)
            ).group_by(
                func.hour(VehicleCount.timestamp)
            ).order_by('hour').all()
            
            return [{
                'hour': r.hour,
                'total': r.total or 0,
                'up': r.up or 0,
                'down': r.down or 0
            } for r in results]
            
        except SQLAlchemyError as e:
            print(f"❌ Error: {e}")
            return []
    
    def get_daily_summary(self, days: int = 7) -> List[Dict[str, Any]]:
        """Get daily summary for last N days"""
        end_date = date.today()
        start_date = end_date - timedelta(days=days-1)
        
        try:
            results = db.session.query(
                func.date(VehicleCount.timestamp).label('date'),
                func.sum(VehicleCount.total_count).label('total'),
                func.sum(VehicleCount.count_up).label('up'),
                func.sum(VehicleCount.count_down).label('down')
            ).filter(
                func.date(VehicleCount.timestamp).between(start_date, end_date)
            ).group_by(
                func.date(VehicleCount.timestamp)
            ).order_by('date').all()
            
            return [{
                'date': str(r.date),
                'total': r.total or 0,
                'up': r.up or 0,
                'down': r.down or 0
            } for r in results]
            
        except SQLAlchemyError as e:
            print(f"❌ Error: {e}")
            return []
    
    def get_class_distribution(self, target_date: date = None) -> Dict[str, int]:
        """Get vehicle class distribution for a date"""
        if target_date is None:
            target_date = date.today()
        
        start = datetime.combine(target_date, datetime.min.time())
        end = datetime.combine(target_date, datetime.max.time())
        
        try:
            records = VehicleCount.query.filter(
                VehicleCount.timestamp.between(start, end)
            ).all()
            
            distribution = {}
            for record in records:
                details = record.details_dict
                for vehicle_class, counts in details.items():
                    if vehicle_class not in distribution:
                        distribution[vehicle_class] = 0
                    distribution[vehicle_class] += counts.get('up', 0) + counts.get('down', 0)
            
            return distribution
            
        except SQLAlchemyError as e:
            print(f"❌ Error: {e}")
            return {}
    
    def get_latest_counts(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get latest count records"""
        try:
            records = VehicleCount.query.order_by(
                desc(VehicleCount.timestamp)
            ).limit(limit).all()
            
            return [r.to_dict() for r in records]
            
        except SQLAlchemyError as e:
            print(f"❌ Error: {e}")
            return []
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get overall statistics"""
        try:
            total_records = VehicleCount.query.count()
            total_vehicles = db.session.query(
                func.sum(VehicleCount.total_count)
            ).scalar() or 0
            total_up = db.session.query(
                func.sum(VehicleCount.count_up)
            ).scalar() or 0
            total_down = db.session.query(
                func.sum(VehicleCount.count_down)
            ).scalar() or 0
            
            first = VehicleCount.query.order_by(VehicleCount.timestamp).first()
            last = VehicleCount.query.order_by(desc(VehicleCount.timestamp)).first()
            
            return {
                'total_records': total_records,
                'total_vehicles': total_vehicles,
                'total_up': total_up,
                'total_down': total_down,
                'first_record': first.timestamp.isoformat() if first else None,
                'last_record': last.timestamp.isoformat() if last else None
            }
            
        except SQLAlchemyError as e:
            print(f"❌ Error: {e}")
            return {}


# Singleton instance
repository = VehicleRepository()
