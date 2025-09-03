Overview
 This is a complete chess game implementation using Pygame with standard chess rules, including move validation, check detection, and checkmate verification.

Features
Complete chess board with all standard pieces

Legal move generation for all piece types

Check and checkmate detection

Visual indicators for selected pieces and valid moves

Pawn promotion to queen

Turn-based gameplay

###--File Structure
text
chess_game.py    # Main game file
pieces/          # Directory for piece images
  - P.png        # White pawn
  - R.png        # White rook
  - N.png        # White knight
  - B.png        # White bishop
  - Q.png        # White queen
  - K.png        # White king
  - p.png        # Black pawn
  - r.png        # Black rook
  - n.png        # Black knight
  - b.png        # Black bishop
  - q.png        # Black queen
  - k.png        # Black king
Code Structure
Initialization
Sets up Pygame and creates a 480×480 pixel window

Defines color constants for the board and pieces

Loads and scales piece images from the pieces directory

Board Representation
Uses an 8×8 grid system

Pieces are stored in a dictionary with (row, column) coordinates as keys

Each piece is represented as a dictionary with 'type' and 'color' properties

Core Functions
Drawing Functions
draw_board(): Renders the checkerboard pattern

draw_selected_square(rc): Highlights the selected square

draw_move_dots(moves): Shows valid moves as green dots

draw_pieces(pieces): Renders all pieces on the board

Move Generation
Functions for each piece type to generate legal moves:

get_pawn_moves()

get_rook_moves()

get_bishop_moves()

get_knight_moves()

get_queen_moves()

get_king_moves()

maybe_promote(): Handles pawn promotion to queen

Game Logic
is_in_check(): Determines if a king is in check

move_piece_on_copy(): Creates a hypothetical board state for move validation

Game Loop
Handles mouse clicks to select pieces and make moves

Validates moves based on current board state and check conditions

Alternates turns between players

Detects checkmate and ends the game

Setup Instructions
Ensure you have Python and Pygame installed:

text
pip install pygame
Create a "pieces" directory with all required piece images

Run the script to start the game

How to Play
Click on a piece to select it (valid moves will be shown as green dots)

Click on a valid move destination to move the piece

The game alternates between red (white) and blue (black) pieces

Pawns automatically promote to queens when reaching the opposite side

The game detects check and checkmate conditions

Customization
Adjust WIDTH and HEIGHT constants to change board size

Modify color constants to change the visual appearance

Add additional piece images with different styles

Error Handling
The code includes fallback rendering if piece images are missing

Move validation prevents illegal moves that would leave the king in check