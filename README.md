# Cattr Time Tracker

A Python-based desktop application for tracking and analyzing work time from Cattr time tracking system with Persian calendar support.

![Cattr Time Tracker](app.png)

## Features

- **Easy Login**: Secure authentication to your Cattr instance
- **Date Range Selection**: Flexible date range picker for fetching time logs
- **Comprehensive Reporting**: 
  - Daily work time breakdown with 8-hour standard
  - Overtime and deficit calculations
  - Persian (Jalali) calendar dates
  - Activity percentage tracking
- **Real-time Status**: Live status updates during data fetching
- **User-Friendly Interface**: Clean, modern GUI built with CustomTkinter

## Prerequisites

- Python 3.8 or higher
- Access to a Cattr instance (e.g., https://domain.ir)

## Installation

1. Clone the repository:
```bash
git clone <your-repo-url>
cd cattr_app
```

2. Install required dependencies:
```bash
pip install -r requirements.txt
```

## Dependencies

The application requires the following Python packages:

- `customtkinter` - Modern UI framework
- `tkcalendar` - Date picker widget
- `requests` - HTTP client for API calls
- `jdatetime` - Persian calendar support

## Usage

### GUI Application

Run the main application:

```bash
python app.py
```

1. Enter your Cattr credentials (email and password)
2. Select the date range you want to analyze
3. Click "Fetch Time Logs"
4. View the comprehensive report including:
   - Total hours worked
   - Average activity percentage
   - Daily breakdown with overtime/deficit
   - Persian calendar dates

### Command Line Interface

You can also use the crawler directly:

```bash
python crawler.py
```

This will prompt you for:
- Email and password
- Start date (defaults to last 30 days)
- End date (defaults to today)

The CLI will export data to:
- CSV file (`cattr_time_logs_TIMESTAMP.csv`)
- JSON file (`cattr_time_logs_TIMESTAMP.json`)

## Configuration

The base URL for the Cattr instance is defined in `app.py`:

```python
BASE_URL = "https://<domain>.ir"
```

Update this to match your Cattr instance URL.

## Report Output

The application generates detailed reports showing:

### Summary Section
- Total hours worked
- Average activity percentage
- Number of time intervals

### Daily Work Time (8h standard)
- Date (Gregorian and Persian)
- Hours worked
- Status indicators:
  - ⬆️ Overtime (more than 8 hours)
  - ❌ Deficit (less than 8 hours)
  - ✅ Complete (exactly 8 hours)

### Total Summary
- Total overtime accumulated
- Total deficit accumulated
- Net overtime/deficit

## Project Structure

```
cattr_app/
├── app.py              # Main GUI application
├── crawler.py          # API crawler and data processing
├── requirements.txt    # Python dependencies
├── app.png            # Application screenshot
└── README.md          # This file
```

## API Integration

The application uses the Cattr API with the following endpoints:

- `/api/auth/login` - Authentication
- `/api/auth/me` - User information
- `/api/report/dashboard` - Time interval data

## Timezone Support

The application is configured for Asia/Tehran timezone (UTC+3:30). To use a different timezone, modify the `user_timezone` variable in `crawler.py`.

## Error Handling

The application includes comprehensive error handling for:
- Network connection issues
- Authentication failures
- Invalid date ranges
- API response errors

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is open source and available under the MIT License.

## Support

For issues, questions, or contributions, please open an issue on the project repository.

## Acknowledgments

- Built with CustomTkinter for modern UI
- Uses jdatetime for Persian calendar support
- Integrates with Cattr time tracking system