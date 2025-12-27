import os
import sys
import pygame
import socket

SERVER_HOST = '192.168.77.128'
SERVER_PORT = 54321

GAME_NAME = 'HANGMAN TLS'

# Connect to the server
client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client_socket.connect((SERVER_HOST, SERVER_PORT))
print("Connected to the server.")

#  Hangman Button Objects
class HangmanButton:
    def __init__(self, position, image, letter):
        self.position = position
        self.letter = letter
        self.image = image
        self.imageRect = pygame.Rect(self.position[0] - 5, self.position[1], 30, 30)
        self.active = True


    def mouseHighlight(self, window):
        """highlights the rectangle if the mouse is hovering over this button"""
        pygame.draw.rect(window, (255, 0, 0), [self.imageRect[0], self.imageRect[1], self.imageRect[2], self.imageRect[3]])
        window.blit(self.image, self.position)
        pygame.draw.rect(window, WHITE, [self.imageRect[0], self.imageRect[1], self.imageRect[2], self.imageRect[3]], 1)


    def draw(self, window):
        """Draw the letter to the screen, with a box around it."""
        if self.active:
            window.blit(self.image, self.position)
            pygame.draw.rect(window, WHITE, [self.imageRect[0], self.imageRect[1], self.imageRect[2], self.imageRect[3]], 1)
        else:
            self.mouseHighlight(window)


#  Utility Functions
def openFile():
    """Open and load questions and answers from the text file into a list of dictionaries."""
    file_path = os.path.join('TLS_GAME', 'QNA.txt')

    with open(file_path, 'r') as file:
        content = file.read().strip()

        # Parse the content manually since it's a list of dictionaries in string format
        try:
            # Removing the square brackets and parsing as a list of dictionaries
            content = content[1:-1]  # Remove the surrounding square brackets
            items = content.split('},')  # Split each dictionary entry

            # Clean and format the individual items
            for item in items:
                # Ensure each item ends properly with a closing curly brace
                item = item.strip() + '}' if not item.strip().endswith('}') else item.strip()

                # Convert the string to a dictionary format
                if 'Question' in item and 'Answer' in item:
                    # Extract the question and answer pairs using splitting
                    question_start = item.find('"Question":') + len('"Question":') + 1
                    question_end = item.find('",', question_start)
                    question = item[question_start:question_end]

                    answer_start = item.find('"Answer":') + len('"Answer":') + 1
                    answer_end = item.find('"}', answer_start)
                    answer = item[answer_start:answer_end]

                    # Append the question and answer as a tuple (or dictionary) to the list
                    questions_and_answers.append({'Question': question, 'Answer': answer})

                    # Print the question and answer for visibility
                    print(f"Question: {question}, Answer: {answer}")

        except Exception as e:
            print(f"Error while parsing the file: {e}")

def selectWord(i):
    if not questions_and_answers:  # Check if the list is empty
        print("ERROR: No questions available!")
        return None

    # Return the item at index i
    selected_item = questions_and_answers[i]
    return selected_item  # Return the entire dictionary


def displayQuestion(i):
    chosenWord = selectWord(i)['Question'].upper()
    # Define font size and screen dimensions (add them as variables)
    font = pygame.font.SysFont('Comic sans', 20)
    max_width = 260
    # Draw the question on the screen
    drawWrappedText(chosenWord, font, max_width, GAMESCREEN, SCREENWIDTH - 330, 90)

def displayPlayerName(playerName):
    # Define font size
    font = pygame.font.SysFont('Comic Sans MS', 20)  # Use 'Comic Sans MS' for consistency

    # Define the max width for wrapping text
    max_width = 260

    # Check if playerName is valid
    if not playerName:
        playerName = "Unknown Player"

    # Draw the name on the screen using the drawWrappedText function
    GAMESCREEN.blit(drawLetters(f'Name : {str(playerName)}'), (SCREENWIDTH - (300 + 260) // 2, 380))


def drawAlphabet(itemList):
    """Draws the alhpabet to the screen."""
    for item in itemList:
        item.draw(GAMESCREEN)

    GAMESCREEN.blit(drawLetters(f'Score : {str(TotalScore)}'), (SCREENWIDTH - 260, 50))


def drawLetters(letter):
    """Creates the font object for text on the screen."""
    text = pygame.font.SysFont('Comic sans', 22)
    printText = text.render(letter, 1, WHITE)
    return printText


def drawLetterLines(word):
    """Draw lines for each letter in chosen word"""
    wordLengthX = len(word) * (25 + 15)

    startXY = [SCREENWIDTH - 50 - wordLengthX, 350]
    lengthXY = [20, 0]
    spacing = [10, 0]

    for ind, letter in enumerate(word):
        pygame.draw.line(GAMESCREEN, WHITE, (startXY[0], startXY[1]), (startXY[0] + lengthXY[0], startXY[1] + lengthXY[1]), 3)
        GAMESCREEN.blit(drawLetters(guessWord[ind]), (startXY[0] + 5, startXY[1] - 30))
        startXY[0] = startXY[0] + lengthXY[0] + spacing[0]
        startXY[1] = startXY[1] + lengthXY[1] + spacing[1]


def createAlphabet():
    """Creates the alphabet objects for screen"""
    alphabet = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
    xPos = 100
    yPos = 500
    letNum = 0
    for num in [9, 9, 8]:
        for _ in range(num):
            ALPHABETBUTTONS.append(HangmanButton((xPos, yPos), drawLetters(alphabet[letNum]), alphabet[letNum]))
            letNum += 1
            xPos += 50
        xPos = 100
        yPos += 40


def drawWrappedText(text, font, max_width, surface, x, y):
    """Draws text on the screen, wrapping it if it exceeds the max width (280)."""
    words = text.split(' ')  # Split the text into individual words
    lines = []
    current_line = ''

    # Build lines that fit within the max_width
    for word in words:
        test_line = current_line + ' ' + word if current_line else word
        test_width = font.size(test_line)[0]
        
        if test_width <= max_width:
            current_line = test_line
        else:
            lines.append(current_line)
            current_line = word  # Start new line with the current word

    lines.append(current_line)  # Add the last line

    # Draw the lines on the surface
    for i, line in enumerate(lines):
        line_text = font.render(line, True, (255, 255, 255))  # White color
        surface.blit(line_text, (x, y + i * font.get_height()))  # Offset each line by the font height

def checkGameCompletion():
    """Check if all questions are answered and display a congratulatory screen."""
    if TotalScore == len(questions_and_answers):  # Check if all questions are answered
        gameCompletionScreen()

def gameCompletionScreen():
    """Display the congratulatory screen when the user completes all questions."""
    global gameOver

    # Define button dimensions
    button_width = 200
    button_height = 50
    end_button_x = SCREENWIDTH // 2 - button_width // 2
    button_y = SCREENHEIGHT // 2 + 50
    winning_sound = 0

    # Display congratulatory message
    while True:
        
        ALPHABETBUTTONS.clear()
        end_background = pygame.image.load(r'C:\Users\zamic\Documents\UPM\TLS_GAME\TLS_GAME\Picture\End Final Background.png')  # Replace with the actual path of your image
        end_background = pygame.transform.scale(end_background, (800, 640))  # Resize to fit screen if needed  
        # Draw the background image onto the screen
        GAMESCREEN.blit(end_background, (0, 0))

        # Create a font object with bold style
        font = pygame.font.SysFont('Comic Sans MS', 36, bold=True)
        
        # Render the congratulatory message
        congrats_message = font.render("Congratulations!", True, WHITE)
        complete_message = font.render("You completed all the questions!", True, WHITE)

        
        # Draw the messages on the screen
        GAMESCREEN.blit(congrats_message, (SCREENWIDTH // 2 - congrats_message.get_width() // 2, SCREENHEIGHT // 2 - 100))
        GAMESCREEN.blit(complete_message, (SCREENWIDTH // 2 - complete_message.get_width() // 2, SCREENHEIGHT // 2 - 50))

        
        # Draw the exit button
        pygame.draw.rect(GAMESCREEN, (200, 0, 0), (end_button_x, button_y, button_width, button_height))  # Red button
        
        # Draw button label (Exit)
        exit_message = drawLetters('Exit')
        GAMESCREEN.blit(exit_message, (end_button_x + button_width // 2 - exit_message.get_width() // 2, button_y + button_height // 2 - exit_message.get_height() // 2))

        if winning_sound == 0:
            pygame.mixer.music.fadeout(400)
            pygame.mixer.music.load(r'C:\Users\zamic\Documents\UPM\TLS_GAME\TLS_GAME\Music\KM\End Complete Sound.mp3')
            pygame.mixer.music.play(0, 0)
            winning_sound += 1  
        
        # Update the display
        pygame.display.update()

        # Handle events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                mouse_x, mouse_y = event.pos
                # Check if Exit button is clicked
                if end_button_x <= mouse_x <= end_button_x + button_width and button_y <= mouse_y <= button_y + button_height:
                    if (pygame.mouse.get_pressed() != (0,0,0)):#Scroller of mouse
                        pygame.mixer.Sound(r'C:\Users\zamic\Documents\UPM\TLS_GAME\TLS_GAME\Music\Mouse Click Sound Effect.wav').play()
                        client_socket.send(str(TotalScore).encode('utf-8'))
                        client_socket.close()
                        sys.exit()
                    pygame.time.delay(500)
                    pygame.quit()
                    exit()


def endGame(i):
    """Handles the end of a round"""
    global chosenWord
    global guessWord
    global numberOfGuesses
    global gameOver
    global TotalScore

    if ''.join(guessWord) == chosenWord:
        TotalScore += 1
        checkGameCompletion()  # Check if all questions are completed

    # Define button dimensions
    button_width = 200
    button_height = 50
    button_spacing = 20
    play_button_x = SCREENWIDTH // 2 - button_width - button_spacing // 2
    next_game_button_x = SCREENWIDTH // 2 - button_width - button_spacing // 2
    exit_button_x = SCREENWIDTH // 2 + button_spacing // 2
    button_y = SCREENHEIGHT // 2 + 50

    losing_sound = 0

    while gameOver:
        ALPHABETBUTTONS.clear()
        # Load the end background image
        end_background = pygame.image.load(r'C:\Users\zamic\Documents\UPM\TLS_GAME\TLS_GAME\Picture\End Background Image.png')  # Replace with the actual path of your image
        end_background = pygame.transform.scale(end_background, (SCREENWIDTH, SCREENHEIGHT))  # Resize to fit screen if needed  

        # Draw the background image onto the screen
        GAMESCREEN.blit(end_background, (0, 0))

        # Then proceed with any other code you have for the end game screen


        # Display messages
        if ''.join(guessWord) == chosenWord:
            # Create a font object with bold style
            font = pygame.font.SysFont('Comic Sans MS', 24, bold=True)
            
            # Render the message with the chosen font
            message = font.render(f'Congratulations! The answer is {chosenWord}!', True, WHITE)
            
            # Display the message on the screen
            GAMESCREEN.blit(message, (SCREENWIDTH // 2 - message.get_width() // 2, SCREENHEIGHT // 2 - 30))

            # Draw buttons
            pygame.draw.rect(GAMESCREEN, (0, 200, 0), (play_button_x, button_y, button_width, button_height))  # Green button
            pygame.draw.rect(GAMESCREEN, (200, 0, 0), (exit_button_x, button_y, button_width, button_height))  # Red button

            # Draw button labels (Play Again, Exit, and Next)
            play_message = drawLetters('Next')
            exit_message = drawLetters('Exit')

            # Draw the buttons on the screen
            GAMESCREEN.blit(play_message, (play_button_x + button_width // 2 - play_message.get_width() // 2, button_y + button_height // 2 - play_message.get_height() // 2))
            GAMESCREEN.blit(exit_message, (exit_button_x + button_width // 2 - exit_message.get_width() // 2, button_y + button_height // 2 - exit_message.get_height() // 2))


            if losing_sound == 0:
                pygame.mixer.music.fadeout(200)
                pygame.mixer.music.load(r'C:\Users\zamic\Documents\UPM\TLS_GAME\TLS_GAME\Music\KM\Win Sound Effect.mp3')
                pygame.mixer.music.play(0, 0)
                losing_sound += 1  # Increment to ensure the sound only plays once


        elif numberOfGuesses == 6:
            # Create a font object with bold style
            font = pygame.font.SysFont('Comic Sans MS', 24, bold=True)

            # Render the message with the chosen font
            message = font.render(f'Sorry, you lost! The answer is {chosenWord}!', True, WHITE)

            # Draw buttons
            pygame.draw.rect(GAMESCREEN, (0, 200, 0), (play_button_x, button_y, button_width, button_height))  # Green button
            pygame.draw.rect(GAMESCREEN, (200, 0, 0), (exit_button_x, button_y, button_width, button_height))  # Red button

            # Draw button labels (Play Again, Exit, and Next)
            play_message = drawLetters('Play Again')
            exit_message = drawLetters('Exit')

            # Draw the buttons on the screen
            GAMESCREEN.blit(play_message, (play_button_x + button_width // 2 - play_message.get_width() // 2, button_y + button_height // 2 - play_message.get_height() // 2))
            GAMESCREEN.blit(exit_message, (exit_button_x + button_width // 2 - exit_message.get_width() // 2, button_y + button_height // 2 - exit_message.get_height() // 2))

            # Display the message on the screen
            GAMESCREEN.blit(message, (SCREENWIDTH // 2 - message.get_width() // 2, SCREENHEIGHT // 2 - 30))

            if losing_sound == 0:
                pygame.mixer.music.fadeout(200)
                pygame.mixer.music.load(r'C:\Users\zamic\Documents\UPM\TLS_GAME\TLS_GAME\Music\KM\Lose Sound Effect.mp3')
                pygame.mixer.music.play(0, 0)
                losing_sound += 1  # Increment to ensure the sound only plays once


        pygame.display.update()
        

        for event in pygame.event.get():
            if event.type == pygame.MOUSEBUTTONDOWN:
                mouse_x, mouse_y = event.pos
                # Check if Play Again button is clicked
                if play_button_x <= mouse_x <= play_button_x + button_width and button_y <= mouse_y <= button_y + button_height:
                    numberOfGuesses = 0
                    chosenWord = selectWord(TotalScore)['Answer'].upper()
                    guessWord = [' ' for letter in chosenWord]
                    createAlphabet()
                    drawAlphabet(ALPHABETBUTTONS)
                    if (pygame.mouse.get_pressed() != (0,0,0)):#Scroller of mouse
                        pygame.mixer.Sound(r'C:\Users\zamic\Documents\UPM\TLS_GAME\TLS_GAME\Music\Mouse Click Sound Effect.wav').play()
                    gameOver = False
                    pygame.mixer.music.load(r'C:\Users\zamic\Documents\UPM\TLS_GAME\TLS_GAME\Music\KM\Background Music.mp3')
                    pygame.mixer.music.play(-1, 0)  # Play the music in a loop
                # Check if Exit button is clicked
                elif exit_button_x <= mouse_x <= exit_button_x + button_width and button_y <= mouse_y <= button_y + button_height:
                    if (pygame.mouse.get_pressed() != (0,0,0)):#Scroller of mouse
                        pygame.mixer.Sound(r'C:\Users\zamic\Documents\UPM\TLS_GAME\TLS_GAME\Music\Mouse Click Sound Effect.wav').play()
                    pygame.time.delay(500)
                    pygame.quit()
                    client_socket.send(str(TotalScore).encode('utf-8'))
                    client_socket.close()
                    sys.exit()
                    exit()
                elif next_game_button_x <= mouse_x <= next_game_button_x + button_width and button_y <= mouse_y <= button_y + button_height:
                    if (pygame.mouse.get_pressed() != (0,0,0)):#Scroller of mouse
                        pygame.mixer.Sound(r'C:\Users\zamic\Documents\UPM\TLS_GAME\TLS_GAME\Music\Mouse Click Sound Effect.wav').play()
                    pygame.time.delay(500)
                    pygame.quit()
                    client_socket.send(str(TotalScore).encode('utf-8'))
                    client_socket.close()
                    sys.exit()
                    exit()
            elif event.type == pygame.QUIT:
                #client_socket.send(str(TotalScore).encode('utf-8'))
                client_socket.close()
                sys.exit()
                pygame.quit()
                exit()


#  Hangman Animation Functions
def drawGallows(window):
    """Draw the Gallows"""
    pygame.draw.line(window, WHITE, (100, 400), (275, 400), 3)
    pygame.draw.line(window, WHITE, (125, 400), (125, 50), 3)
    pygame.draw.line(window, WHITE, (125, 50), (275, 50), 3)
    pygame.draw.line(window, WHITE, (125, 100), (175, 50), 3)
    pygame.draw.line(window, WHITE, (275, 50), (275, 125), 3)


def drawHead(window):
    """Draws the Hanged man's Head"""
    pygame.draw.circle(window, WHITE, (275, 150), (25), 3)


def drawBody(window):
    """Draws the Hanged Man's Body"""
    pygame.draw.line(window, WHITE, (275, 175), (275, 225), 3)


def drawLeftArm(window):
    """Draws the Hanged Man's Left Arm"""
    pygame.draw.line(window, WHITE, (275, 185), (245, 215), 3)


def drawRightArm(window):
    """Draws the Hanged Man's Right Arm"""
    pygame.draw.line(window, WHITE, (275, 185), (305, 215), 3)


def drawLeftLeg(window):
    """Draws the Hanged Man's Left Leg"""
    pygame.draw.line(window, WHITE, (275, 225), (250, 250), 3)
    pygame.draw.line(window, WHITE, (250, 250), (250, 275), 3)
    pygame.draw.line(window, WHITE, (250, 275), (240, 275), 3)


def drawRightLeg(window):
    """Draws the Hanged Man's Left Leg"""
    pygame.draw.line(window, WHITE, (275, 225), (300, 250), 3)
    pygame.draw.line(window, WHITE, (300, 250), (300, 275), 3)
    pygame.draw.line(window, WHITE, (300, 275), (310, 275), 3)


def drawHangman(window, numberGuesses):
    """Draws the various stages of the Hanged Man"""
    if numberGuesses >= 0:
        drawGallows(window)
    if numberGuesses >= 1:
        drawHead(window)
    if numberGuesses >= 2:
        drawBody(window)
    if numberGuesses >= 3:
        drawLeftArm(window)
    if numberGuesses >= 4:
        drawRightArm(window)
    if numberGuesses >= 5:
        drawLeftLeg(window)
    if numberGuesses >= 6:
        drawRightLeg(window)

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)

def display_message(message, x, y, color=WHITE):
    """Displays a message on the screen."""
    text = font.render(message, True, color)
    GAMESCREEN.blit(text, (x, y))

def get_name():
    """Asks for the player's name on the screen until a valid name is entered."""
    name = ""
    input_active = True

    while input_active:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:  # Enter key to confirm name
                    if name.strip():  # Check if name is not empty or just spaces
                        input_active = False
                    else:
                        display_message("Name cannot be empty!", 200, 350, (255, 0, 0))  # Error message
                        pygame.display.flip()
                        pygame.time.delay(1500)  # Delay to show error message
                elif event.key == pygame.K_BACKSPACE:  # Backspace to delete
                    name = name[:-1]
                else:
                    name += event.unicode  # Add typed character

        # Clear screen
        #SCREEN.fill(WHITE)
        BG = pygame.image.load(r"C:\Users\zamic\Documents\UPM\TLS_GAME\TLS_GAME\Picture\Ask Name Background Image.png")
        BG = pygame.transform.scale(BG, (SCREENWIDTH, SCREENHEIGHT))  # Resize to fit screen if needed
        GAMESCREEN.blit(BG, (0, 0))

        # Display instructions
        display_message("Please enter your name:", 200, 200)
        pygame.draw.rect(GAMESCREEN, GRAY, (200, 280, 400, 50), border_radius=10)  # Input box with rounded edges

        # Calculate the position to center the text
        font = pygame.font.Font(None, 60)  # Font size for the input text
        text_surface = font.render(name, True, BLACK)
        text_width = text_surface.get_width()
        text_x = 200 + (400 - text_width) // 2  # Center text in the input box
        GAMESCREEN.blit(text_surface, (text_x, 285))  # Display typed name

        pygame.display.flip()

    return name


# Initialize the list to hold questions and answers
questions_and_answers = []
openFile()
ALPHABETBUTTONS = []

#  initialization of the pygame module
pygame.init()
# Load the background music (place this outside of the game loop)
pygame.mixer.music.load(r'C:\Users\zamic\Documents\UPM\TLS_GAME\TLS_GAME\Music\KM\Background Music.mp3')
pygame.mixer.music.play(-1, 0)  # Play the music in a loop


#  Game settings
SCREENWIDTH = 800
SCREENHEIGHT = 640
GRAY = (200, 200, 200)

# Fonts
font = pygame.font.Font(None, 50)

#  Display Initialization
GAMESCREEN = pygame.display.set_mode((SCREENWIDTH, SCREENHEIGHT))
pygame.display.set_caption('HANGMAN TLS GAME')


#  Game Variables and load functions
numberOfGuesses = 0
TotalScore = 0
chosenWord = selectWord(TotalScore)['Answer'].upper()
guessWord = [' ' for letter in chosenWord]
createAlphabet()
print(chosenWord)
print(guessWord)
mouseClicked = False
gameOver = False

# Load the background image
background = pygame.image.load(r'C:\Users\zamic\Documents\UPM\TLS_GAME\TLS_GAME\Picture\Background Image.png')  # Replace with the actual path of your image
background = pygame.transform.scale(background, (SCREENWIDTH, SCREENHEIGHT))  # Resize to fit screen if needed

# Ask the user for their name
playername = get_name()
print(f"Player Name: {playername}")  # For debugging/logging
client_socket.send(playername.encode('utf-8'))
client_socket.send(GAME_NAME.encode('utf-8'))

# Validate the name
while not playername:
    print("Name cannot be empty. Please try again.")
    player_name = input("Please enter your name to start the game: ").strip()

print(f"\nWelcome, {playername}! Let's start the game.")

# Main game loop
RUN = True
while RUN:

    # Blit the background image to the screen (replace black background)
    GAMESCREEN.blit(background, (0, 0))

    # Pygame event handling
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            RUN = False

        if event.type == pygame.MOUSEBUTTONDOWN:
            mouseClicked = True

            for item in ALPHABETBUTTONS:
                if item.imageRect.collidepoint(event.pos):
                    if item.letter in chosenWord:
                        for ind, let in enumerate(chosenWord):
                            if item.letter == let:
                                guessWord[ind] = item.letter
                    elif item.letter not in chosenWord and item.active:
                        numberOfGuesses += 1
                    item.active = False

        elif event.type == pygame.MOUSEBUTTONUP:
            mouseClicked = False

    drawLetterLines(chosenWord)
    drawAlphabet(ALPHABETBUTTONS)
    drawHangman(GAMESCREEN, numberOfGuesses)
    displayPlayerName(playername)

    if TotalScore == 0:
        displayQuestion(0)
    elif TotalScore == 1:
        displayQuestion(1)
    elif TotalScore == 2:
        displayQuestion(2)
    elif TotalScore == 3:
        displayQuestion(3)
    elif TotalScore == 4:
        displayQuestion(4)

    # Detect Mouse Collision with buttons
    for ALPHABETBUTTON in ALPHABETBUTTONS:
        if ALPHABETBUTTON.imageRect.collidepoint(pygame.mouse.get_pos()):
            ALPHABETBUTTON.mouseHighlight(GAMESCREEN)

    # Update the display screen
    pygame.display.update()

    # Check game over conditions
    if ''.join(guessWord) == chosenWord or numberOfGuesses == 6:
        gameOver = True
        endGame(TotalScore)  # Pass the index 'i' to endGame()

#pygame.quit()