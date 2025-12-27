# Hangman TLS Game

A multiplayer Hangman game with client-server architecture using TCP sockets.

## Prerequisites

- Python 3.x
- pygame library

## Installation

1. Install pygame:
```bash
pip install pygame
```

## Configuration

### Important: Fix Hardcoded Paths

The code contains hardcoded absolute paths that need to be updated. You'll need to modify:

1. **Client-Hangman-TLS.py** - Update all hardcoded paths to use relative paths:
   - Replace paths like `r'C:\Users\...\TLS_GAME\Picture\...'` with relative paths
   - Use `os.path.join('TLS_GAME', 'Picture', 'filename.png')` for images
   - Use `os.path.join('TLS_GAME', 'Music', 'KM', 'filename.mp3')` for audio files
   - Use `os.path.join('TLS_GAME', 'Music', 'filename.wav')` for sound effects

2. **Mainpage-Hangman-TLS.py** - Update any hardcoded paths to use relative paths.

### Configure IP Addresses

1. **Server (Game-TLS-Server.py)**:
   - Line 7: Update `SERVER_HOST = '10.115.21.187'` to your server's IP address
   - Or use `'0.0.0.0'` to listen on all interfaces
   - Port: 54321 (default)

2. **Client (Client-Hangman-TLS.py)**:
   - Update `SERVER_HOST` to match your server's IP address
   - Port: 54321 (must match server)

## How to Run

### Step 1: Start the Server

Open a terminal/command prompt and navigate to the project directory:

```bash
cd TLS_GAME
python Game-TLS-Server.py
```

The server will display:
```
Server : PID [process_id]
Welcome to TCP Game Server
Server is waiting for connection requests ...
```

### Step 2: Start the Client

Open another terminal/command prompt and navigate to the project directory:

```bash
cd TLS_GAME
python Client-Hangman-TLS.py
```

Or if you want to use the main menu:

```bash
python Mainpage-Hangman-TLS.py
```

### Step 3: Play the Game

1. Enter your name when prompted
2. Answer the Hangman questions
3. Your score will be sent to the server when you finish or exit

## Project Structure

```
TLS_GAME/
├── Client-Hangman-TLS.py    # Main game client
├── Game-TLS-Server.py       # Game server (multi-threaded)
├── server.py                 # Alternative server (single client)
├── Mainpage-Hangman-TLS.py  # Main menu launcher
├── button.py                 # Button class for UI
├── QNA.txt                   # Questions and answers
├── player_data.txt           # Server saves player scores here
├── Picture/                  # Game images
└── Music/                    # Game sounds and music
```

## Troubleshooting

1. **Connection refused**: Make sure the server is running before starting the client
2. **IP address issues**: Ensure both server and client use the same IP address and port
3. **File not found errors**: Update all hardcoded paths to use relative paths
4. **Port already in use**: Change the port number in both server and client files

## Notes

- The server can handle multiple clients simultaneously (using threading)
- Player scores are saved to `player_data.txt` on the server
- The game includes 5 questions about TLS/SSL cryptography

