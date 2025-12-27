import socket
import os
import sys
from datetime import datetime

# Server configuration
SERVER_HOST = '172.20.10.3'
SERVER_PORT = 54323
BACKLOG = 5

print('Server : PID', os.getpid())
print('Welcome to TCP Game Server')

# Create a socket
serv_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
serv_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
serv_sock.bind((SERVER_HOST, SERVER_PORT))
serv_sock.listen(BACKLOG)

print('Server is waiting for a connection request ...')

# File path for storing player data
file_path = "player_data.txt"

# Function to write table headers to the file (if empty)
def write_headers():
    with open(file_path, "w") as file:
        file.write(f"{'-' * 80}\n")
        file.write(f"| {'Time':<19} | {'Player Name':<17} | {'Game Name':<17} | {'Total Score':<14} |\n")
        file.write(f"|{'-' * 21}|{'-' * 19}|{'-' * 19}|{'-' * 16}|\n")

# Function to write a row of data to the file
def write_to_file(timestamp, player_name, game_name, total_score):
    with open(file_path, "a") as file:
        file.write(f"| {timestamp:<19} | {player_name:<17} | {game_name:<17} | {total_score:<14} |\n")
        file.write(f"{'-' * 80}\n")

# Initial file setup to add headers if the file is empty
if not os.path.exists(file_path) or os.path.getsize(file_path) == 0:
    write_headers()

try:
    while True:
        # Accept client connection
        cli_soc, cli_addr = serv_sock.accept()
        print('Connected to:', cli_addr[0])

        while True:
            try:
                # Receive player name, game name, and total score from the client
                player_name = cli_soc.recv(1024).decode('utf-8').strip()
                game_name = cli_soc.recv(1024).decode('utf-8').strip()
                total_score = cli_soc.recv(1024).decode('utf-8').strip()

                if not player_name or not game_name or not total_score:
                    print("Error: Missing data from client.")
                    break

                # Print received data
                print(f"Player Name: {player_name}")
                print(f"Game Name: {game_name}")
                print(f"Total Score: {total_score}")

                # Get the current timestamp
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

                # Save data to the player_data.txt file in a table format
                write_to_file(timestamp, player_name, game_name, total_score)

                print("Data saved to player_data.txt")

                # Send a confirmation message back to the client
                response = "Data received and saved successfully".encode('utf-8')
                cli_soc.send(response)

            except ConnectionResetError:
                print('Connection was forcibly closed by the client.')
                break

        print('Closing connection with:', cli_addr[0])
        cli_soc.close()

except KeyboardInterrupt:
    print('Server shutting down...')
    serv_sock.close()
    sys.exit()
