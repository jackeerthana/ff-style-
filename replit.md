# Discord Music Bot

## Overview
A Discord music bot with full playback control. The bot provides music streaming from YouTube and Spotify with queue management, playlist support, and volume controls.

## Current State
The bot is fully implemented with the following features:
- ✅ Music system with Lavalink/Wavelink integration
- ✅ Spotify & YouTube playback support
- ✅ Automatic queue advancement and playlist handling
- ✅ Volume control and playback management

## Project Architecture

### Core Files
- `main.py` - Bot initialization and cog loading
- `lavalink_nodes.py` - Lavalink node configuration

### Cogs (Feature Modules)
- `cogs/music.py` - Music playback with Wavelink (YouTube & Spotify)

### Music System Architecture
The bot uses **Wavelink 3.4.1** to connect to external Lavalink nodes for music playback:

**Key Components:**
- **Lavalink Nodes**: External servers that handle audio streaming (configured in `lavalink_nodes.py`)
- **Wavelink**: Python library that bridges Discord.py with Lavalink
- **Spotify Integration**: Uses Replit's managed Spotify connector for API credentials
- **Auto-deafen**: Bot automatically deafens itself when joining voice channels

**How It Works:**
1. User requests a song (YouTube URL, Spotify URL, or search query)
2. Wavelink sends the request to Lavalink node
3. Lavalink fetches audio and streams it to Discord
4. Bot manages queue and automatically advances to next track via `on_wavelink_track_end` event
5. Playlists are automatically expanded and each track is queued individually

**Benefits over FFmpeg:**
- No local audio processing needed
- Better performance and lower resource usage
- Supports Spotify playlists/albums/tracks natively
- Reliable queue management
- Multiple fallback nodes available

## Setup Instructions

1. **Discord Bot Token**: Add your Discord bot token to Secrets as `DISCORD_TOKEN`

2. **Bot Permissions**: Your bot needs these permissions:
   - Connect (Voice Channels)
   - Speak (Voice Channels)
   - Send Messages
   - Embed Links
   - Read Message History

3. **Required Intents**: Enable these in Discord Developer Portal:
   - Server Members Intent (optional, for user voice state)
   - Guilds Intent

## Command Reference

All commands are slash commands. Type `/` in Discord to see the full list with auto-complete and descriptions.

### Music Commands
- `/play` - Play a song or add it to the queue
- `/pause` - Pause the current song
- `/resume` - Resume the paused song
- `/stop` - Stop the music and clear the queue
- `/skip` - Skip the current song
- `/queue` - View the current music queue
- `/nowplaying` - Show the currently playing song
- `/volume` - Set the player volume (1-100)

## Recent Changes
- 2025-09-30: Simplified bot to only include music features
  - Removed all security, moderation, and configuration features
  - Removed database dependency (not needed for music)
  - Simplified bot to only load music cog
  - Changed bot presence to "Listening to music"
- 2025-09-30: Added music playback features with Lavalink integration
  - 8 music commands for full playback control
  - Queue management system
  - Now playing and volume controls
- 2025-09-30: Converted music system from FFmpeg to Lavalink/Wavelink
  - Migrated from yt-dlp/FFmpeg to Lavalink architecture for better performance
  - Added Spotify integration using Replit's managed connector
  - Implemented automatic queue advancement with `on_wavelink_track_end` listener
  - Fixed playlist handling to properly enumerate and queue individual tracks
  - Added auto-deafen functionality when bot joins voice channels
  - Configured multiple free public Lavalink nodes for reliability
