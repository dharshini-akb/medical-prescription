#!/usr/bin/env python3
"""
Medication Scheduling and Reminder System
"""

from datetime import datetime, timedelta, time
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
import json
import logging

logger = logging.getLogger(__name__)

@dataclass
class MedicationSchedule:
    """Individual medication schedule"""
    medication_name: str
    dosage: str
    frequency: str
    start_time: time
    duration_days: int
    instructions: str
    reminders: List[time]
    is_active: bool = True

@dataclass
class ScheduleReminder:
    """Medication reminder"""
    medication_name: str
    scheduled_time: time
    dosage: str
    instructions: str
    reminder_type: str  # "take", "refill", "checkup"
    is_sent: bool = False

class MedicationScheduler:
    """Manage medication schedules and reminders"""
    
    def __init__(self):
        self.schedules: List[MedicationSchedule] = []
        self.reminders: List[ScheduleReminder] = []
        self.frequency_map = self._initialize_frequency_map()
    
    def _initialize_frequency_map(self) -> Dict:
        """Initialize frequency to time intervals mapping"""
        return {
            "once_daily": 24,
            "twice_daily": 12,
            "three_times_daily": 8,
            "four_times_daily": 6,
            "every_6_hours": 6,
            "every_8_hours": 8,
            "every_12_hours": 12,
            "as_needed": 0,
            "weekly": 168,
            "monthly": 720
        }
    
    def add_medication_schedule(self, medication_name: str, dosage: str, 
                               frequency: str, start_time: time, 
                               duration_days: int, instructions: str = "") -> bool:
        """Add a new medication schedule"""
        try:
            # Calculate reminder times based on frequency
            reminders = self._calculate_reminder_times(frequency, start_time)
            
            schedule = MedicationSchedule(
                medication_name=medication_name,
                dosage=dosage,
                frequency=frequency,
                start_time=start_time,
                duration_days=duration_days,
                instructions=instructions,
                reminders=reminders
            )
            
            self.schedules.append(schedule)
            self._generate_reminders(schedule)
            
            logger.info(f"Added schedule for {medication_name}")
            return True
            
        except Exception as e:
            logger.error(f"Error adding schedule: {e}")
            return False
    
    def _calculate_reminder_times(self, frequency: str, start_time: time) -> List[time]:
        """Calculate reminder times based on frequency"""
        reminders = []
        
        if frequency == "as_needed":
            return reminders
        
        interval_hours = self.frequency_map.get(frequency, 24)
        
        if interval_hours == 0:
            return reminders
        
        # Calculate times for the next 24 hours
        current_time = start_time
        for _ in range(24 // interval_hours):
            reminders.append(current_time)
            # Add interval hours
            current_datetime = datetime.combine(datetime.today(), current_time)
            current_datetime += timedelta(hours=interval_hours)
            current_time = current_datetime.time()
            
            # If we've gone past midnight, stop
            if current_time < start_time:
                break
        
        return reminders
    
    def _generate_reminders(self, schedule: MedicationSchedule):
        """Generate reminders for a schedule"""
        for reminder_time in schedule.reminders:
            reminder = ScheduleReminder(
                medication_name=schedule.medication_name,
                scheduled_time=reminder_time,
                dosage=schedule.dosage,
                instructions=schedule.instructions,
                reminder_type="take"
            )
            self.reminders.append(reminder)
    
    def get_todays_schedule(self, date: Optional[datetime] = None) -> List[ScheduleReminder]:
        """Get today's medication schedule"""
        if date is None:
            date = datetime.now()
        
        today_reminders = []
        for reminder in self.reminders:
            if not reminder.is_sent and self._is_reminder_for_date(reminder, date):
                today_reminders.append(reminder)
        
        return sorted(today_reminders, key=lambda x: x.scheduled_time)
    
    def _is_reminder_for_date(self, reminder: ScheduleReminder, date: datetime) -> bool:
        """Check if reminder is for the given date"""
        # For now, return all active reminders
        # In a real implementation, you'd check if the schedule is active on this date
        return True
    
    def mark_medication_taken(self, medication_name: str, taken_time: Optional[datetime] = None) -> bool:
        """Mark medication as taken"""
        if taken_time is None:
            taken_time = datetime.now()
        
        # Find and mark the closest reminder as sent
        for reminder in self.reminders:
            if (reminder.medication_name == medication_name and 
                not reminder.is_sent and 
                reminder.reminder_type == "take"):
                
                # Check if taken within reasonable time window (2 hours)
                reminder_datetime = datetime.combine(taken_time.date(), reminder.scheduled_time)
                time_diff = abs((taken_time - reminder_datetime).total_seconds())
                
                if time_diff <= 7200:  # 2 hours in seconds
                    reminder.is_sent = True
                    logger.info(f"Marked {medication_name} as taken at {taken_time}")
                    return True
        
        return False
    
    def get_missed_medications(self, current_time: Optional[datetime] = None) -> List[ScheduleReminder]:
        """Get medications that should have been taken but weren't"""
        if current_time is None:
            current_time = datetime.now()
        
        missed = []
        for reminder in self.reminders:
            if (not reminder.is_sent and 
                reminder.reminder_type == "take" and
                reminder.scheduled_time < current_time.time()):
                
                # Check if it's been more than 1 hour past scheduled time
                reminder_datetime = datetime.combine(current_time.date(), reminder.scheduled_time)
                if (current_time - reminder_datetime).total_seconds() > 3600:  # 1 hour
                    missed.append(reminder)
        
        return missed
    
    def get_upcoming_medications(self, hours_ahead: int = 4) -> List[ScheduleReminder]:
        """Get medications coming up in the next few hours"""
        current_time = datetime.now()
        upcoming = []
        
        for reminder in self.reminders:
            if (not reminder.is_sent and 
                reminder.reminder_type == "take"):
                
                reminder_datetime = datetime.combine(current_time.date(), reminder.scheduled_time)
                time_diff = (reminder_datetime - current_time).total_seconds()
                
                if 0 <= time_diff <= hours_ahead * 3600:  # Within next N hours
                    upcoming.append(reminder)
        
        return sorted(upcoming, key=lambda x: x.scheduled_time)
    
    def generate_medication_summary(self) -> Dict:
        """Generate a summary of all medication schedules"""
        active_schedules = [s for s in self.schedules if s.is_active]
        
        summary = {
            "total_medications": len(active_schedules),
            "medications": [],
            "total_daily_doses": 0,
            "most_frequent": None,
            "compliance_rate": self._calculate_compliance_rate()
        }
        
        frequency_count = {}
        for schedule in active_schedules:
            med_info = {
                "name": schedule.medication_name,
                "dosage": schedule.dosage,
                "frequency": schedule.frequency,
                "daily_doses": len(schedule.reminders),
                "instructions": schedule.instructions
            }
            summary["medications"].append(med_info)
            summary["total_daily_doses"] += len(schedule.reminders)
            
            # Count frequency
            freq = schedule.frequency
            frequency_count[freq] = frequency_count.get(freq, 0) + 1
        
        # Find most frequent dosing
        if frequency_count:
            summary["most_frequent"] = max(frequency_count, key=frequency_count.get)
        
        return summary
    
    def _calculate_compliance_rate(self) -> float:
        """Calculate medication compliance rate"""
        if not self.reminders:
            return 100.0
        
        taken_count = sum(1 for r in self.reminders if r.is_sent and r.reminder_type == "take")
        total_count = len([r for r in self.reminders if r.reminder_type == "take"])
        
        if total_count == 0:
            return 100.0
        
        return round((taken_count / total_count) * 100, 1)
    
    def add_refill_reminder(self, medication_name: str, refill_date: datetime) -> bool:
        """Add a refill reminder"""
        try:
            reminder = ScheduleReminder(
                medication_name=medication_name,
                scheduled_time=refill_date.time(),
                dosage="",
                instructions="Refill prescription",
                reminder_type="refill"
            )
            self.reminders.append(reminder)
            return True
        except Exception as e:
            logger.error(f"Error adding refill reminder: {e}")
            return False
    
    def add_checkup_reminder(self, medication_name: str, checkup_date: datetime) -> bool:
        """Add a checkup reminder"""
        try:
            reminder = ScheduleReminder(
                medication_name=medication_name,
                scheduled_time=checkup_date.time(),
                dosage="",
                instructions="Schedule follow-up appointment",
                reminder_type="checkup"
            )
            self.reminders.append(reminder)
            return True
        except Exception as e:
            logger.error(f"Error adding checkup reminder: {e}")
            return False
    
    def get_drug_interaction_warnings(self, new_medication: str, 
                                    existing_medications: List[str]) -> List[str]:
        """Get warnings about potential drug interactions with new medication"""
        warnings = []
        
        # Simple interaction checking (in real implementation, use comprehensive database)
        interaction_pairs = [
            ("warfarin", "aspirin"),
            ("warfarin", "ibuprofen"),
            ("digoxin", "furosemide"),
            ("metformin", "alcohol")
        ]
        
        for med1, med2 in interaction_pairs:
            if (new_medication.lower() == med1 and med2 in existing_medications) or \
               (new_medication.lower() == med2 and med1 in existing_medications):
                warnings.append(f"Potential interaction between {med1} and {med2}")
        
        return warnings
    
    def optimize_schedule(self) -> Dict:
        """Optimize medication schedule for better compliance"""
        suggestions = []
        
        # Group medications by frequency
        frequency_groups = {}
        for schedule in self.schedules:
            if schedule.is_active:
                freq = schedule.frequency
                if freq not in frequency_groups:
                    frequency_groups[freq] = []
                frequency_groups[freq].append(schedule)
        
        # Suggest timing optimizations
        for freq, schedules in frequency_groups.items():
            if len(schedules) > 1:
                suggestions.append(f"Consider grouping {len(schedules)} medications with {freq} dosing")
        
        # Check for too many medications at once
        morning_meds = [s for s in self.schedules if s.start_time.hour < 12 and s.is_active]
        if len(morning_meds) > 5:
            suggestions.append("Consider spreading morning medications throughout the day")
        
        return {
            "suggestions": suggestions,
            "current_schedule": self.generate_medication_summary()
        }
    
    def export_schedule(self, filename: str) -> bool:
        """Export medication schedule to file"""
        try:
            schedule_data = {
                "schedules": [
                    {
                        "medication_name": s.medication_name,
                        "dosage": s.dosage,
                        "frequency": s.frequency,
                        "start_time": s.start_time.isoformat(),
                        "duration_days": s.duration_days,
                        "instructions": s.instructions,
                        "is_active": s.is_active
                    } for s in self.schedules
                ],
                "reminders": [
                    {
                        "medication_name": r.medication_name,
                        "scheduled_time": r.scheduled_time.isoformat(),
                        "dosage": r.dosage,
                        "instructions": r.instructions,
                        "reminder_type": r.reminder_type,
                        "is_sent": r.is_sent
                    } for r in self.reminders
                ]
            }
            
            with open(filename, 'w') as f:
                json.dump(schedule_data, f, indent=2)
            
            return True
        except Exception as e:
            logger.error(f"Error exporting schedule: {e}")
            return False
    
    def import_schedule(self, filename: str) -> bool:
        """Import medication schedule from file"""
        try:
            with open(filename, 'r') as f:
                schedule_data = json.load(f)
            
            # Clear existing schedules
            self.schedules.clear()
            self.reminders.clear()
            
            # Import schedules
            for s_data in schedule_data.get("schedules", []):
                schedule = MedicationSchedule(
                    medication_name=s_data["medication_name"],
                    dosage=s_data["dosage"],
                    frequency=s_data["frequency"],
                    start_time=datetime.fromisoformat(s_data["start_time"]).time(),
                    duration_days=s_data["duration_days"],
                    instructions=s_data["instructions"],
                    reminders=[],  # Will be regenerated
                    is_active=s_data["is_active"]
                )
                self.schedules.append(schedule)
                self._generate_reminders(schedule)
            
            return True
        except Exception as e:
            logger.error(f"Error importing schedule: {e}")
            return False
