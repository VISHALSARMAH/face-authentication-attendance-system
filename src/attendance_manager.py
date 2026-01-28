"""
Attendance Management Module

This module handles:
- User registration and profile management
- Attendance tracking (punch-in/punch-out)
- Attendance log management and queries
- Duplicate punch-in prevention

Data Storage:
- User profiles: JSON files in data/users/
- Attendance logs: CSV files in data/attendance/
"""

import json
import csv
import os
from datetime import datetime, date
from pathlib import Path
import pandas as pd


class AttendanceManager:
    """
    Manage user profiles and attendance records.
    
    Features:
    - Register new users with metadata
    - Track punch-in and punch-out times
    - Prevent duplicate punch-ins
    - Generate attendance reports
    """
    
    def __init__(self, users_dir="data/users", attendance_dir="data/attendance"):
        """
        Initialize attendance manager.
        
        Args:
            users_dir: Directory to store user profiles
            attendance_dir: Directory to store attendance logs
        """
        self.users_dir = Path(users_dir)
        self.attendance_dir = Path(attendance_dir)
        
        # Create directories if they don't exist
        self.users_dir.mkdir(parents=True, exist_ok=True)
        self.attendance_dir.mkdir(parents=True, exist_ok=True)
        
        # Attendance log file (one per month)
        self.current_log = self._get_current_log_file()
        
    def _get_current_log_file(self):
        """
        Get the attendance log file for current month.
        
        Returns:
            Path: Path to current month's log file
        """
        current_month = date.today().strftime("%Y-%m")
        log_file = self.attendance_dir / f"attendance_{current_month}.csv"
        
        # Create file with headers if it doesn't exist
        if not log_file.exists():
            with open(log_file, 'w', newline='') as f:
                writer = csv.writer(f)
                writer.writerow([
                    'user_id', 'name', 'date', 'punch_in_time', 
                    'punch_out_time', 'total_hours', 'status'
                ])
        
        return log_file
    
    def register_user(self, user_id, name, email=None, department=None, metadata=None):
        """
        Register a new user.
        
        Args:
            user_id: Unique user identifier
            name: Full name
            email: Email address (optional)
            department: Department name (optional)
            metadata: Additional metadata dict (optional)
            
        Returns:
            bool: True if registration successful
        """
        user_file = self.users_dir / f"{user_id}.json"
        
        # Check if user already exists
        if user_file.exists():
            print(f"User {user_id} already exists!")
            return False
        
        # Create user profile
        user_profile = {
            'user_id': user_id,
            'name': name,
            'email': email or '',
            'department': department or '',
            'registered_date': datetime.now().isoformat(),
            'metadata': metadata or {}
        }
        
        # Save to file
        with open(user_file, 'w') as f:
            json.dump(user_profile, f, indent=4)
        
        print(f"User {name} (ID: {user_id}) registered successfully!")
        return True
    
    def get_user_profile(self, user_id):
        """
        Get user profile information.
        
        Args:
            user_id: User identifier
            
        Returns:
            dict: User profile or None if not found
        """
        user_file = self.users_dir / f"{user_id}.json"
        
        if not user_file.exists():
            return None
        
        with open(user_file, 'r') as f:
            return json.load(f)
    
    def get_all_users(self):
        """
        Get all registered users.
        
        Returns:
            list: List of user profile dictionaries
        """
        users = []
        
        for user_file in self.users_dir.glob("*.json"):
            with open(user_file, 'r') as f:
                users.append(json.load(f))
        
        return users
    
    def check_punch_status(self, user_id, check_date=None):
        """
        Check if user has already punched in today.
        
        Args:
            user_id: User identifier
            check_date: Date to check (defaults to today)
            
        Returns:
            dict: Status with 'punched_in', 'punched_out', 'can_punch_in', 'can_punch_out'
        """
        if check_date is None:
            check_date = date.today()
        
        date_str = check_date.strftime("%Y-%m-%d")
        
        # Read today's attendance
        try:
            df = pd.read_csv(self.current_log)
            
            # Filter for this user and date
            user_records = df[(df['user_id'] == user_id) & (df['date'] == date_str)]
            
            if user_records.empty:
                return {
                    'punched_in': False,
                    'punched_out': False,
                    'can_punch_in': True,
                    'can_punch_out': False
                }
            
            # Get latest record for today
            latest = user_records.iloc[-1]
            
            punched_in = pd.notna(latest['punch_in_time']) and latest['punch_in_time'] != ''
            punched_out = pd.notna(latest['punch_out_time']) and latest['punch_out_time'] != ''
            
            return {
                'punched_in': punched_in,
                'punched_out': punched_out,
                'can_punch_in': not punched_in or punched_out,  # Can punch in if no record or already punched out
                'can_punch_out': punched_in and not punched_out,
                'record': latest.to_dict() if not user_records.empty else None
            }
            
        except (FileNotFoundError, pd.errors.EmptyDataError):
            return {
                'punched_in': False,
                'punched_out': False,
                'can_punch_in': True,
                'can_punch_out': False
            }
    
    def punch_in(self, user_id):
        """
        Record punch-in time for a user.
        
        Args:
            user_id: User identifier
            
        Returns:
            tuple: (success, message)
        """
        # Check punch status
        status = self.check_punch_status(user_id)
        
        if not status['can_punch_in']:
            return False, "Already punched in. Please punch out first."
        
        # Get user profile
        user = self.get_user_profile(user_id)
        if not user:
            return False, "User not found. Please register first."
        
        # Record punch-in
        now = datetime.now()
        date_str = now.strftime("%Y-%m-%d")
        time_str = now.strftime("%H:%M:%S")
        
        # Append to CSV
        with open(self.current_log, 'a', newline='') as f:
            writer = csv.writer(f)
            writer.writerow([
                user_id,
                user['name'],
                date_str,
                time_str,
                '',  # punch_out_time (empty)
                '',  # total_hours (empty)
                'active'
            ])
        
        return True, f"Punch-in recorded at {time_str}"
    
    def punch_out(self, user_id):
        """
        Record punch-out time for a user.
        
        Args:
            user_id: User identifier
            
        Returns:
            tuple: (success, message)
        """
        # Check punch status
        status = self.check_punch_status(user_id)
        
        if not status['can_punch_out']:
            return False, "No active punch-in found. Please punch in first."
        
        # Get user profile
        user = self.get_user_profile(user_id)
        if not user:
            return False, "User not found."
        
        # Read the CSV
        df = pd.read_csv(self.current_log)
        
        # Find today's active record for this user
        date_str = date.today().strftime("%Y-%m-%d")
        mask = (df['user_id'] == user_id) & (df['date'] == date_str) & (df['status'] == 'active')
        
        if not df[mask].any().any():
            return False, "No active punch-in found."
        
        # Get the index of the last active record
        active_indices = df[mask].index
        last_active_idx = active_indices[-1]
        
        # Update punch-out time
        now = datetime.now()
        punch_out_time = now.strftime("%H:%M:%S")
        
        # Calculate total hours
        punch_in_time = df.loc[last_active_idx, 'punch_in_time']
        punch_in_dt = datetime.strptime(f"{date_str} {punch_in_time}", "%Y-%m-%d %H:%M:%S")
        punch_out_dt = now
        
        duration = punch_out_dt - punch_in_dt
        total_hours = duration.total_seconds() / 3600
        
        # Update the record
        df.loc[last_active_idx, 'punch_out_time'] = punch_out_time
        df.loc[last_active_idx, 'total_hours'] = f"{total_hours:.2f}"
        df.loc[last_active_idx, 'status'] = 'completed'
        
        # Save back to CSV
        df.to_csv(self.current_log, index=False)
        
        return True, f"Punch-out recorded at {punch_out_time}. Total hours: {total_hours:.2f}"
    
    def get_user_attendance(self, user_id, month=None):
        """
        Get attendance records for a user.
        
        Args:
            user_id: User identifier
            month: Month in YYYY-MM format (defaults to current month)
            
        Returns:
            DataFrame: Attendance records
        """
        if month is None:
            log_file = self.current_log
        else:
            log_file = self.attendance_dir / f"attendance_{month}.csv"
        
        if not log_file.exists():
            return pd.DataFrame()
        
        df = pd.read_csv(log_file)
        user_records = df[df['user_id'] == user_id]
        
        return user_records
    
    def get_daily_attendance(self, check_date=None):
        """
        Get all attendance records for a specific date.
        
        Args:
            check_date: Date to check (defaults to today)
            
        Returns:
            DataFrame: Attendance records for the date
        """
        if check_date is None:
            check_date = date.today()
        
        date_str = check_date.strftime("%Y-%m-%d")
        
        try:
            df = pd.read_csv(self.current_log)
            daily_records = df[df['date'] == date_str]
            return daily_records
        except (FileNotFoundError, pd.errors.EmptyDataError):
            return pd.DataFrame()
    
    def generate_summary_report(self, user_id=None, month=None):
        """
        Generate attendance summary report.
        
        Args:
            user_id: User identifier (None for all users)
            month: Month in YYYY-MM format (defaults to current month)
            
        Returns:
            dict: Summary statistics
        """
        if month is None:
            log_file = self.current_log
        else:
            log_file = self.attendance_dir / f"attendance_{month}.csv"
        
        if not log_file.exists():
            return {}
        
        df = pd.read_csv(log_file)
        
        if user_id:
            df = df[df['user_id'] == user_id]
        
        # Calculate statistics
        total_days = df['date'].nunique()
        total_records = len(df)
        completed_records = len(df[df['status'] == 'completed'])
        
        # Calculate total hours
        df['total_hours'] = pd.to_numeric(df['total_hours'], errors='coerce')
        total_hours = df['total_hours'].sum()
        avg_hours = df['total_hours'].mean() if completed_records > 0 else 0
        
        return {
            'total_days': total_days,
            'total_records': total_records,
            'completed_records': completed_records,
            'active_records': total_records - completed_records,
            'total_hours': round(total_hours, 2),
            'average_hours_per_day': round(avg_hours, 2)
        }
    
    def delete_user(self, user_id):
        """
        Delete a user profile.
        
        Args:
            user_id: User identifier
            
        Returns:
            bool: True if deletion successful
        """
        user_file = self.users_dir / f"{user_id}.json"
        
        if user_file.exists():
            user_file.unlink()
            return True
        
        return False
