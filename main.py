"""
Wedding Invitation Manager Application

A GUI application for managing wedding guest lists, RSVP tracking, and filtering.
Built with CustomTkinter for a modern dark-themed interface.
"""

import customtkinter as ctk
import json
import os
from datetime import datetime
from typing import Dict, List, Optional, Any, Tuple, Literal, Union
from tkinter import Event, TclError
from PIL import Image


# --- Configuration & Theme ---
# Set application appearance to dark mode
ctk.set_appearance_mode("Dark")
# Set default color theme to dark-blue
ctk.set_default_color_theme("dark-blue")

# Modern Web-Style Color Palette
# Dictionary mapping color names to hex color codes for consistent theming
COLORS: Dict[str, str] = {
    "bg_dark": "#0A0A0A",              # Main background color (window, sidebar, major containers)
    "card_bg": "#161616",              # Background for guest cards and stat widgets
    "input_bg": "#1F1F1F",             # Background for inputs, entries, and filter boxes
    "accent": "#6366F1",               # Primary accent color (modern indigo), used for buttons and highlights
    "accent_hover": "#7C3AED",         # Accent color on hover/interactions (brighter indigo)
    "text_main": "#E5E5E5",            # Main text color for maximum readability
    "text_sub": "#B8BCC4",             # Subtle secondary text, such as labels or less prominent info
    "success": "#10B981",              # Green for success operations (e.g., RSVP "Coming" or confirmation)
    "warning": "#F59E0B",              # Orange for warnings or cautionary highlights (e.g., "Unknown" RSVP)
    "danger": "#EF4444",               # Red for delete actions or "Not Coming" status
    "border": "#262626",               # Border color for cards, inputs, and widget outlines
    "tooltip_bg": "#2A2A2A",           # Background color for tooltips (lighter dark grey to stand out)
    "stat_color_1": "#6366F1",         # Used for dashboard stat card: Total Headcount (Indigo)
    "stat_color_2": "#8B5CF6",         # Used for dashboard stat card: Invitations Sent (Purple)
    "stat_color_3": "#06B6D4",         # Used for dashboard stat card: Visible/Filtered guests (Cyan)
    "status_unknown": "#8B5CF6",       # RSVP "Unknown" status (Purple)
    "status_coming": "#10B981",        # RSVP "Coming" status (Green)
    "status_not_coming": "#EF4444"     # RSVP "Not Coming" status (Red)
}

# Relationship options for guest categorization
RELATIONSHIPS: List[str] = [
    "Ilan's Friends",
    "Ilan's Family",
    "Ilan's Work",
    "Ilan's Others",
    "Luda's Friends",
    "Luda's Family",
    "Luda's Work",
    "Luda's Others",
    "Other (TAG)"
]

# --- Icon Loading Utility ---
def load_png_icon(png_path: str, size: Tuple[int, int] = (20, 20), color: Optional[str] = None) -> Optional[ctk.CTkImage]:
    """
    Load a PNG icon and convert it to a CTkImage that can be used in CustomTkinter.
    
    Args:
        png_path: Path to the PNG file
        size: Tuple of (width, height) for the icon size
        color: Optional hex color code to tint the icon (e.g., "#FFFFFF")
        
    Returns:
        CTkImage object ready for use in CTk widgets, or None if loading fails
    """
    if not os.path.exists(png_path):
        return None
    
    try:
        # Load PNG image
        img = Image.open(png_path)
        img = img.resize(size, Image.Resampling.LANCZOS)
        
        # Convert to RGBA if needed
        if img.mode != 'RGBA':
            img = img.convert('RGBA')
        
        # Apply color tint if specified
        if color:
            # Extract RGB from hex color
            hex_color = color.lstrip('#')
            r, g, b = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
            
            # Get alpha channel and apply color to non-transparent pixels
            if img.mode == 'RGBA':
                alpha = img.split()[3]
                img_rgb = img.convert('RGB')
                pixels = img_rgb.load()
                for i in range(img_rgb.size[0]):
                    for j in range(img_rgb.size[1]):
                        if alpha.getpixel((i, j)) > 0:
                            # Replace pixel color with desired color
                            pixels[i, j] = (r, g, b)
                img = img_rgb.convert('RGBA')
                img.putalpha(alpha)
            else:
                # No alpha channel, apply color directly
                img_rgb = img.convert('RGB')
                pixels = img_rgb.load()
                for i in range(img_rgb.size[0]):
                    for j in range(img_rgb.size[1]):
                        pixels[i, j] = (r, g, b)
                img = img_rgb.convert('RGBA')
        
        # Convert to CTkImage (CustomTkinter's image format)
        return ctk.CTkImage(light_image=img, dark_image=img, size=size)
    except (IOError, OSError, ValueError, AttributeError) as e:
        # Return None on any error during icon loading (file not found, invalid image, etc.)
        return None

class WeddingManagerApp(ctk.CTk):
    """
    Main application class for Wedding Invitation Manager.
    
    Manages guest list, RSVP tracking, filtering, and UI components.
    Features include adding/editing/deleting guests, filtering by multiple criteria,
    and viewing deleted guests with restore functionality.
    """
    
    def __init__(self) -> None:
        """Initialize the Wedding Manager application."""
        super().__init__()

        # Window Setup
        # Set window title and initial size
        self.title("Wedding Invitation Manager")
        self.geometry("1200x800")
        # Configure window background color
        self.configure(fg_color=COLORS["bg_dark"])
        
        # Data Storage Path
        # Path to JSON file storing guest data
        self.data_file: str = os.path.join(os.path.dirname(__file__), "wedding_guests.json")
        # Load existing guest data from file
        self.guests: List[Dict[str, Any]] = self.load_data()
        # Initialize relationships list from hard-coded constant
        self.relationships: List[str] = RELATIONSHIPS.copy()
        
        # Load PNG icons from Resources folder
        resources_path: str = os.path.join(os.path.dirname(__file__), "Resources")
        self.icon_search: Optional[ctk.CTkImage] = load_png_icon(
            os.path.join(resources_path, "magnifying-glass-solid-full.png"), 
            size=(18, 18), 
            color=COLORS["text_sub"]
        )
        # Trash icon for delete buttons on guest cards
        self.icon_delete: Optional[ctk.CTkImage] = load_png_icon(
            os.path.join(resources_path, "trash-can-solid-full.png"), 
            size=(16, 16), 
            color=COLORS["danger"]
        )
        # Dumpster icon for deleted view toggle button
        self.icon_dumpster: Optional[ctk.CTkImage] = load_png_icon(
            os.path.join(resources_path, "dumpster-solid-full.png"), 
            size=(16, 16), 
            color="#FFFFFF"  # White to be visible on red button background
        )
        self.icon_restore: Optional[ctk.CTkImage] = load_png_icon(
            os.path.join(resources_path, "arrow-rotate-left-solid-full.png"), 
            size=(16, 16), 
            color=COLORS["success"]  # Green to match outlined button style
        )
        self.icon_warning: Optional[ctk.CTkImage] = load_png_icon(
            os.path.join(resources_path, "exclamation-solid-full.png"), 
            size=(24, 24), 
            color=COLORS["warning"]
        )
        self.icon_phone: Optional[ctk.CTkImage] = load_png_icon(
            os.path.join(resources_path, "phone-solid-full.png"), 
            size=(14, 14), 
            color=COLORS["text_sub"]
        )
        self.icon_people: Optional[ctk.CTkImage] = load_png_icon(
            os.path.join(resources_path, "people-group-solid-full.png"), 
            size=(14, 14), 
            color=COLORS["text_sub"]
        )
        self.icon_tags: Optional[ctk.CTkImage] = load_png_icon(
            os.path.join(resources_path, "tags-solid-full.png"), 
            size=(14, 14), 
            color=COLORS["text_sub"]
        )
        self.icon_filter: Optional[ctk.CTkImage] = load_png_icon(
            os.path.join(resources_path, "filter-solid-full.png"), 
            size=(16, 16), 
            color=COLORS["text_main"]
        )
        self.icon_list: Optional[ctk.CTkImage] = load_png_icon(
            os.path.join(resources_path, "list-solid-full.png"), 
            size=(16, 16), 
            color="#FFFFFF"
        )
        self.icon_address_card: Optional[ctk.CTkImage] = load_png_icon(
            os.path.join(resources_path, "address-card-solid-full.png"), 
            size=(18, 18), 
            color="#FFFFFF"  # White to be visible on accent button background
        )
        # Larger address-card icon for the title
        self.icon_address_card_title: Optional[ctk.CTkImage] = load_png_icon(
            os.path.join(resources_path, "address-card-solid-full.png"), 
            size=(24, 24), 
            color=COLORS["accent"]  # Accent color to match title text
        )
        self.icon_xmark: Optional[ctk.CTkImage] = load_png_icon(
            os.path.join(resources_path, "xmark-solid-full.png"), 
            size=(16, 16), 
            color=COLORS["text_main"]  # For visibility on cancel button
        )

        # Layout Configuration
        # Configure grid to allow main area to expand
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # --- LEFT SIDEBAR (Input) ---
        # Create sidebar frame for input fields and controls
        self.sidebar: ctk.CTkFrame = ctk.CTkFrame(self, width=320, corner_radius=0, fg_color=COLORS["card_bg"], border_width=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        # Configure row 10 to expand, pushing content upward
        self.sidebar.grid_rowconfigure(10, weight=1)

        # Initialize sidebar components
        self.setup_sidebar()
        # Add view toggle button at bottom of sidebar
        self.setup_sidebar_view_toggle()

        # --- RIGHT MAIN AREA ---
        # Create main content area for dashboard, search, and guest list
        self.main_area: ctk.CTkFrame = ctk.CTkFrame(self, corner_radius=0, fg_color=COLORS["bg_dark"])
        self.main_area.grid(row=0, column=1, sticky="nsew", padx=30, pady=30)
        # Configure row 3 (guest list) to expand vertically
        self.main_area.grid_rowconfigure(3, weight=1)
        # Configure column 0 to expand horizontally
        self.main_area.grid_columnconfigure(0, weight=1)

        # Initialize main area components
        self.setup_dashboard()
        self.setup_search_bar()
        self.setup_guest_list_area()

        # View mode: normal or deleted
        # Tracks whether showing active guests or deleted guests
        self.view_mode: Literal["normal", "deleted"] = "normal"
        
        # Initial Data Load
        # Populate UI with loaded guest data
        self.refresh_ui()

    # ---------------- DATA HANDLING ----------------
    def load_data(self) -> List[Dict[str, Any]]:
        """
        Load guest data from JSON file.
        
        Returns:
            List of guest dictionaries. Returns empty list if file doesn't exist or on error.
            Each guest dict contains: id, name, rel, phone, additional, tags, status, deleted (optional)
        """
        if not os.path.exists(self.data_file):
            return []
        try:
            with open(self.data_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError, OSError) as e:
            # Return empty list if file doesn't exist, is invalid JSON, or can't be read
            return []

    def save_data(self) -> None:
        """
        Save guest data to JSON file and refresh UI.
        
        Persists all guest information including deleted guests (with deleted flag).
        """
        with open(self.data_file, 'w', encoding='utf-8') as f:
            json.dump(self.guests, f, indent=4)
        self.refresh_ui()

    # ---------------- UI SETUP ----------------
    def setup_sidebar(self) -> None:
        """
        Setup the left sidebar with input fields for adding new guests.
        
        Creates form fields for name, relationship, phone, tags, additional guests slider,
        RSVP status, and add button.
        """
        # Header
        # Title label for the sidebar section with icon
        title_frame: ctk.CTkFrame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        title_frame.grid(row=0, column=0, padx=30, pady=(40, 30), sticky="w")
        
        # Add address-card icon if available
        if self.icon_address_card_title:
            title_icon_label: ctk.CTkLabel = ctk.CTkLabel(title_frame, image=self.icon_address_card_title, text="")
            title_icon_label.image = self.icon_address_card_title  # Keep reference
            title_icon_label.pack(side="left", padx=(0, 10))
        
        lbl_title: ctk.CTkLabel = ctk.CTkLabel(title_frame, text="Add New Guest", 
                                 font=("Segoe UI", 22, "bold"), text_color=COLORS["accent"])
        lbl_title.pack(side="left")

        # Input Fields
        # Name input field for guest's full name
        self.entry_name: ctk.CTkEntry = self.create_input(1, "Full Name")
        
        # Relationship dropdown
        # Dropdown menu for selecting guest relationship category
        self.entry_rel_var: ctk.StringVar = ctk.StringVar(value=self.relationships[0] if self.relationships else "")
        self.entry_rel: ctk.CTkOptionMenu = ctk.CTkOptionMenu(self.sidebar, variable=self.entry_rel_var,
                                         values=self.relationships,
                                         fg_color=COLORS["input_bg"], button_color=COLORS["accent"],
                                         button_hover_color=COLORS["accent_hover"],
                                         text_color="#FFFFFF", dropdown_text_color="#FFFFFF",  # White text for both selected and dropdown items
                                         corner_radius=12, font=("Segoe UI", 14, "bold"))  # Bold to match sidebar labels
        self.entry_rel.grid(row=2, column=0, padx=30, pady=(0, 20), sticky="ew")

        # Phone number input field
        self.entry_phone: ctk.CTkEntry = self.create_input(3, "Phone Number")
        # Tags input field (comma-separated values)
        self.entry_tags: ctk.CTkEntry = self.create_input(4, "Tags (comma separated)")
        
        # Keyboard shortcuts
        # Bind Enter key to sidebar input fields to add guest when conditions are met
        # Lambda function passes the event to try_add_guest_on_enter for validation
        self.entry_name.bind("<Return>", lambda e: self.try_add_guest_on_enter(e))
        self.entry_phone.bind("<Return>", lambda e: self.try_add_guest_on_enter(e))
        self.entry_tags.bind("<Return>", lambda e: self.try_add_guest_on_enter(e))
        # Also bind to sidebar frame itself for focus detection
        self.sidebar.bind("<Return>", lambda e: self.try_add_guest_on_enter(e))

        # Additional Guests (Slider)
        # Label for additional guests slider (includes +1s and kids)
        lbl_guests: ctk.CTkLabel = ctk.CTkLabel(self.sidebar, text="Additional Guests (+1s, Kids)", 
                                 text_color="#FFFFFF", font=("Segoe UI", 14, "bold"))
        lbl_guests.grid(row=5, column=0, padx=30, pady=(0, 8), sticky="w")
        
        # Slider value variable and display label
        self.slider_guests_var: ctk.IntVar = ctk.IntVar(value=0)
        # Display current slider value
        self.lbl_slider_val: ctk.CTkLabel = ctk.CTkLabel(self.sidebar, text="0", font=("Segoe UI", 16, "bold"), 
                                          text_color="#FFFFFF")
        self.lbl_slider_val.grid(row=5, column=0, padx=30, pady=(0, 8), sticky="e")

        # Slider for selecting number of additional guests (0-10)
        self.slider_guests: ctk.CTkSlider = ctk.CTkSlider(self.sidebar, from_=0, to=10, number_of_steps=10, 
                                         variable=self.slider_guests_var, command=self.update_slider_label,
                                         button_color=COLORS["accent"], progress_color=COLORS["accent"],
                                         button_hover_color=COLORS["accent_hover"], corner_radius=6)
        self.slider_guests.grid(row=6, column=0, padx=30, pady=(0, 20), sticky="ew")

        # RSVP Status Selection
        # Label for RSVP status section
        lbl_status: ctk.CTkLabel = ctk.CTkLabel(self.sidebar, text="RSVP Status", 
                                 text_color="#FFFFFF", font=("Segoe UI", 14, "bold"))
        lbl_status.grid(row=7, column=0, padx=30, pady=(0, 8), sticky="w")
        # Segmented button for RSVP status (Unknown, Coming, Not Coming)
        # Set hover colors that match the status colors to avoid jarring color changes
        self.seg_status: ctk.CTkSegmentedButton = ctk.CTkSegmentedButton(self.sidebar, values=["Unknown", "Coming", "Not Coming"],
                                               selected_color=COLORS["status_unknown"], 
                                               selected_hover_color=COLORS["status_unknown"],  # Same as selected to prevent color change
                                               unselected_color=COLORS["input_bg"], unselected_hover_color=COLORS["border"],
                                               corner_radius=12, font=("Segoe UI", 13),
                                               command=self.update_status_color)
        # Set default status to "Unknown"
        self.seg_status.set("Unknown")
        self.seg_status.grid(row=8, column=0, padx=30, pady=(0, 30), sticky="ew")
        # Initialize with correct color for default status
        self.update_status_color("Unknown")

        # Add Button
        # Button to add new guest to the list
        btn_add: ctk.CTkButton = ctk.CTkButton(self.sidebar, text="Add to List", command=self.add_guest,
                                image=self.icon_address_card,
                                fg_color=COLORS["accent"], hover_color=COLORS["accent_hover"],
                                text_color="#FFFFFF", height=45, font=("Segoe UI", 15, "bold"),
                                corner_radius=12,
                                compound="left" if self.icon_address_card else "center")
        # Store icon reference to prevent garbage collection
        if self.icon_address_card:
            btn_add.image = self.icon_address_card
        btn_add.grid(row=9, column=0, padx=30, pady=15, sticky="ew")
        # Add tooltip for the add button explaining Enter key shortcut and conditions
        # Tooltip text explaining keyboard shortcut and validation requirements
        tooltip_text_add: str = ("Press Enter to add if conditions are met:\n"
                                 "• Name field has text\n"
                                 "• Phone field has text\n"
                                 "• Focus is on sidebar widget")
        self.add_tooltip(btn_add, tooltip_text_add)

    def setup_sidebar_view_toggle(self) -> None:
        """
        Setup the view toggle button at the bottom of the sidebar.
        
        Adds a button to toggle between normal and deleted view modes,
        positioned at the bottom left of the sidebar.
        """
        # View mode toggle button at bottom of sidebar
        # Add list icon if available
        view_toggle_text: str = "Normal View"
        view_toggle_image: Optional[ctk.CTkImage] = self.icon_list
        self.btn_view_toggle: ctk.CTkButton = ctk.CTkButton(self.sidebar, text=view_toggle_text, 
                                             image=view_toggle_image,
                                             fg_color=COLORS["accent"], hover_color=COLORS["accent_hover"],
                                             text_color="#FFFFFF", height=40,
                                             font=("Segoe UI", 13), corner_radius=12,
                                             command=self.toggle_view_mode,
                                             compound="left" if view_toggle_image else "center")
        # Store icon reference to prevent garbage collection
        if view_toggle_image:
            self.btn_view_toggle.image = view_toggle_image
        self.btn_view_toggle.grid(row=11, column=0, padx=30, pady=(0, 30), sticky="ew")
        # Add tooltip explaining the view toggle functionality
        # Tooltip text explaining view mode switching and restore capability
        view_tooltip_text: str = ("Toggle between Normal View and Deleted View.\n"
                                  "Deleted View shows guests that have been removed.\n"
                                  "You can restore deleted guests from Deleted View.")
        self.add_tooltip(self.btn_view_toggle, view_tooltip_text)

    def create_input(self, row: int, placeholder: str) -> ctk.CTkEntry:
        """
        Create a styled input entry field in the sidebar.
        
        Args:
            row: Grid row position for the entry field
            placeholder: Placeholder text to display in the field
            
        Returns:
            Configured CTkEntry widget
        """
        entry: ctk.CTkEntry = ctk.CTkEntry(self.sidebar, placeholder_text=placeholder, height=40,
                           fg_color=COLORS["input_bg"], border_color=COLORS["border"], 
                           text_color=COLORS["text_main"], corner_radius=12,
                           font=("Segoe UI", 14), border_width=1)
        entry.grid(row=row, column=0, padx=30, pady=(0, 20), sticky="ew")
        return entry

    def setup_dashboard(self) -> None:
        """
        Setup the dashboard with statistic cards at the top of the main area.
        
        Creates three stat cards: Total Headcount, Invitations Sent, and Visible in Filter.
        """
        # Dashboard Container
        # Frame containing statistic cards at the top of main area
        self.dash_frame: ctk.CTkFrame = ctk.CTkFrame(self.main_area, fg_color="transparent")
        self.dash_frame.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        # Configure columns to expand equally
        self.dash_frame.grid_columnconfigure((0,1,2), weight=1)

        # Stats Cards
        # Create three statistic cards with value labels for dynamic updates
        # All cards use stat_color_3 (cyan) for visual consistency
        # Card 1: Total headcount including additional guests (only counts "Coming" status)
        self.card_total: ctk.CTkLabel = self.create_stat_card(0, "Total Headcount", "0", COLORS["stat_color_3"], 
                                                subtitle="incl. kids & +1s")
        # Card 2: Number of invitations sent (active, non-deleted guests)
        self.card_groups: ctk.CTkLabel = self.create_stat_card(1, "Invitations Sent", "0", COLORS["stat_color_3"])
        # Card 3: Number of guests visible in current filter (shows filtered count)
        self.card_filtered: ctk.CTkLabel = self.create_stat_card(2, "Visible in Filter", "0", COLORS["stat_color_3"])

    def create_stat_card(self, col: int, title: str, value: str, color: str, subtitle: Optional[str] = None) -> ctk.CTkLabel:
        """
        Create a statistic card displaying a value and title.
        
        Args:
            col: Grid column position for the card
            title: Title text displayed below the value
            value: Numeric/string value to display (will be updated dynamically)
            color: Hex color code for the value text
            subtitle: Optional subtitle text to display under the title
            
        Returns:
            The value label widget (for updating text later)
        """
        # Create card frame with rounded corners
        frame: ctk.CTkFrame = ctk.CTkFrame(self.dash_frame, fg_color=COLORS["card_bg"], corner_radius=12,
                            border_width=0)
        frame.grid(row=0, column=col, padx=6, sticky="nsew")
        
        # Stat value display
        # Large, bold number showing the statistic value
        lbl_val: ctk.CTkLabel = ctk.CTkLabel(frame, text=value, font=("Segoe UI", 36, "bold"),
                              text_color=color)
        lbl_val.pack(pady=(15, 3))
        
        # Stat title label
        # Title text displayed below the value
        lbl_title: ctk.CTkLabel = ctk.CTkLabel(frame, text=title, font=("Segoe UI", 12, "bold"),
                                text_color="#FFFFFF")
        lbl_title.pack(pady=(0, 0))
        
        # Optional subtitle
        # Additional descriptive text (same size as title for consistency)
        if subtitle:
            lbl_subtitle: ctk.CTkLabel = ctk.CTkLabel(frame, text=subtitle, font=("Segoe UI", 12, "bold"),
                                       text_color="#FFFFFF")
            lbl_subtitle.pack(pady=(2, 15))
        else:
            # Adjust title padding if no subtitle
            lbl_title.pack_configure(pady=(0, 15))
        
        return lbl_val

    def setup_search_bar(self) -> None:
        """
        Setup the search bar and filter controls.
        
        Creates search input, view mode toggle (Normal/Deleted), filter toggle button,
        and initializes filter checkbox containers.
        """
        # Search and filter frame container
        self.search_frame: ctk.CTkFrame = ctk.CTkFrame(self.main_area, fg_color="transparent")
        self.search_frame.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        
        # Search input field with live filtering
        # Create a frame to hold search icon and entry field
        search_input_frame: ctk.CTkFrame = ctk.CTkFrame(self.search_frame, fg_color=COLORS["input_bg"], corner_radius=12)
        search_input_frame.pack(side="left", fill="x", expand=True, padx=(0, 10))
        
        # Add search icon if available
        # Store icon reference to prevent garbage collection
        if self.icon_search:
            search_icon_label: ctk.CTkLabel = ctk.CTkLabel(search_input_frame, image=self.icon_search, text="")
            search_icon_label.image = self.icon_search  # Keep reference
            search_icon_label.pack(side="left", padx=(12, 8), pady=10)
        
        # Text field for searching guests by name, tag, or status
        # Use same background color as parent frame to create seamless appearance
        self.entry_search: ctk.CTkEntry = ctk.CTkEntry(search_input_frame, placeholder_text="Search by Name, Tag, or Status...",
                                       fg_color=COLORS["input_bg"], border_color=COLORS["input_bg"],
                                       height=40, text_color=COLORS["text_main"], corner_radius=0,
                                       font=("Segoe UI", 14), border_width=0)
        self.entry_search.pack(side="left", fill="x", expand=True, padx=(0, 12))
        # Bind key release event for live search filtering
        self.entry_search.bind("<KeyRelease>", lambda e: self.refresh_ui())
        
        # Filter toggle button
        # Button to show/hide the filter panel
        self.filters_expanded: bool = False
        btn_filter_toggle: ctk.CTkButton = ctk.CTkButton(self.search_frame, text="Filters ▼", width=100,
                                         image=self.icon_filter,
                                         fg_color=COLORS["input_bg"], hover_color=COLORS["border"],
                                         text_color=COLORS["text_main"], height=40,
                                         font=("Segoe UI", 13), corner_radius=12,
                                         border_width=1, border_color=COLORS["border"],
                                         command=self.toggle_filters,
                                         compound="left" if self.icon_filter else "center")
        # Store icon reference to prevent garbage collection
        if self.icon_filter:
            btn_filter_toggle.image = self.icon_filter
        btn_filter_toggle.pack(side="right")
        self.btn_filter_toggle: ctk.CTkButton = btn_filter_toggle

        # Filter container for checkboxes (initially hidden)
        # Frame containing filter checkboxes for status, relationship, and tags
        self.filter_container: ctk.CTkFrame = ctk.CTkFrame(self.main_area, fg_color=COLORS["card_bg"], corner_radius=12)
        self.filter_container.grid(row=2, column=0, sticky="ew", pady=(0, 10))
        # Hide filter container by default
        self.filter_container.grid_remove()
        
        # Filter checkbox state dictionaries
        # Store BooleanVar instances for each filter checkbox to track selection state
        self.relationship_checkboxes: Dict[str, ctk.BooleanVar] = {}
        self.status_checkboxes: Dict[str, ctk.BooleanVar] = {}
        self.tag_checkboxes: Dict[str, ctk.BooleanVar] = {}
        
        # Initialize filter checkboxes with available options
        self.update_filter_checkboxes()

    def setup_guest_list_area(self) -> None:
        """
        Setup the scrollable area for displaying guest cards.
        
        Creates a scrollable frame that expands to fill available space.
        Guest cards will be dynamically added to this frame.
        """
        # Create scrollable frame for guest list
        # This frame expands to fill available vertical space and allows scrolling
        self.scroll_frame: ctk.CTkScrollableFrame = ctk.CTkScrollableFrame(self.main_area, fg_color="transparent")
        self.scroll_frame.grid(row=3, column=0, sticky="nsew")
    
    def toggle_view_mode(self) -> None:
        """
        Toggle between normal and deleted view modes.
        
        Switches between showing active guests (normal) and deleted guests (deleted).
        Updates button appearance and refreshes the UI.
        """
        if self.view_mode == "normal":
            self.view_mode = "deleted"
            self.btn_view_toggle.configure(text="Deleted View",
                                          image=self.icon_dumpster,
                                          fg_color=COLORS["danger"],  # Red for deleted view
                                          hover_color="#DC2626",  # Darker red on hover
                                          compound="left" if self.icon_dumpster else "center")
            # Store icon reference to prevent garbage collection
            if self.icon_dumpster:
                self.btn_view_toggle.image = self.icon_dumpster
        else:
            self.view_mode = "normal"
            self.btn_view_toggle.configure(text="Normal View",
                                          image=self.icon_list,
                                          fg_color=COLORS["accent"],
                                          hover_color=COLORS["accent_hover"],
                                          compound="left" if self.icon_list else "center")
            # Store icon reference to prevent garbage collection
            if self.icon_list:
                self.btn_view_toggle.image = self.icon_list
        self.refresh_ui()
    
    def toggle_filters(self) -> None:
        """
        Toggle filter section visibility.
        
        Shows or hides the collapsible filter panel with status, relationship, and tag checkboxes.
        Updates button text to indicate current state (▼ = collapsed, ▲ = expanded).
        """
        if self.filters_expanded:
            # Hide filter container
            self.filter_container.grid_remove()
            self.btn_filter_toggle.configure(text="Filters ▼")
            self.filters_expanded = False
        else:
            # Show filter container
            self.filter_container.grid()
            self.btn_filter_toggle.configure(text="Filters ▲")
            self.filters_expanded = True
    
    def update_filter_checkboxes(self) -> None:
        """
        Update filter checkboxes dynamically based on available data.
        
        Extracts unique relationships and tags from non-deleted guests and creates
        checkbox filters. Preserves checkbox states when updating.
        Only includes non-deleted guests in filter options.
        """
        # Reset relationships to hard-coded constant
        # Ensure relationships list matches the predefined constant
        self.relationships = RELATIONSHIPS.copy()
        
        # Get unique relationships from predefined list (hard-coded constant)
        relationships_from_file: set[str] = set(self.relationships)
        
        # Also get unique relationships from existing guests (includes any legacy entries not in constant)
        # Only include non-deleted guests when building filter options
        for guest in self.guests:
            if not guest.get("deleted", False):
                if guest.get("rel") and guest["rel"].strip():
                    relationships_from_file.add(guest["rel"].strip())
        
        # Sort relationships alphabetically for consistent display
        relationships: List[str] = sorted(list(relationships_from_file))
        
        # Get unique tags from all guests (only non-deleted)
        # Extract all unique tags from guest entries
        tags_set: set[str] = set()
        for guest in self.guests:
            if not guest.get("deleted", False):
                if guest.get("tags") and guest["tags"].strip():
                    # Split comma-separated tags and strip whitespace
                    guest_tags: List[str] = [tag.strip() for tag in guest["tags"].split(",")]
                    # Add non-empty tags to the set
                    tags_set.update([tag for tag in guest_tags if tag])
        
        # Sort tags alphabetically for consistent display
        tags: List[str] = sorted(list(tags_set))
        
        # Check if relationships or tags have changed
        # Only rebuild checkboxes if the available options have changed to preserve user selections
        current_rels: set[str] = set(self.relationship_checkboxes.keys())
        current_tags: set[str] = set(self.tag_checkboxes.keys())
        if current_rels == set(relationships) and current_tags == set(tags) and len(self.status_checkboxes) > 0:
            # Update dropdown values in case relationships changed
            # Ensure sidebar dropdown matches current relationships list
            try:
                current_dropdown_values: List[str] = list(self.entry_rel.cget("values"))
                if current_dropdown_values != self.relationships:
                    self.entry_rel.configure(values=self.relationships)
            except (AttributeError, TclError):
                # Silently handle widget configuration errors (widget may not exist or be destroyed)
                pass
            # No need to rebuild checkboxes if nothing changed
            return
        
        # Save current checkbox states before clearing
        # Preserve user's filter selections when rebuilding checkboxes
        saved_status_states: Dict[str, bool] = {status: var.get() for status, var in self.status_checkboxes.items()}
        saved_rel_states: Dict[str, bool] = {rel: var.get() for rel, var in self.relationship_checkboxes.items()}
        saved_tag_states: Dict[str, bool] = {tag: var.get() for tag, var in self.tag_checkboxes.items()}
        
        # Clear existing checkboxes
        # Remove all widgets from filter container before rebuilding
        for widget in self.filter_container.winfo_children():
            widget.destroy()
        
        # Reset checkbox dictionaries
        self.relationship_checkboxes = {}
        self.status_checkboxes = {}
        self.tag_checkboxes = {}
        
        # Update dropdown values
        # Ensure sidebar dropdown matches current relationships list
        self.entry_rel.configure(values=self.relationships)
        
        # Show placeholder when no data available
        if not relationships and not tags and len(self.guests) == 0:
            ctk.CTkLabel(self.filter_container, text="No filters available yet. Add guests to see filters.",
                        text_color=COLORS["text_sub"], font=("Segoe UI", 12)).pack(pady=15)
            return
        
        # Filter section header
        header: ctk.CTkLabel = ctk.CTkLabel(self.filter_container, text="Filters", 
                             font=("Segoe UI", 15, "bold"), text_color=COLORS["text_main"])
        header.pack(anchor="w", padx=15, pady=(12, 8))
        
        # Status filters section
        # Frame containing RSVP status filter checkboxes
        status_frame: ctk.CTkFrame = ctk.CTkFrame(self.filter_container, fg_color="transparent")
        status_frame.pack(fill="x", padx=15, pady=(0, 8))
        
        # Status filter label
        ctk.CTkLabel(status_frame, text="Status:", 
                    font=("Segoe UI", 12, "bold"), text_color=COLORS["text_sub"]).pack(side="left", padx=(0, 8))
        
        # Create checkboxes for each RSVP status
        # Restore previous selection state if available
        for status in ["Coming", "Unknown", "Not Coming"]:
            var: ctk.BooleanVar = ctk.BooleanVar(value=saved_status_states.get(status, False))
            checkbox: ctk.CTkCheckBox = ctk.CTkCheckBox(status_frame, text=status, variable=var,
                                      font=("Segoe UI", 11), text_color=COLORS["text_main"],
                                      fg_color=COLORS["accent"], hover_color=COLORS["accent_hover"],
                                      checkmark_color=COLORS["bg_dark"],
                                      command=lambda: self.refresh_ui())
            checkbox.pack(side="left", padx=6)
            self.status_checkboxes[status] = var
        
        # Relationship filters - split into three rows: Ilan's, Luda's, and Other
        # Organize relationship filters by category for better UI organization
        if relationships:
            # Separate relationships into categories
            # Filter relationships starting with "Ilan's"
            ilans_rels: List[str] = [rel for rel in relationships if rel.startswith("Ilan's")]
            # Filter relationships starting with "Luda's"
            ludas_rels: List[str] = [rel for rel in relationships if rel.startswith("Luda's")]
            # All other relationships that don't start with "Ilan's" or "Luda's"
            other_rels: List[str] = [rel for rel in relationships if not rel.startswith("Ilan's") and not rel.startswith("Luda's")]
            
            # Ilan's relationships row
            if ilans_rels:
                ilans_frame: ctk.CTkFrame = ctk.CTkFrame(self.filter_container, fg_color="transparent")
                ilans_frame.pack(fill="x", padx=15, pady=(0, 8))
                
                ctk.CTkLabel(ilans_frame, text="Ilan's Relations:", 
                            font=("Segoe UI", 12, "bold"), text_color=COLORS["text_sub"]).pack(side="left", padx=(0, 8))
                
                ilans_checkbox_frame: ctk.CTkFrame = ctk.CTkFrame(ilans_frame, fg_color="transparent")
                ilans_checkbox_frame.pack(side="left", fill="x", expand=True)
                
                for rel in ilans_rels:
                    var: ctk.BooleanVar = ctk.BooleanVar(value=saved_rel_states.get(rel, False))
                    checkbox: ctk.CTkCheckBox = ctk.CTkCheckBox(ilans_checkbox_frame, text=rel, variable=var,
                                              font=("Segoe UI", 11), text_color=COLORS["text_main"],
                                              fg_color=COLORS["accent"], hover_color=COLORS["accent_hover"],
                                              checkmark_color=COLORS["bg_dark"],
                                              command=lambda: self.refresh_ui())
                    checkbox.pack(side="left", padx=6, pady=1)
                    self.relationship_checkboxes[rel] = var
            
            # Luda's relationships row
            if ludas_rels:
                ludas_frame: ctk.CTkFrame = ctk.CTkFrame(self.filter_container, fg_color="transparent")
                ludas_frame.pack(fill="x", padx=15, pady=(0, 8))
                
                ctk.CTkLabel(ludas_frame, text="Luda's Relations:", 
                            font=("Segoe UI", 12, "bold"), text_color=COLORS["text_sub"]).pack(side="left", padx=(0, 8))
                
                ludas_checkbox_frame: ctk.CTkFrame = ctk.CTkFrame(ludas_frame, fg_color="transparent")
                ludas_checkbox_frame.pack(side="left", fill="x", expand=True)
                
                for rel in ludas_rels:
                    var: ctk.BooleanVar = ctk.BooleanVar(value=saved_rel_states.get(rel, False))
                    checkbox: ctk.CTkCheckBox = ctk.CTkCheckBox(ludas_checkbox_frame, text=rel, variable=var,
                                              font=("Segoe UI", 11), text_color=COLORS["text_main"],
                                              fg_color=COLORS["accent"], hover_color=COLORS["accent_hover"],
                                              checkmark_color=COLORS["bg_dark"],
                                              command=lambda: self.refresh_ui())
                    checkbox.pack(side="left", padx=6, pady=1)
                    self.relationship_checkboxes[rel] = var
            
            # Other relationships row
            if other_rels:
                other_frame: ctk.CTkFrame = ctk.CTkFrame(self.filter_container, fg_color="transparent")
                other_frame.pack(fill="x", padx=15, pady=(0, 8))
                
                ctk.CTkLabel(other_frame, text="Other Relations:", 
                            font=("Segoe UI", 12, "bold"), text_color=COLORS["text_sub"]).pack(side="left", padx=(0, 8))
                
                other_checkbox_frame: ctk.CTkFrame = ctk.CTkFrame(other_frame, fg_color="transparent")
                other_checkbox_frame.pack(side="left", fill="x", expand=True)
                
                for rel in other_rels:
                    var: ctk.BooleanVar = ctk.BooleanVar(value=saved_rel_states.get(rel, False))
                    checkbox: ctk.CTkCheckBox = ctk.CTkCheckBox(other_checkbox_frame, text=rel, variable=var,
                                              font=("Segoe UI", 11), text_color=COLORS["text_main"],
                                              fg_color=COLORS["accent"], hover_color=COLORS["accent_hover"],
                                              checkmark_color=COLORS["bg_dark"],
                                              command=lambda: self.refresh_ui())
                    checkbox.pack(side="left", padx=6, pady=1)
                    self.relationship_checkboxes[rel] = var
        
        # Tag filters section
        # Frame containing tag filter checkboxes with dynamic wrapping
        if tags:
            tag_frame: ctk.CTkFrame = ctk.CTkFrame(self.filter_container, fg_color="transparent")
            tag_frame.pack(fill="x", padx=15, pady=(0, 12))
            
            # Tag filter label
            tag_label: ctk.CTkLabel = ctk.CTkLabel(tag_frame, text="Tags:", 
                        font=("Segoe UI", 12, "bold"), text_color=COLORS["text_sub"])
            tag_label.pack(side="left", padx=(0, 8))
            
            # Container for tag checkboxes with wrapping support
            # Use a frame that will contain multiple rows as needed
            tag_checkbox_container: ctk.CTkFrame = ctk.CTkFrame(tag_frame, fg_color="transparent")
            tag_checkbox_container.pack(side="left", fill="x", expand=True)
            
            # Update the window to get accurate width measurements
            self.update_idletasks()
            
            # Calculate available width for tags
            # Get the actual width of the tag_frame and subtract label width and padding
            tag_frame.update_idletasks()
            frame_width: int = tag_frame.winfo_width()
            if frame_width < 100:  # Fallback if widget not yet rendered (width not calculated)
                # Use main_area width as fallback (approximate)
                main_width: int = self.main_area.winfo_width()
                if main_width > 100:
                    frame_width = main_width - 60  # Account for main_area padding
                else:
                    frame_width = 800  # Final fallback for very small windows
            # Subtract: label width (~60px), label padding (8px), container padding (15px each side = 30px)
            available_width: int = max(200, frame_width - 60 - 8 - 30)  # Ensure minimum width of 200px
            
            # Wrapping layout variables
            current_row: Optional[ctk.CTkFrame] = None
            current_row_width: int = 0
            base_spacing: int = 3
            spacing_factor: float = 0.25  # Pixels per character for dynamic spacing
            checkbox_base_width: int = 30  # Base width for checkbox (checkbox itself)
            char_width: float = 6.5  # Approximate width per character for font size 11
            
            # Create checkboxes for each tag with dynamic wrapping
            # Restore previous selection state if available
            previous_tag_length: int = 0
            for tag in tags:
                var: ctk.BooleanVar = ctk.BooleanVar(value=saved_tag_states.get(tag, False))
                
                # Calculate checkbox width (approximate)
                tag_text_width: float = len(tag) * char_width
                checkbox_width: int = int(checkbox_base_width + tag_text_width)
                
                # Calculate dynamic spacing based on previous tag length
                # No spacing at the start of a row
                dynamic_spacing: int = 0
                if current_row is not None:
                    dynamic_spacing = base_spacing + int(previous_tag_length * spacing_factor)
                
                # Check if we need a new row
                # Account for spacing and checkbox width to prevent overflow
                space_needed: int = dynamic_spacing + checkbox_width
                if current_row is None or (current_row_width + space_needed) > available_width:
                    # Create new row when current row would overflow
                    current_row = ctk.CTkFrame(tag_checkbox_container, fg_color="transparent")
                    current_row.pack(fill="x", pady=(0, 2))  # Small vertical spacing between rows
                    current_row_width = 0
                    dynamic_spacing = 0  # Reset spacing at start of new row
                    space_needed = checkbox_width  # Only checkbox width for first item in row (no leading spacing)
                
                # Create checkbox
                checkbox: ctk.CTkCheckBox = ctk.CTkCheckBox(current_row, text=tag, variable=var,
                                          font=("Segoe UI", 11), text_color=COLORS["text_main"],
                                          fg_color=COLORS["accent"], hover_color=COLORS["accent_hover"],
                                          checkmark_color=COLORS["bg_dark"],
                                          command=lambda: self.refresh_ui())
                checkbox.pack(side="left", padx=(dynamic_spacing, 0), pady=1)
                self.tag_checkboxes[tag] = var
                
                # Update tracking variables
                current_row_width += space_needed
                previous_tag_length = len(tag)

    # ---------------- LOGIC & HELPERS ----------------
    def add_tooltip(self, widget: ctk.CTkBaseClass, text: str) -> None:
        """
        Add a tooltip to a widget that appears after 0.5 seconds of hovering.
        
        Creates a tooltip window that displays helpful information when the user
        hovers over a widget for more than half a second. The tooltip automatically
        positions itself above the widget and ensures it stays within screen bounds.
        Tooltips are hidden when the mouse leaves the widget or when the widget is clicked.
        
        Args:
            widget: The widget to attach the tooltip to (must be a CustomTkinter widget)
            text: The tooltip text to display (supports multi-line text with \\n)
            
        Returns:
            None
        """
        # Tooltip window reference (created when shown, destroyed when hidden)
        tooltip_window: Optional[ctk.CTkToplevel] = None
        # Scheduled tooltip ID (used to cancel delayed tooltip creation)
        tooltip_id: Optional[str] = None
        
        def show_tooltip(event: Event) -> None:
            """
            Show tooltip after delay when mouse enters widget.
            
            Args:
                event: Mouse enter event (not used but required by bind)
            """
            nonlocal tooltip_window, tooltip_id
            
            def create_tooltip() -> None:
                """
                Create and display the tooltip window.
                
                Calculates widget position, creates a top-level window with the tooltip text,
                positions it above the widget, and ensures it stays within screen bounds.
                """
                nonlocal tooltip_window
                if tooltip_window is not None:
                    return  # Already showing, don't create duplicate
                
                widget.update_idletasks()
                x: int = widget.winfo_rootx() + widget.winfo_width() // 2
                y: int = widget.winfo_rooty() + widget.winfo_height() + 5
                
                tooltip_window = ctk.CTkToplevel(self)
                tooltip_window.overrideredirect(True)
                tooltip_window.configure(fg_color=COLORS["tooltip_bg"])
                tooltip_window.attributes("-topmost", True)
                
                label_padding: int = 16
                max_tooltip_width: int = 400
                
                label: ctk.CTkLabel = ctk.CTkLabel(tooltip_window, text=text,
                                                  font=("Segoe UI", 14),
                                                  text_color=COLORS["text_main"],
                                                  fg_color=COLORS["tooltip_bg"],
                                                  corner_radius=6,
                                                  padx=label_padding, pady=2,
                                                  justify="left",
                                                  anchor="w")
                label.pack()
                
                tooltip_window.update_idletasks()
                label_width: int = label.winfo_reqwidth()
                
                if label_width > max_tooltip_width:
                    label.configure(wraplength=max_tooltip_width - (label_padding * 2))
                    tooltip_window.update_idletasks()
                    label_width = label.winfo_reqwidth()
                
                tooltip_width: int = label_width
                tooltip_height: int = tooltip_window.winfo_height()
                
                min_width: int = 200
                if tooltip_width < min_width:
                    tooltip_width = min_width
                
                tooltip_window.configure(width=tooltip_width)
                tooltip_window.update_idletasks()
                tooltip_height = tooltip_window.winfo_height()
                
                x = x - tooltip_width // 2
                
                screen_width: int = self.winfo_screenwidth()
                screen_height: int = self.winfo_screenheight()
                if x < 0:
                    x = 10
                elif x + tooltip_width > screen_width:
                    x = screen_width - tooltip_width - 10
                if y + tooltip_height > screen_height:
                    y = widget.winfo_rooty() - tooltip_height - 5
                
                tooltip_window.geometry(f"{tooltip_width}x{tooltip_height}+{x}+{y}")
                tooltip_window.lift()
            
            tooltip_id = widget.after(500, create_tooltip)
        
        def hide_tooltip(event: Event) -> None:
            """
            Hide tooltip when mouse leaves widget or widget is clicked.
            
            Cancels any pending tooltip creation and destroys the tooltip window
            if it's currently displayed.
            
            Args:
                event: Mouse leave or button press event (not used but required by bind)
            """
            nonlocal tooltip_window, tooltip_id
            
            if tooltip_id:
                widget.after_cancel(tooltip_id)
                tooltip_id = None
            
            if tooltip_window:
                tooltip_window.destroy()
                tooltip_window = None
        
        widget.bind("<Enter>", show_tooltip)
        widget.bind("<Leave>", hide_tooltip)
        widget.bind("<ButtonPress>", hide_tooltip)
    
    def add_tooltip_to_widget(self, widget: ctk.CTkBaseClass, text: str, parent_window: ctk.CTkToplevel) -> None:
        """
        Add a tooltip to a widget in a dialog window that appears after 0.5 seconds of hovering.
        
        Similar to add_tooltip() but designed for widgets within dialog windows (CTkToplevel).
        The tooltip is created as a child of the parent dialog window rather than the main window.
        This ensures proper window hierarchy and cleanup when the dialog is closed.
        
        Args:
            widget: The widget to attach the tooltip to (must be a CustomTkinter widget)
            text: The tooltip text to display (supports multi-line text with \\n)
            parent_window: The parent dialog window (CTkToplevel) for the tooltip
            
        Returns:
            None
        """
        # Tooltip window reference (created when shown, destroyed when hidden)
        tooltip_window: Optional[ctk.CTkToplevel] = None
        # Scheduled tooltip ID (used to cancel delayed tooltip creation)
        tooltip_id: Optional[str] = None
        
        def show_tooltip(event: Event) -> None:
            """
            Show tooltip after delay when mouse enters widget.
            
            Args:
                event: Mouse enter event (not used but required by bind)
            """
            nonlocal tooltip_window, tooltip_id
            
            def create_tooltip() -> None:
                """
                Create and display the tooltip window.
                
                Calculates widget position, creates a top-level window with the tooltip text,
                positions it above the widget, and ensures it stays within screen bounds.
                Uses parent_window as the parent to maintain proper window hierarchy.
                """
                nonlocal tooltip_window
                if tooltip_window is not None:
                    return  # Already showing, don't create duplicate
                
                widget.update_idletasks()
                x: int = widget.winfo_rootx() + widget.winfo_width() // 2
                y: int = widget.winfo_rooty() + widget.winfo_height() + 5
                
                tooltip_window = ctk.CTkToplevel(parent_window)
                tooltip_window.overrideredirect(True)
                tooltip_window.configure(fg_color=COLORS["tooltip_bg"])
                tooltip_window.attributes("-topmost", True)
                
                label_padding: int = 16
                max_tooltip_width: int = 400
                
                label: ctk.CTkLabel = ctk.CTkLabel(tooltip_window, text=text,
                                                  font=("Segoe UI", 14),
                                                  text_color=COLORS["text_main"],
                                                  fg_color=COLORS["tooltip_bg"],
                                                  corner_radius=6,
                                                  padx=label_padding, pady=2,
                                                  justify="left")
                label.pack()
                
                tooltip_window.update_idletasks()
                label_width: int = label.winfo_reqwidth()
                
                if label_width > max_tooltip_width:
                    label.configure(wraplength=max_tooltip_width - (label_padding * 2))
                    tooltip_window.update_idletasks()
                    label_width = label.winfo_reqwidth()
                
                tooltip_width: int = label_width
                tooltip_height: int = tooltip_window.winfo_height()
                
                min_width: int = 200
                if tooltip_width < min_width:
                    tooltip_width = min_width
                
                tooltip_window.configure(width=tooltip_width)
                tooltip_window.update_idletasks()
                tooltip_height = tooltip_window.winfo_height()
                
                x = x - tooltip_width // 2
                
                screen_width: int = parent_window.winfo_screenwidth()
                screen_height: int = parent_window.winfo_screenheight()
                if x < 0:
                    x = 10
                elif x + tooltip_width > screen_width:
                    x = screen_width - tooltip_width - 10
                if y + tooltip_height > screen_height:
                    y = widget.winfo_rooty() - tooltip_height - 5
                
                tooltip_window.geometry(f"{tooltip_width}x{tooltip_height}+{x}+{y}")
                tooltip_window.lift()
            
            tooltip_id = widget.after(500, create_tooltip)
        
        def hide_tooltip(event: Event) -> None:
            """
            Hide tooltip when mouse leaves widget or widget is clicked.
            
            Cancels any pending tooltip creation and destroys the tooltip window
            if it's currently displayed.
            
            Args:
                event: Mouse leave or button press event (not used but required by bind)
            """
            nonlocal tooltip_window, tooltip_id
            
            if tooltip_id:
                widget.after_cancel(tooltip_id)
                tooltip_id = None
            
            if tooltip_window:
                tooltip_window.destroy()
                tooltip_window = None
        
        widget.bind("<Enter>", show_tooltip)
        widget.bind("<Leave>", hide_tooltip)
        widget.bind("<ButtonPress>", hide_tooltip)
    
    def update_slider_label(self, value: float) -> None:
        """
        Update the slider value label when slider is moved.
        
        Args:
            value: Current slider value (float, will be converted to int)
        """
        self.lbl_slider_val.configure(text=str(int(value)))
    
    def update_status_color(self, value: str) -> None:
        """
        Update segmented button color based on selected status.
        
        Changes the selected button color and hover color to match the status:
        - Unknown: Purple
        - Coming: Green
        - Not Coming: Red
        
        Args:
            value: Selected status string ("Unknown", "Coming", or "Not Coming")
        """
        status_colors: Dict[str, str] = {
            "Unknown": COLORS["status_unknown"],  # Purple
            "Coming": COLORS["status_coming"],    # Green
            "Not Coming": COLORS["status_not_coming"]  # Red
        }
        # Hover colors that are slightly brighter versions of the status colors
        hover_colors: Dict[str, str] = {
            "Unknown": "#A78BFA",  # Brighter purple
            "Coming": "#34D399",   # Brighter green
            "Not Coming": "#F87171"  # Brighter red
        }
        if value in status_colors:
            self.seg_status.configure(
                selected_color=status_colors[value],
                selected_hover_color=hover_colors[value]  # Update hover to match status color
            )

    def try_add_guest_on_enter(self, event: Event) -> None:
        """
        Attempt to add guest when Enter key is pressed in sidebar.
        
        Only adds guest if:
        1. Name field has text
        2. Phone field has text
        3. Focus is on a sidebar widget (name, phone, tags, or sidebar itself)
        
        Args:
            event: Keyboard event from Enter key press
        """
        # Get focused widget
        focused_widget: Optional[ctk.CTkBaseClass] = self.focus_get()
        
        # Check if focus is on sidebar or any of its children
        is_in_sidebar: bool = False
        if focused_widget:
            # Check if widget is the sidebar itself or one of its children
            widget_path: List[Any] = []
            parent: Optional[Any] = focused_widget
            while parent:
                widget_path.append(parent)
                try:
                    parent = parent.master
                except AttributeError:
                    # Reached root widget or widget has no master attribute
                    break
            
            # Check if sidebar is in the widget hierarchy
            for widget in widget_path:
                if widget == self.sidebar or widget in [self.entry_name, self.entry_phone, self.entry_tags, self.entry_rel]:
                    is_in_sidebar = True
                    break
        
        # Check if name and phone have values
        name: str = self.entry_name.get().strip()
        phone: str = self.entry_phone.get().strip()
        
        # Only add if all conditions are met
        if is_in_sidebar and name and phone:
            self.add_guest()
    
    def add_guest(self) -> None:
        """
        Add a new guest to the list.
        
        Validates input (requires name), checks for duplicate phone numbers,
        creates guest dictionary, saves to file, and resets form fields.
        Shows duplicate dialog if phone number already exists (non-deleted guests only).
        """
        name: str = self.entry_name.get()
        if not name: 
            return

        phone: str = self.entry_phone.get().strip()
        
        # Check for duplicate phone number (only check non-deleted guests)
        if phone:
            duplicate: Optional[Dict[str, Any]] = None
            for guest in self.guests:
                if not guest.get("deleted", False) and guest.get("phone", "").strip() == phone:
                    duplicate = guest
                    break
            
            if duplicate:
                # Show duplicate confirmation dialog
                if not self.show_duplicate_dialog(duplicate, name):
                    return  # User cancelled

        guest: Dict[str, Any] = {
            "id": int(datetime.now().timestamp() * 1000),  # Simple unique ID based on timestamp
            "name": name,
            "rel": self.entry_rel_var.get(),
            "phone": phone,
            "additional": int(self.slider_guests.get()),
            "tags": self.entry_tags.get(),
            "status": self.seg_status.get(),
            "deleted": False  # New guests are not deleted
        }
        
        self.guests.append(guest)
        self.save_data()
        self.update_filter_checkboxes()
        
        # Reset Inputs
        self.entry_name.delete(0, 'end')
        self.entry_rel_var.set(self.relationships[0] if self.relationships else "")
        self.entry_phone.delete(0, 'end')
        self.entry_tags.delete(0, 'end')
        self.slider_guests.set(0)
        self.update_slider_label(0)
        self.entry_name.focus()
    
    def show_duplicate_dialog(self, existing_guest: Dict[str, Any], new_name: str) -> bool:
        """
        Show duplicate phone number confirmation dialog.
        
        Displays a modal dialog with existing guest details when a duplicate phone
        number is detected. User can choose to add anyway or cancel.
        
        Args:
            existing_guest: Dictionary containing the existing guest's information
            new_name: Name of the guest being added (to show in dialog)
            
        Returns:
            True if user confirms to add anyway, False if cancelled
        """
        dialog: ctk.CTkToplevel = ctk.CTkToplevel(self)
        dialog.title("Duplicate Phone Number")
        dialog.geometry("500x500")
        dialog.configure(fg_color=COLORS["bg_dark"])
        dialog.transient(self)
        dialog.grab_set()
        
        # Center the dialog on screen
        dialog.update_idletasks()
        x: int = (dialog.winfo_screenwidth() // 2) - (500 // 2)
        y: int = (dialog.winfo_screenheight() // 2) - (500 // 2)
        dialog.geometry(f"500x500+{x}+{y}")
        
        # Main container with scrollable frame
        scrollable_main: ctk.CTkScrollableFrame = ctk.CTkScrollableFrame(dialog, fg_color="transparent")
        scrollable_main.pack(fill="both", expand=True, padx=30, pady=30)
        
        # Main container
        main_frame: ctk.CTkFrame = ctk.CTkFrame(scrollable_main, fg_color="transparent")
        main_frame.pack(fill="both", expand=True)
        
        # Warning icon and title
        title_frame: ctk.CTkFrame = ctk.CTkFrame(main_frame, fg_color="transparent")
        title_frame.pack(fill="x", pady=(0, 20))
        
        # Warning icon and title frame
        warning_header_frame: ctk.CTkFrame = ctk.CTkFrame(title_frame, fg_color="transparent")
        warning_header_frame.pack()
        
        # Add warning icon if available
        # Store icon reference to prevent garbage collection
        if self.icon_warning:
            warning_icon_label: ctk.CTkLabel = ctk.CTkLabel(warning_header_frame, image=self.icon_warning, text="")
            warning_icon_label.image = self.icon_warning  # Keep reference
            warning_icon_label.pack(side="left", padx=(0, 10))
        
        # Warning title for duplicate phone number dialog
        ctk.CTkLabel(warning_header_frame, text="Duplicate Phone Number Detected", 
                    font=("Segoe UI", 20, "bold"), text_color=COLORS["warning"]).pack(side="left")
        
        ctk.CTkLabel(title_frame, text="This phone number already exists in your guest list.",
                    font=("Segoe UI", 13), text_color=COLORS["text_sub"]).pack(pady=(8, 0))
        
        # Existing guest card showing duplicate details
        existing_is_deleted: bool = existing_guest.get("deleted", False)
        card_bg_color: str = COLORS["input_bg"] if existing_is_deleted else COLORS["card_bg"]
        card_frame: ctk.CTkFrame = ctk.CTkFrame(main_frame, fg_color=card_bg_color, corner_radius=14)
        card_frame.pack(fill="x", pady=(0, 15))
        
        # Status strip - determine color based on RSVP status
        status_color: str = COLORS["status_unknown"]  # Purple for Unknown
        if existing_guest["status"] == "Coming": 
            status_color = COLORS["status_coming"]  # Green
        if existing_guest["status"] == "Not Coming": 
            status_color = COLORS["status_not_coming"]  # Red
        
        strip: ctk.CTkFrame = ctk.CTkFrame(card_frame, width=4, fg_color=status_color, corner_radius=0)
        strip.pack(side="left", fill="y", padx=(0, 12))
        
        info_frame: ctk.CTkFrame = ctk.CTkFrame(card_frame, fg_color="transparent")
        info_frame.pack(side="left", fill="x", expand=True, pady=12, padx=(0, 12))
        
        # Guest details
        name_display: str = existing_guest["name"]
        if existing_is_deleted:
            name_display = f"{name_display} (DELETED)"  # Show deleted status
        
        ctk.CTkLabel(info_frame, text=name_display, 
                    font=("Segoe UI", 16, "bold"), text_color=COLORS["text_main"] if not existing_is_deleted else COLORS["text_sub"]).pack(anchor="w")
        
        total_ppl: int = 1 + existing_guest.get("additional", 0)
        status_text: str = f"• {total_ppl} Person(s) • {existing_guest['status']}"
        if existing_is_deleted:
            status_text += " • DELETED"
        ctk.CTkLabel(info_frame, text=status_text, 
                    font=("Segoe UI", 12), text_color=COLORS["text_sub"]).pack(anchor="w", pady=(3, 0))
        
        # Format guest contact details with phone, relationship, and tags
        # Create frame for phone icon and text
        phone_frame: ctk.CTkFrame = ctk.CTkFrame(info_frame, fg_color="transparent")
        phone_frame.pack(anchor="w", pady=(3, 0))
        
        # Add phone icon if available
        # Store icon reference to prevent garbage collection
        if self.icon_phone:
            phone_icon_label: ctk.CTkLabel = ctk.CTkLabel(phone_frame, image=self.icon_phone, text="")
            phone_icon_label.image = self.icon_phone  # Keep reference
            phone_icon_label.pack(side="left", padx=(0, 6))
        
        details_text: str = f"{existing_guest.get('phone', 'N/A')}"
        if existing_guest.get('rel'):
            details_text += f"  |  {existing_guest['rel']}"
        if existing_guest.get('tags'):
            details_text += f"  |  Tags: {existing_guest['tags']}"
        
        ctk.CTkLabel(phone_frame, text=details_text, 
                    font=("Segoe UI", 11), text_color=COLORS["text_sub"]).pack(side="left")
        
        # New entry info
        new_frame: ctk.CTkFrame = ctk.CTkFrame(main_frame, fg_color="transparent")
        new_frame.pack(fill="x", pady=(0, 15))
        
        ctk.CTkLabel(new_frame, text=f"You are trying to add: {new_name}", 
                    font=("Segoe UI", 12, "bold"), text_color=COLORS["text_main"]).pack()
        
        ctk.CTkLabel(new_frame, text="Do you want to add this entry anyway?", 
                    font=("Segoe UI", 11), text_color=COLORS["text_sub"]).pack(pady=(3, 0))
        
        # Buttons - pack to main_frame directly (not scrollable area) so they're always visible
        button_frame: ctk.CTkFrame = ctk.CTkFrame(dialog, fg_color="transparent")
        button_frame.pack(fill="x", padx=30, pady=(0, 30))
        
        # Use list to allow modification in nested function (closure workaround)
        result: List[bool] = [False]
        
        def confirm() -> None:
            """User confirms to add duplicate entry anyway."""
            result[0] = True
            dialog.destroy()
        
        def cancel() -> None:
            """User cancels adding duplicate entry."""
            result[0] = False
            dialog.destroy()
        
        btn_confirm: ctk.CTkButton = ctk.CTkButton(button_frame, text="Add Anyway", command=confirm,
                                   image=self.icon_address_card,
                                   fg_color=COLORS["accent"], hover_color=COLORS["accent_hover"],
                                   text_color="#FFFFFF", height=40, font=("Segoe UI", 14, "bold"),
                                   corner_radius=12,
                                   compound="left" if self.icon_address_card else "center")
        # Store icon reference to prevent garbage collection
        if self.icon_address_card:
            btn_confirm.image = self.icon_address_card
        btn_confirm.pack(side="left", expand=True, padx=(0, 10))
        # Add tooltip explaining Enter key shortcut and conditions
        # Tooltip text explaining keyboard shortcut in sidebar and validation requirements
        tooltip_text: str = ("Press Enter in sidebar to add if conditions are met:\n"
                            "• Name field has text\n"
                            "• Phone field has text\n"
                            "• Focus is on sidebar widget")
        self.add_tooltip_to_widget(btn_confirm, tooltip_text, dialog)
        
        btn_cancel: ctk.CTkButton = ctk.CTkButton(button_frame, text="Cancel", command=cancel,
                                  image=self.icon_xmark,
                                  fg_color=COLORS["input_bg"], hover_color=COLORS["border"],
                                  text_color=COLORS["text_main"], height=40, font=("Segoe UI", 14),
                                  corner_radius=12, border_width=1, border_color=COLORS["border"],
                                  compound="left" if self.icon_xmark else "center")
        # Store icon reference to prevent garbage collection
        if self.icon_xmark:
            btn_cancel.image = self.icon_xmark
        btn_cancel.pack(side="left", expand=True)
        
        # Bind Enter key to confirm (Add Anyway) action
        # Lambda functions ignore event parameter since it's not needed
        dialog.bind("<Return>", lambda e: confirm())
        dialog.bind("<KP_Enter>", lambda e: confirm())  # Also bind numeric keypad Enter
        
        # Focus the confirm button by default so Enter key works immediately
        btn_confirm.focus_set()
        
        dialog.wait_window()
        return result[0]

    def delete_guest(self, guest_id: int) -> None:
        """
        Mark guest as deleted (soft delete) instead of removing from list.
        
        Sets the 'deleted' flag to True for the guest with matching ID.
        Guest remains in storage but won't appear in normal view or affect counters.
        
        Args:
            guest_id: Unique identifier of the guest to delete
        """
        for guest in self.guests:
            if guest["id"] == guest_id:
                guest["deleted"] = True
                break
        self.save_data()
        self.update_filter_checkboxes()
    
    def restore_guest(self, guest_id: int) -> None:
        """
        Restore a deleted guest back to active status.
        
        Sets the 'deleted' flag to False for the guest with matching ID.
        Checks for duplicate phone numbers before restoring.
        Guest will appear in normal view and be included in counters again.
        
        Args:
            guest_id: Unique identifier of the guest to restore
        """
        # Find the guest to restore
        guest_to_restore: Optional[Dict[str, Any]] = None
        for guest in self.guests:
            if guest["id"] == guest_id:
                guest_to_restore = guest
                break
        
        if not guest_to_restore:
            return
        
        # Check for duplicate phone number (only check non-deleted guests)
        phone: str = guest_to_restore.get("phone", "").strip()
        if phone:
            duplicate: Optional[Dict[str, Any]] = None
            for guest in self.guests:
                if guest["id"] != guest_id and not guest.get("deleted", False) and guest.get("phone", "").strip() == phone:
                    duplicate = guest
                    break
            
            if duplicate:
                # Show duplicate confirmation dialog
                if not self.show_duplicate_dialog(duplicate, guest_to_restore.get("name", "Unknown")):
                    return  # User cancelled
        
        # Restore the guest
        guest_to_restore["deleted"] = False
        self.save_data()
        self.update_filter_checkboxes()

    def refresh_ui(self) -> None:
        """
        Refresh the entire UI with current data and filters.
        
        Clears existing guest cards, applies search and filter criteria,
        renders matching guest cards, and updates dashboard statistics.
        Handles both normal and deleted view modes.
        """
        # 1. Clear List
        # Remove all existing guest cards from the scrollable frame
        for widget in self.scroll_frame.winfo_children():
            widget.destroy()

        # 2. Filter Logic
        # Get search query from search input (case-insensitive)
        query: str = self.entry_search.get().lower()
        
        # Get selected status filters
        # Collect all status checkboxes that are currently checked
        selected_statuses: List[str] = [status for status, var in self.status_checkboxes.items() if var.get()]
        
        # Get selected relationship filters
        # Collect all relationship checkboxes that are currently checked
        selected_relationships: List[str] = [rel for rel, var in self.relationship_checkboxes.items() if var.get()]
        
        # Get selected tag filters
        # Collect all tag checkboxes that are currently checked
        selected_tags: List[str] = [tag for tag, var in self.tag_checkboxes.items() if var.get()]
        
        # Initialize filtered results and statistics
        filtered_list: List[Dict[str, Any]] = []
        total_headcount: int = 0
        active_guests: int = 0
        
        # Process each guest and apply filters
        for guest in self.guests:
            # Skip deleted guests in normal view, skip active guests in deleted view
            is_deleted: bool = guest.get("deleted", False)
            if self.view_mode == "normal" and is_deleted:
                continue
            if self.view_mode == "deleted" and not is_deleted:
                continue
            
            # Calculate Total Headcount (Only from active, non-deleted guests)
            # Count guests who are coming or unknown status (exclude "Not Coming" status)
            # This matches the dashboard display which only counts coming guests
            if not is_deleted and guest["status"] != "Not Coming":
                total_headcount += (1 + guest.get("additional", 0))
                active_guests += 1

            # Search filter - match against name, tags, relationship, or status
            # Check if search query matches any of the guest's searchable fields (case-insensitive)
            # If no query, all guests match (show all)
            matches_search: bool = True
            if query:
                matches_search = (query in guest.get("name", "").lower() or 
                                  query in guest.get("tags", "").lower() or
                                  query in guest.get("rel", "").lower() or
                                  query in guest.get("status", "").lower())
            
            # Status filter - if any status selected, must match one of them
            # If no status filters are selected, all statuses match
            matches_status: bool = True
            if selected_statuses:
                matches_status = guest["status"] in selected_statuses
            
            # Relationship filter - if any relationship selected, must match one of them
            # If no relationship filters are selected, all relationships match
            matches_rel: bool = True
            if selected_relationships:
                guest_rel: str = guest.get("rel", "").strip()
                matches_rel = guest_rel in selected_relationships
            
            # Tag filter - if any tag selected, guest must have at least one of them
            # If no tag filters are selected, all tags match
            matches_tag: bool = True
            if selected_tags:
                guest_tags_str: str = guest.get("tags", "").strip()
                if guest_tags_str:
                    # Split comma-separated tags and check for matches
                    guest_tags: List[str] = [tag.strip().lower() for tag in guest_tags_str.split(",")]
                    matches_tag = any(selected_tag.lower() in guest_tags for selected_tag in selected_tags)
                else:
                    # Guest has no tags, so can't match tag filter
                    matches_tag = False

            # Add guest to filtered list if all filters match
            if matches_search and matches_status and matches_rel and matches_tag:
                filtered_list.append(guest)

        # 3. Render List
        # Create guest cards for all filtered guests
        visible_headcount: int = 0
        for guest in filtered_list:
            is_deleted = guest.get("deleted", False)
            # Create and display guest card
            self.create_guest_card(guest, is_deleted)
            # Count visible headcount (only for non-deleted guests in filtered results)
            if not is_deleted:
                visible_headcount += (1 + guest.get("additional", 0))

        # 4. Update Dashboard Stats
        # Update statistic cards based on current view mode
        if self.view_mode == "normal":
            # Normal view: show active guest statistics
            self.card_total.configure(text=str(total_headcount))
            self.card_groups.configure(text=str(active_guests))
            self.card_filtered.configure(text=f"{len(filtered_list)} groups\n({visible_headcount} ppl)")
        else:
            # Deleted view: show deleted guest statistics
            deleted_count: int = len([g for g in self.guests if g.get("deleted", False)])
            self.card_total.configure(text=str(deleted_count))
            self.card_groups.configure(text="Deleted")
            self.card_filtered.configure(text=f"{len(filtered_list)} deleted")

    def create_guest_card(self, guest: Dict[str, Any], is_deleted: bool = False) -> None:
        """
        Create and display a guest card in the scrollable list.
        
        Creates a card showing guest information with status color strip,
        name, person count, relationship, phone, tags, and action button
        (Delete for active guests, Restore for deleted guests).
        
        Args:
            guest: Dictionary containing guest information (id, name, rel, phone, 
                   additional, tags, status, deleted)
            is_deleted: Boolean indicating if this guest is deleted (affects styling)
        """
        # Determine Border/Badge Color based on Status
        # Set status strip color based on RSVP status
        status_color: str = COLORS["status_unknown"]  # Purple for Unknown
        if guest["status"] == "Coming": 
            status_color = COLORS["status_coming"]  # Green
        if guest["status"] == "Not Coming": 
            status_color = COLORS["status_not_coming"]  # Red

        # Create guest card frame - use place() for precise control with minimal padding
        card: ctk.CTkFrame = ctk.CTkFrame(self.scroll_frame, fg_color=COLORS["card_bg"], corner_radius=10, 
                            border_width=0, height=74)
        card.pack(fill="x", pady=1)  # Minimal spacing between cards
        
        # Add opacity effect for deleted items (darker background)
        # Deleted guests use a darker background color to indicate inactive status
        if is_deleted:
            card.configure(fg_color=COLORS["input_bg"])
        
        # Use place() for absolute positioning with minimal padding
        # Column 0: Status Strip (colored bar on left side)
        strip: ctk.CTkFrame = ctk.CTkFrame(card, width=4, fg_color=status_color, corner_radius=0)
        strip.place(x=0, y=0, relheight=1.0)

        # Column 1: Info (guest details) - with minimal padding
        # Prepare guest name text
        name_text: str = guest["name"]
        if is_deleted:
            name_text = f"{name_text} (DELETED)"  # Mark deleted items
        
        # Guest name label
        total_ppl: int = 1 + guest.get("additional", 0)
        name_label: ctk.CTkLabel = ctk.CTkLabel(card, text=f"{name_text} • {total_ppl} Person(s)", 
                     font=("Segoe UI", 18, "bold"),
                     text_color="#FFFFFF" if not is_deleted else COLORS["text_sub"], anchor="w")
        name_label.place(x=14, y=8)  # Minimal top padding (8px from top)
        
        # Metadata (relationship, phone, tags) - with icons next to each section
        # Calculate positions for each section using absolute positioning
        x_current: int = 14  # Starting x position
        icon_size: int = 14  # Size of icons
        icon_spacing: int = 4  # Space between icon and text
        section_spacing: int = 20  # Space between sections (relationship, phone, tags)
        
        # Section 1: Relationship with people icon
        if self.icon_people:
            people_icon_label: ctk.CTkLabel = ctk.CTkLabel(card, image=self.icon_people, text="")
            people_icon_label.image = self.icon_people  # Keep reference
            people_icon_label.place(x=x_current, y=38)
            x_current += icon_size + icon_spacing
        
        rel_text: str = guest.get('rel', 'N/A')
        rel_label: ctk.CTkLabel = ctk.CTkLabel(card, text=rel_text, 
                     font=("Segoe UI", 14), text_color="#FFFFFF", anchor="w")
        rel_label.place(x=x_current, y=38)
        # Calculate width of relationship text (approximate - 8 pixels per character for font size 14)
        rel_width: int = len(rel_text) * 8
        x_current += rel_width + section_spacing
        
        # Section 2: Phone with phone icon
        if self.icon_phone:
            phone_icon_label: ctk.CTkLabel = ctk.CTkLabel(card, image=self.icon_phone, text="")
            phone_icon_label.image = self.icon_phone  # Keep reference
            phone_icon_label.place(x=x_current, y=38)
            x_current += icon_size + icon_spacing
        
        phone_text: str = guest.get('phone', 'N/A')
        phone_label: ctk.CTkLabel = ctk.CTkLabel(card, text=phone_text, 
                     font=("Segoe UI", 14), text_color="#FFFFFF", anchor="w")
        phone_label.place(x=x_current, y=38)
        # Calculate width of phone text (approximate - 8 pixels per character for font size 14)
        phone_width: int = len(phone_text) * 8
        x_current += phone_width + section_spacing
        
        # Section 3: Tags with tags icon (only if tags exist)
        if guest.get('tags'):
            if self.icon_tags:
                tags_icon_label: ctk.CTkLabel = ctk.CTkLabel(card, image=self.icon_tags, text="")
                tags_icon_label.image = self.icon_tags  # Keep reference
                tags_icon_label.place(x=x_current, y=38)
                x_current += icon_size + icon_spacing
            
            tags_text: str = f"Tags: {guest.get('tags', '')}"
            tags_label: ctk.CTkLabel = ctk.CTkLabel(card, text=tags_text, 
                         font=("Segoe UI", 14), text_color="#FFFFFF", anchor="w")
            tags_label.place(x=x_current, y=38)

        # Column 2: Actions (Delete or Restore button) - positioned on right
        # Show appropriate action button based on guest deletion status
        if is_deleted:
            # Show restore button for deleted items (green, outlined)
            # Allows user to restore a deleted guest back to active status
            btn: ctk.CTkButton = ctk.CTkButton(card, text="Restore", 
                          image=self.icon_restore,
                          width=60, height=24,
                          fg_color="transparent", border_width=1, border_color=COLORS["success"],
                          text_color=COLORS["success"], hover_color=COLORS["card_bg"],
                          command=lambda: self.restore_guest(guest["id"]), corner_radius=8,
                          font=("Segoe UI", 11),
                          compound="left" if self.icon_restore else "center")
            # Store icon reference to prevent garbage collection
            if self.icon_restore:
                btn.image = self.icon_restore
            btn.place(relx=1.0, x=-10, y=25, anchor="ne")  # Position on right, vertically centered (24px button in 74px card)
            # Add tooltip explaining restore functionality
            # Tooltip text explaining what happens when guest is restored
            restore_tooltip_text: str = ("Restore this guest back to the active list.\n"
                                        "The guest will appear in Normal View again.\n"
                                        "A duplicate check will occur when attempting to restore.\n"
                                        "A confirmation will be required in case of duplicate phone number.")
            self.add_tooltip(btn, restore_tooltip_text)
        else:
            # Show delete button for active items (red, outlined)
            # Allows user to soft-delete a guest (marks as deleted but keeps in storage)
            btn: ctk.CTkButton = ctk.CTkButton(card, text="Delete", 
                          image=self.icon_delete,
                          width=60, height=24,
                          fg_color="transparent", border_width=1, border_color=COLORS["danger"],
                          text_color=COLORS["danger"], hover_color=COLORS["card_bg"],
                          command=lambda: self.delete_guest(guest["id"]), corner_radius=8,
                          font=("Segoe UI", 11),
                          compound="left" if self.icon_delete else "center")
            # Store icon reference to prevent garbage collection
            if self.icon_delete:
                btn.image = self.icon_delete
            btn.place(relx=1.0, x=-10, y=25, anchor="ne")  # Position on right, vertically centered (24px button in 74px card)
            # Add tooltip explaining delete functionality
            # Tooltip text explaining soft-delete behavior and restore instructions
            delete_tooltip_text: str = ("Remove this guest from the active list.\n"
                                       "Deleted guests can be restored from\n"
                                       "Deleted View mode using the view toggle button.")
            self.add_tooltip(btn, delete_tooltip_text)


if __name__ == "__main__":
    """
    Main entry point for the Wedding Invitation Manager application.
    
    Creates and runs the main application window until closed.
    """
    app: WeddingManagerApp = WeddingManagerApp()
    app.mainloop()