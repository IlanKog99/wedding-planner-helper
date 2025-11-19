# Wedding Invitation Manager

> **⚠️ Personal Project Notice**  
> This is a personal project created to solve a very specific problem: managing wedding guest lists, RSVP tracking, and filtering for a wedding. It's tailored to my specific needs and may not be suitable for general use without modifications.

A GUI application built with CustomTkinter for managing wedding guest lists, tracking RSVPs, and filtering guests by various criteria. Features a modern dark-themed interface with real-time search and filtering capabilities.

## Background

I started developing this project in preparation for my future wife and I's wedding. As we began looking at venues of different sizes and maximum occupancy, I quickly realized that a notebook with endless lists of people was not a suitable solution for tracking guests, RSVPs, and managing capacity constraints.

This project was created for my personal use to solve a real problem we were facing during our wedding planning. I believe it could help others facing the same challenge, they just need to adjust a few values and settings to fit their needs.

**Project Status**: The project is feature complete from my perspective. I will only work on updates related to bug fixes and environment issues.

## Features

- **Guest Management**: Add and delete (soft delete) wedding guests with full contact information
- **RSVP Tracking**: Track guest RSVP status (Unknown, Coming, Not Coming) with color-coded indicators and status-based color themes
- **Advanced Filtering**: Filter by status, relationship, tags, and search queries (searches name, tags, relationship, and status) with multiple simultaneous filters
- **Statistics Dashboard**: View total headcount (excluding "Not Coming"), invitations sent, and filtered results with real-time updates
- **Duplicate Detection**: Warns when adding guests with duplicate phone numbers (checks active guests only) with detailed comparison dialog
- **Soft Delete & Restore**: Deleted guests are preserved and can be restored from "Deleted View" with duplicate phone number checking before restoration
- **Tag System**: Organize guests with comma-separated tags with dynamic filter checkboxes that update automatically
- **Additional Guests**: Track +1s and kids per guest (0-10 slider) with visual counter
- **Keyboard Shortcuts**: 
  - Press Enter in sidebar fields (name, phone, tags) to quickly add guests (requires name and phone, focus must be on sidebar)
  - Press Enter in duplicate dialog to confirm adding duplicate entry
- **Interactive Tooltips**: Contextual help tooltips appear on hover (0.5 second delay) explaining button functionality, keyboard shortcuts, and feature details
- **View Modes**: Toggle between Normal View (active guests) and Deleted View (soft-deleted guests) with visual indicators
- **Modern UI**: Dark-themed interface with custom color palette, icons, and responsive layout

## Screenshots

### Main Interface
![Main Interface](Images/main-interface.png)
The main application window showing the guest list with sidebar for adding new guests and search/filter functionality.

### Duplicate Detection
![Duplicate Detection Warning](Images/duplicate-detection-warning.png)
The application warns when attempting to add a guest with a phone number that already exists in the active guest list.

### Filtered View
![Filtered View Example](Images/filtered-view-example.png)
Example of the advanced filtering system in action, showing filtered results based on relationship, status, and tags.

## Requirements

- Python 3.8 or higher
- Dependencies (see `requirements.txt`):
  - `customtkinter>=5.0.0` - Modern GUI framework
  - `Pillow>=9.0.0` - Image processing for icons

## Installation

1. Clone or download this repository

2. Install dependencies:
```bash
pip install -r requirements.txt
```


## Usage

Run the application:
```bash
python main.py
```

### Basic Workflow

1. **Add Guests**: Use the left sidebar to add new guests with their information (name, relationship, phone, tags, additional guests, RSVP status)
   - Quick add: Fill in name and phone, then press Enter (must have focus on sidebar fields)
   - Hover over "Add to List" button to see keyboard shortcut conditions
2. **Search**: Use the search bar to find guests by name, tag, relationship, or status (case-insensitive, live filtering as you type)
3. **Filter**: Click "Filters ▼" to show/hide advanced filtering options by status, relationship, or tags (multiple selections allowed, filters combine with AND logic)
4. **View Modes**: Toggle between "Normal View" (active guests) and "Deleted View" (soft-deleted guests) using the button at the bottom of the sidebar
   - Hover over the view toggle button to learn about restore functionality
5. **Manage Guests**: 
   - Click "Delete" on a guest card to soft-delete (guest is preserved but hidden from normal view)
   - In Deleted View, click "Restore" to restore a guest (duplicate phone check applies, confirmation required if duplicate found)
   - Hover over Delete/Restore buttons for detailed information about functionality
6. **Get Help**: Hover over any button for 0.5 seconds to see contextual tooltips explaining features and shortcuts

### Data Storage

Guest data is stored in `wedding_guests.json` in the same directory as the application. The file is automatically created on first run and updated whenever changes are made. All guest data including deleted guests (with deletion flag) is preserved in the JSON file.

### Duplicate Detection

When adding a guest with a phone number that already exists in the active guest list, a detailed dialog appears showing:
- The existing guest's full information (name, relationship, phone, tags, RSVP status, person count)
- Whether the existing guest is deleted or active
- Option to "Add Anyway" or "Cancel"
- Press Enter to quickly confirm adding the duplicate entry
- Hover over "Add Anyway" button to see keyboard shortcut information

### Restore Functionality

When restoring a deleted guest:
- The application checks for duplicate phone numbers in the active guest list
- If a duplicate is found, the same duplicate detection dialog appears
- You can choose to restore anyway (which may create a duplicate) or cancel
- Restored guests immediately appear in Normal View

## Project Structure

```
wedding-planner-helper/
├── main.py                 # Main application file
├── requirements.txt        # Python dependencies
├── wedding_guests.json    # Guest data storage (auto-generated)
├── Images/                 # Screenshots for documentation
│   ├── main-interface.png
│   ├── duplicate-detection-warning.png
│   └── filtered-view-example.png
├── Resources/             # PNG icons for the UI
│   ├── address-card-solid-full.png
│   ├── arrow-rotate-left-solid-full.png
│   ├── dumpster-solid-full.png
│   ├── exclamation-solid-full.png
│   ├── filter-solid-full.png
│   ├── list-solid-full.png
│   ├── magnifying-glass-solid-full.png
│   ├── people-group-solid-full.png
│   ├── phone-solid-full.png
│   ├── tags-solid-full.png
│   ├── trash-can-solid-full.png
│   └── xmark-solid-full.png
└── README.md              # This file
```

## Limitations & Customization

This project is tailored for a specific use case with hardcoded relationship categories:
- Ilan's Friends/Family/Work/Others
- Luda's Friends/Family/Work/Others
- Other (TAG)

To customize for your needs, modify the `RELATIONSHIPS` constant in `main.py`. The application will also include any relationships found in existing guest data that aren't in the constant.

## Technical Details

- **Data Storage**: JSON format with UTF-8 encoding, automatically saved on every change
- **Unique IDs**: Timestamp-based (milliseconds since epoch)
- **Type Safety**: Full type hints throughout the codebase with comprehensive documentation
- **Error Handling**: Graceful handling of missing files, invalid JSON, and widget errors
- **UI Framework**: CustomTkinter with dark theme and custom color palette
- **Tooltip System**: Custom tooltip implementation with 0.5 second hover delay, dynamic sizing, and contextual help
- **Icon System**: PNG icon loading with color tinting support for consistent theming
- **Real-time Updates**: UI refreshes automatically when data changes (search, filter, add, delete, restore)
- **Responsive Layout**: Scrollable guest list, collapsible filters, and adaptive card layout

## License

This is a personal project. Use at your own discretion.

