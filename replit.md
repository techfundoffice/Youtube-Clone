# YouTube Clone Project

## Overview
This is a YouTube clone website built with vanilla HTML, CSS, and JavaScript. It's a static frontend application that recreates the basic functionality and design of YouTube, allowing users to browse and watch videos with a responsive interface.

## Project Architecture
- **Frontend**: Pure HTML/CSS/JavaScript static website
- **Server**: Python HTTP server serving static files on port 5000
- **Host Binding**: 0.0.0.0:5000 to support Replit's proxy environment

## Recent Changes (September 20, 2025)
- Set up Python HTTP server with proper cache control headers
- Configured Replit workflow for development server
- Added deployment configuration for autoscale target
- Created .gitignore for Python environment
- Documented project structure

## Key Features
- Browse and watch videos
- Play videos in embedded video player
- Display video information (title, views, likes, etc.)
- Responsive design for various devices
- Interactive sidebar navigation
- Comment sections on video pages

## File Structure
- `index.html` - Main page with video grid
- `video-*.html` - Individual video pages
- `style.css` - All styling and responsive design
- `side-bar.js` - JavaScript for sidebar toggle functionality
- `images/` - All image assets and video files
- `server.py` - Python HTTP server for development and deployment

## Development
- Server runs on port 5000 with cache control disabled for development
- All static assets served directly from root directory
- JavaScript handles interactive features like sidebar toggling

## Deployment
- Configured for autoscale deployment target (perfect for static websites)
- Uses the same Python server for production
- Cache control headers ensure fresh content delivery