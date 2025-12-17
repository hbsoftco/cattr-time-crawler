import requests
import csv
import json
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import sys
from collections import defaultdict

class CattrAPICrawler:
    def __init__(self, base_url: str):
        """
        Initialize the Cattr API crawler
        
        Args:
            base_url: The base URL of your Cattr instance (e.g., 'https://remote.last-second.ir')
        """
        self.base_url = base_url.rstrip('/')
        self.api_url = f"{self.base_url}/api"
        self.session = requests.Session()
        self.token = None
        self.user_id = None
        self.user_timezone = "Asia/Tehran"
    
    def login(self, email: str, password: str) -> bool:
        """
        Login to Cattr and get authentication token
        
        Args:
            email: User email
            password: User password
            
        Returns:
            bool: True if login successful
        """
        login_url = f"{self.api_url}/auth/login"
        
        payload = {
            "email": email,
            "password": password
        }
        
        try:
            print(f"Attempting login...")
            response = self.session.post(login_url, json=payload, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                self.token = (data.get('access_token') or 
                             data.get('token') or 
                             data.get('data', {}).get('access_token'))
                
                if self.token:
                    self.session.headers.update({
                        'Authorization': f'Bearer {self.token}',
                        'Content-Type': 'application/json'
                    })
                    print("✓ Login successful!")
                    
                    # Get user info
                    user_info = self.get_user_info()
                    if user_info:
                        self.user_id = user_info.get('id')
                        self.user_timezone = user_info.get('timezone', 'Asia/Tehran')
                        print(f"✓ Logged in as: {user_info.get('full_name')}")
                    
                    return True
                else:
                    print("✗ Login failed: No token received")
                    return False
            else:
                print(f"✗ Login failed with status {response.status_code}")
                return False
                
        except Exception as e:
            print(f"✗ Login failed: {e}")
            return False
    
    def get_user_info(self) -> Optional[Dict]:
        """Get current user information"""
        try:
            response = self.session.get(f"{self.api_url}/auth/me", timeout=30)
            if response.status_code == 200:
                data = response.json()
                return data.get('data')
            return None
        except:
            return None
    
    def get_dashboard_report(self, start_date: str, end_date: str, user_ids: List[int] = None) -> List[Dict]:
        """
        Get time intervals from dashboard report
        
        Args:
            start_date: Start date in format 'YYYY-MM-DD'
            end_date: End date in format 'YYYY-MM-DD'
            user_ids: List of user IDs (defaults to current user)
            
        Returns:
            List of time interval dictionaries
        """
        if user_ids is None:
            user_ids = [self.user_id]
        
        # Convert dates to UTC timestamps for API
        start_dt = datetime.strptime(start_date, '%Y-%m-%d')
        end_dt = datetime.strptime(end_date, '%Y-%m-%d')
        
        # Adjust for timezone (API expects UTC)
        # Tehran is UTC+3:30, so subtract 3.5 hours
        start_utc = start_dt - timedelta(hours=3, minutes=30)
        end_utc = end_dt + timedelta(days=1) - timedelta(hours=3, minutes=30) - timedelta(seconds=1)
        
        payload = {
            "users": user_ids,
            "projects": None,
            "start_at": start_utc.strftime('%Y-%m-%dT%H:%M:%S.000Z'),
            "end_at": end_utc.strftime('%Y-%m-%dT%H:%M:%S.999Z'),
            "user_timezone": self.user_timezone
        }
        
        try:
            print(f"Fetching data from {start_date} to {end_date}...")
            response = self.session.post(
                f"{self.api_url}/report/dashboard",
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                
                # Extract intervals from response
                all_intervals = []
                if data.get('success') and data.get('data'):
                    for user_id, intervals in data['data'].items():
                        all_intervals.extend(intervals)
                
                print(f"✓ Retrieved {len(all_intervals)} time intervals")
                return all_intervals
            else:
                print(f"✗ Failed to fetch data (status: {response.status_code})")
                return []
                
        except Exception as e:
            print(f"✗ Error fetching data: {e}")
            return []
    
    def get_all_intervals(self, start_date: str, end_date: str) -> List[Dict]:
        """
        Get all time intervals for a date range
        
        Args:
            start_date: Start date in format 'YYYY-MM-DD'
            end_date: End date in format 'YYYY-MM-DD'
            
        Returns:
            List of all time intervals
        """
        return self.get_dashboard_report(start_date, end_date)
    
    def format_duration(self, seconds: int) -> str:
        """Convert seconds to HH:MM:SS format"""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    
    def export_to_csv(self, intervals: List[Dict], filename: str = 'cattr_time_logs.csv'):
        """
        Export time intervals to CSV file
        
        Args:
            intervals: List of time interval dictionaries
            filename: Output CSV filename
        """
        if not intervals:
            print("✗ No intervals to export")
            return
        
        headers = [
            'ID', 'Date', 'Start Time', 'End Time',
            'User ID', 'User Name', 'User Email',
            'Project ID', 'Project Name',
            'Task ID', 'Task Name',
            'Duration (seconds)', 'Duration (HH:MM:SS)', 'Duration (hours)',
            'Activity Fill (%)', 'Mouse Fill (%)', 'Keyboard Fill (%)',
            'Is Manual'
        ]
        
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            writer.writerow(headers)
            
            for interval in intervals:
                duration_sec = interval.get('duration', 0) or 0
                duration_hours = round(duration_sec / 3600, 2)
                duration_formatted = self.format_duration(duration_sec)
                
                # Extract date from start_at
                start_at = interval.get('start_at', '')
                date = start_at.split(' ')[0] if start_at else ''
                
                row = [
                    interval.get('id', ''),
                    date,
                    interval.get('start_at', ''),
                    interval.get('end_at', ''),
                    interval.get('user_id', ''),
                    interval.get('full_name', ''),
                    interval.get('user_email', ''),
                    interval.get('project_id', ''),
                    interval.get('project_name', ''),
                    interval.get('task_id', ''),
                    interval.get('task_name', ''),
                    duration_sec,
                    duration_formatted,
                    duration_hours,
                    interval.get('activity_fill', ''),
                    interval.get('mouse_fill', ''),
                    interval.get('keyboard_fill', ''),
                    'Yes' if interval.get('is_manual') else 'No'
                ]
                writer.writerow(row)
        
        print(f"✓ Exported {len(intervals)} intervals to {filename}")
    
    def export_to_json(self, intervals: List[Dict], filename: str = 'cattr_time_logs.json'):
        """
        Export time intervals to JSON file
        
        Args:
            intervals: List of time interval dictionaries
            filename: Output JSON filename
        """
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(intervals, f, indent=2, ensure_ascii=False)
        
        print(f"✓ Exported {len(intervals)} intervals to {filename}")
    
    def generate_summary_report(self, intervals: List[Dict]) -> Dict:
        """
        Generate a summary report from time intervals
        
        Args:
            intervals: List of time interval dictionaries
            
        Returns:
            Dictionary containing summary statistics
        """
        if not intervals:
            return {}
        
        total_seconds = sum(interval.get('duration', 0) or 0 for interval in intervals)
        total_hours = round(total_seconds / 3600, 2)
        
        # Group by date
        dates_time = defaultdict(int)
        for interval in intervals:
            date = interval.get('start_at', '').split(' ')[0]
            if date:
                dates_time[date] += interval.get('duration', 0) or 0
        
        # Group by project
        projects_time = defaultdict(int)
        for interval in intervals:
            project_name = interval.get('project_name', 'No Project')
            projects_time[project_name] += interval.get('duration', 0) or 0
        
        # Group by task
        tasks_time = defaultdict(int)
        for interval in intervals:
            task_name = interval.get('task_name')
            if task_name:
                tasks_time[task_name] += interval.get('duration', 0) or 0
        
        # Calculate average activity
        activity_values = [interval.get('activity_fill', 0) or 0 for interval in intervals]
        avg_activity = round(sum(activity_values) / len(activity_values), 1) if activity_values else 0
        
        summary = {
            'total_intervals': len(intervals),
            'total_duration_seconds': total_seconds,
            'total_duration_hours': total_hours,
            'total_duration_formatted': self.format_duration(total_seconds),
            'average_activity': avg_activity,
            'dates': {date: {'seconds': seconds, 'hours': round(seconds/3600, 2), 'formatted': self.format_duration(seconds)}
                     for date, seconds in sorted(dates_time.items())},
            'projects': {name: {'seconds': seconds, 'hours': round(seconds/3600, 2), 'formatted': self.format_duration(seconds)}
                        for name, seconds in projects_time.items()},
            'tasks': {name: {'seconds': seconds, 'hours': round(seconds/3600, 2), 'formatted': self.format_duration(seconds)}
                     for name, seconds in tasks_time.items()}
        }
        
        return summary


def main():
    """Main function with interactive prompts"""
    print("=" * 60)
    print("CATTR TIME TRACKER CRAWLER")
    print("=" * 60)
    print()
    
    # Configuration
    BASE_URL = "https://remote.last-second.ir"
    
    # Get credentials
    email = input("Enter your email: ").strip()
    password = input("Enter your password: ").strip()
    
    if not email or not password:
        print("✗ Email and password are required!")
        sys.exit(1)
    
    # Initialize crawler
    crawler = CattrAPICrawler(BASE_URL)
    
    # Login
    if not crawler.login(email, password):
        print("✗ Failed to login. Please check your credentials.")
        sys.exit(1)
    
    print()
    
    # Get date range
    print("Enter date range for time logs:")
    start_date = input("Start date (YYYY-MM-DD) or press Enter for last 30 days: ").strip()
    
    if not start_date:
        start_date = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
        print(f"Using start date: {start_date}")
    
    end_date = input("End date (YYYY-MM-DD) or press Enter for today: ").strip()
    
    if not end_date:
        end_date = datetime.now().strftime('%Y-%m-%d')
        print(f"Using end date: {end_date}")
    
    print()
    print("Fetching time logs...")
    print()
    
    # Get all time intervals
    intervals = crawler.get_all_intervals(start_date, end_date)
    
    if not intervals:
        print("✗ No time logs found for the specified date range.")
        sys.exit(0)
    
    print()
    
    # Export data
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    csv_filename = f'cattr_time_logs_{timestamp}.csv'
    json_filename = f'cattr_time_logs_{timestamp}.json'
    
    crawler.export_to_csv(intervals, csv_filename)
    crawler.export_to_json(intervals, json_filename)
    
    print()
    
    # Generate summary
    print("=" * 60)
    print("SUMMARY REPORT")
    print("=" * 60)
    
    summary = crawler.generate_summary_report(intervals)
    
    print(f"Total Time Intervals: {summary['total_intervals']}")
    print(f"Total Duration: {summary['total_duration_formatted']} ({summary['total_duration_hours']} hours)")
    print(f"Average Activity: {summary['average_activity']}%")
    print()
    
    print("Time by Date:")
    for date, data in summary['dates'].items():
        print(f"  {date}: {data['formatted']} ({data['hours']} hours)")
    
    print()
    print("Time by Project:")
    for project_name, data in sorted(summary['projects'].items(), key=lambda x: x[1]['seconds'], reverse=True):
        print(f"  {project_name}: {data['formatted']} ({data['hours']} hours)")
    
    if summary['tasks']:
        print()
        print("Time by Task:")
        for task_name, data in sorted(summary['tasks'].items(), key=lambda x: x[1]['seconds'], reverse=True):
            print(f"  {task_name}: {data['formatted']} ({data['hours']} hours)")
    
    print()
    print("=" * 60)
    print("DONE!")
    print("=" * 60)


if __name__ == "__main__":
    main()