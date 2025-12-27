import socket
import os
import threading
from datetime import datetime

# Server configuration
SERVER_HOST = '10.115.21.187'  # Update with your server's IP address
SERVER_PORT = 54321
BACKLOG = 5

print('Server : PID', os.getpid())
print('Welcome to TCP Game Server')

# Create a socket
serv_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
serv_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
serv_sock.bind((SERVER_HOST, SERVER_PORT))
serv_sock.listen(BACKLOG)

print('Server is waiting for connection requests ...')

# File path for storing player data
file_path = "player_data.txt"

# Lock for synchronizing file writes
file_lock = threading.Lock()

# Function to write table headers to the file (if empty)
def write_headers():
    with open(file_path, "w") as file:
        file.write(f"{'-' * 80}\n")
        file.write(f"| {'Time':<19} | {'Player Name':<17} | {'Game Name':<17} | {'Total Score':<14} |\n")
        file.write(f"|{'-' * 21}|{'-' * 19}|{'-' * 19}|{'-' * 16}|\n")

# Function to write a row of data to the file
def write_to_file(timestamp, player_name, game_name, total_score):
    with file_lock:
        with open(file_path, "a") as file:
            file.write(f"| {timestamp:<19} | {player_name:<17} | {game_name:<17} | {total_score:<14} |\n")
            file.write(f"{'-' * 80}\n")

# Initial file setup to add headers if the file is empty
if not os.path.exists(file_path) or os.path.getsize(file_path) == 0:
    write_headers()

# Function to handle a single client connection
def handle_client(cli_soc, cli_addr):
    print(f"Connected to: {cli_addr[0]}:{cli_addr[1]}")
    try:
        # Receive player name, game name, and total score from the client
        player_name = cli_soc.recv(1024).decode('utf-8').strip()
        game_name = cli_soc.recv(1024).decode('utf-8').strip()
        total_score = cli_soc.recv(1024).decode('utf-8').strip()

        # Validate data
        if not (player_name and game_name and total_score):
            print(f"Error: Missing or invalid data from client: {cli_addr[0]}:{cli_addr[1]}")
        else:
            # Print received data
            print("")
            print(f"Player Name: {player_name}")
            print(f"Game Name: {game_name}")
            print(f"Total Score: {total_score}")

            # Get the current timestamp
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            # Save data to the player_data.txt file in a table format
            write_to_file(timestamp, player_name, game_name, total_score)

            print("Data saved to player_data.txt")
            print("")

    except ConnectionResetError:
        print(f"Connection forcibly closed by the client: {cli_addr[0]}:{cli_addr[1]}")
        print("")
    finally:
        print(f"Closing connection with: {cli_addr[0]}:{cli_addr[1]}")
        print("")
        cli_soc.close()

# Main loop to accept multiple clients
try:
    while True:
        cli_soc, cli_addr = serv_sock.accept()
        client_thread = threading.Thread(target=handle_client, args=(cli_soc, cli_addr))
        client_thread.daemon = True  # Allow thread to exit when main program exits
        client_thread.start()

except KeyboardInterrupt:
    print('\nServer shutting down...')
finally:
    serv_sock.close()
    print("Server stopped.")
