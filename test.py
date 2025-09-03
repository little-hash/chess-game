import pygame
import sys
import os

# Initialize pygame
pygame.init()

# Constants
WIDTH, HEIGHT = 480, 520  # Increased height for score display
ROWS, COLS = 8, 8
SQUARE_SIZE = WIDTH // COLS

# Colors
LIGHT = (245, 245, 220)
DARK = (139, 69, 19)
MOVE_DOT = (0, 180, 0)
SEL_HI = (255, 215, 0)
RED = (220, 50, 50)   # white side
BLUE = (50, 80, 220)  # black side
CASTLE_COLOR = (180, 180, 0)  # Color for castling moves
SCORE_BG = (40, 40, 40)
SCORE_TEXT = (255, 255, 255)

# Screen
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Chess")

# Font for score display
font = pygame.font.SysFont('Arial', 24)

# -----------------------
# Piece values for scoring
# -----------------------
PIECE_VALUES = {
    'P': 1, 'p': 1,  # Pawns
    'N': 3, 'n': 3,  # Knights
    'B': 3, 'b': 3,  # Bishops
    'R': 5, 'r': 5,  # Rooks
    'Q': 9, 'q': 9,  # Queens
    'K': 0, 'k': 0   # Kings (not counted in material score)
}

# -----------------------
# Load piece images
# -----------------------
PIECE_IMAGES = {}
# Expecting: P, R, N, B, Q, K for white; p, r, n, b, q, k for black
for name in ["P", "R", "N", "B", "Q", "K",
             "p", "r", "n", "b", "q", "k"]:
    filepath = os.path.join("pieces", f"{name}.png")
    if not os.path.exists(filepath):
        print(f"⚠ Missing piece image: {filepath}")
    else:
        image = pygame.image.load(filepath)
        PIECE_IMAGES[name] = pygame.transform.scale(image, (SQUARE_SIZE, SQUARE_SIZE))

# -----------------------
# Drawing helpers
# -----------------------
def draw_board():
    # Draw chess board
    for r in range(ROWS):
        for c in range(COLS):
            rect = pygame.Rect(c*SQUARE_SIZE, r*SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE)
            color = LIGHT if (r + c) % 2 == 0 else DARK
            pygame.draw.rect(screen, color, rect)
    
    # Draw score area
    score_rect = pygame.Rect(0, HEIGHT - 40, WIDTH, 40)
    pygame.draw.rect(screen, SCORE_BG, score_rect)

def draw_score(red_score, blue_score):
    # Display scores at the bottom
    red_text = font.render(f"Red: {red_score}", True, RED)
    blue_text = font.render(f"Blue: {blue_score}", True, BLUE)
    screen.blit(red_text, (20, HEIGHT - 30))
    screen.blit(blue_text, (WIDTH - 100, HEIGHT - 30))

def square_center(rc):
    r, c = rc
    return (c*SQUARE_SIZE + SQUARE_SIZE//2, r*SQUARE_SIZE + SQUARE_SIZE//2)

def draw_selected_square(rc):
    r, c = rc
    pygame.draw.rect(screen, SEL_HI, (c*SQUARE_SIZE, r*SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE), 4)

def draw_move_dots(moves, special_moves=None):
    if special_moves is None:
        special_moves = {}
    
    for (r, c) in moves:
        cx, cy = square_center((r, c))
        if (r, c) in special_moves:
            # Draw a different color for special moves
            pygame.draw.circle(screen, CASTLE_COLOR, (cx, cy), 9)
        else:
            pygame.draw.circle(screen, MOVE_DOT, (cx, cy), 9)

def draw_pieces(pieces):
    for (r, c), piece in pieces.items():
        piece_type = piece['type']
        piece_color = piece['color']
        # Choose symbol for correct image
        symbol = piece_type.upper() if piece_color == RED else piece_type.lower()
        if symbol in PIECE_IMAGES:
            screen.blit(PIECE_IMAGES[symbol], (c * SQUARE_SIZE, r * SQUARE_SIZE))
        else:
            # fallback: draw a circle if missing image
            color = (255, 0, 0) if piece_color == RED else (0, 0, 255)
            pygame.draw.circle(screen, color, square_center((r, c)), SQUARE_SIZE//3)

# -----------------------
# Score calculation
# -----------------------
def calculate_score(pieces):
    red_score = 0
    blue_score = 0
    
    for piece in pieces.values():
        piece_type = piece['type']
        piece_color = piece['color']
        value = PIECE_VALUES[piece_type.upper()]  # Get value from our dictionary
        
        if piece_color == RED:
            red_score += value
        else:
            blue_score += value
    
    return red_score, blue_score

# -----------------------
# Move generation helpers
# -----------------------
def in_bounds(r, c): return 0 <= r < 8 and 0 <= c < 8
def is_empty(pieces, r, c): return (r, c) not in pieces
def is_enemy(pieces, r, c, my_color): return (r, c) in pieces and pieces[(r, c)]['color'] != my_color

def get_pawn_moves(pos, pieces, color, en_passant_target=None):
    r, c = pos
    moves = []
    direction = -1 if color == RED else 1
    start_row = 6 if color == RED else 1
    
    # forward 1
    fr, fc = r + direction, c
    if in_bounds(fr, fc) and is_empty(pieces, fr, fc):
        moves.append((fr, fc))
        # forward 2 from start
        fr2 = r + 2*direction
        if r == start_row and in_bounds(fr2, fc) and is_empty(pieces, fr2, fc):
            moves.append((fr2, fc))
    
    # captures
    for dc in (-1, 1):
        cr, cc = r + direction, c + dc
        if in_bounds(cr, cc) and is_enemy(pieces, cr, cc, color):
            moves.append((cr, cc))
    
    # En passant
    if en_passant_target:
        for dc in (-1, 1):
            if (r, c + dc) == en_passant_target:
                moves.append((r + direction, c + dc))
    
    return moves

def maybe_promote(pos, piece):
    r, _ = pos
    if piece['type'] == 'P':
        if piece['color'] == RED and r == 0:
            piece['type'] = 'Q'
        elif piece['color'] == BLUE and r == 7:
            piece['type'] = 'Q'

def get_rook_moves(pos, pieces, color):
    moves = []
    r, c = pos
    for dr, dc in [(-1,0), (1,0), (0,-1), (0,1)]:
        nr, nc = r+dr, c+dc
        while in_bounds(nr, nc):
            if is_empty(pieces, nr, nc): moves.append((nr, nc))
            elif is_enemy(pieces, nr, nc, color):
                moves.append((nr, nc)); break
            else: break
            nr += dr; nc += dc
    return moves

def get_bishop_moves(pos, pieces, color):
    moves = []
    r, c = pos
    for dr, dc in [(-1,-1), (-1,1), (1,-1), (1,1)]:
        nr, nc = r+dr, c+dc
        while in_bounds(nr, nc):
            if is_empty(pieces, nr, nc): moves.append((nr, nc))
            elif is_enemy(pieces, nr, nc, color):
                moves.append((nr, nc)); break
            else: break
            nr += dr; nc += dc
    return moves

def get_knight_moves(pos, pieces, color):
    moves = []
    r, c = pos
    for dr, dc in [(-2,-1), (-2,1), (2,-1), (2,1), (-1,-2), (-1,2), (1,-2), (1,2)]:
        nr, nc = r+dr, c+dc
        if in_bounds(nr, nc) and (is_empty(pieces, nr, nc) or is_enemy(pieces, nr, nc, color)):
            moves.append((nr, nc))
    return moves

def get_queen_moves(pos, pieces, color): return get_rook_moves(pos, pieces, color) + get_bishop_moves(pos, pieces, color)

def get_king_moves(pos, pieces, color, castling_rights):
    moves = []
    r, c = pos
    for dr, dc in [(-1,-1), (-1,0), (-1,1), (0,-1), (0,1), (1,-1), (1,0), (1,1)]:
        nr, nc = r+dr, c+dc
        if in_bounds(nr, nc) and (is_empty(pieces, nr, nc) or is_enemy(pieces, nr, nc, color)):
            moves.append((nr, nc))
    
    # Castling
    if color == RED:
        # Kingside castling
        if castling_rights['red_kingside'] and is_empty(pieces, 7, 5) and is_empty(pieces, 7, 6):
            if not is_in_check(pieces, color) and not is_in_check(move_piece_on_copy(pieces, (7, 4), (7, 5)), color):
                moves.append((7, 6))
        
        # Queenside castling
        if castling_rights['red_queenside'] and is_empty(pieces, 7, 1) and is_empty(pieces, 7, 2) and is_empty(pieces, 7, 3):
            if not is_in_check(pieces, color) and not is_in_check(move_piece_on_copy(pieces, (7, 4), (7, 3)), color):
                moves.append((7, 2))
    else:
        # Kingside castling
        if castling_rights['blue_kingside'] and is_empty(pieces, 0, 5) and is_empty(pieces, 0, 6):
            if not is_in_check(pieces, color) and not is_in_check(move_piece_on_copy(pieces, (0, 4), (0, 5)), color):
                moves.append((0, 6))
        
        # Queenside castling
        if castling_rights['blue_queenside'] and is_empty(pieces, 0, 1) and is_empty(pieces, 0, 2) and is_empty(pieces, 0, 3):
            if not is_in_check(pieces, color) and not is_in_check(move_piece_on_copy(pieces, (0, 4), (0, 3)), color):
                moves.append((0, 2))
    
    return moves

# -----------------------
# Check Detection
# -----------------------
def is_in_check(pieces, color):
    king_pos = None
    for pos, piece in pieces.items():
        if piece['type'] == 'K' and piece['color'] == color:
            king_pos = pos; break
    if not king_pos: return False
    for pos, piece in pieces.items():
        if piece['color'] != color:
            if piece['type'] == 'P': 
                # Pawns attack diagonally, not straight ahead
                direction = -1 if piece['color'] == RED else 1
                moves = []
                r, c = pos
                for dc in (-1, 1):
                    nr, nc = r + direction, c + dc
                    if in_bounds(nr, nc):
                        moves.append((nr, nc))
            elif piece['type'] == 'R': moves = get_rook_moves(pos, pieces, piece['color'])
            elif piece['type'] == 'B': moves = get_bishop_moves(pos, pieces, piece['color'])
            elif piece['type'] == 'N': moves = get_knight_moves(pos, pieces, piece['color'])
            elif piece['type'] == 'Q': moves = get_queen_moves(pos, pieces, piece['color'])
            elif piece['type'] == 'K': moves = get_king_moves(pos, pieces, piece['color'], {'red_kingside': False, 'red_queenside': False, 'blue_kingside': False, 'blue_queenside': False})
            else: moves = []
            if king_pos in moves: return True
    return False

def move_piece_on_copy(pieces, start, end):
    new_pieces = pieces.copy()
    piece = new_pieces[start]
    del new_pieces[start]
    if end in new_pieces: del new_pieces[end]
    new_pieces[end] = piece
    return new_pieces

# -----------------------
# Setup – Full chess starting position
# -----------------------
pieces = {}

# Pawns
for c in range(8):
    pieces[(6, c)] = {'type': 'P', 'color': RED, 'moved': False}   # Red pawns (bottom, row 6)
    pieces[(1, c)] = {'type': 'P', 'color': BLUE, 'moved': False}  # Blue pawns (top, row 1)

# Rooks
pieces[(7, 0)] = {'type': 'R', 'color': RED, 'moved': False}
pieces[(7, 7)] = {'type': 'R', 'color': RED, 'moved': False}
pieces[(0, 0)] = {'type': 'R', 'color': BLUE, 'moved': False}
pieces[(0, 7)] = {'type': 'R', 'color': BLUE, 'moved': False}

# Knights
pieces[(7, 1)] = {'type': 'N', 'color': RED, 'moved': False}
pieces[(7, 6)] = {'type': 'N', 'color': RED, 'moved': False}
pieces[(0, 1)] = {'type': 'N', 'color': BLUE, 'moved': False}
pieces[(0, 6)] = {'type': 'N', 'color': BLUE, 'moved': False}

# Bishops
pieces[(7, 2)] = {'type': 'B', 'color': RED, 'moved': False}
pieces[(7, 5)] = {'type': 'B', 'color': RED, 'moved': False}
pieces[(0, 2)] = {'type': 'B', 'color': BLUE, 'moved': False}
pieces[(0, 5)] = {'type': 'B', 'color': BLUE, 'moved': False}

# Queens
pieces[(7, 3)] = {'type': 'Q', 'color': RED, 'moved': False}
pieces[(0, 3)] = {'type': 'Q', 'color': BLUE, 'moved': False}

# Kings
pieces[(7, 4)] = {'type': 'K', 'color': RED, 'moved': False}
pieces[(0, 4)] = {'type': 'K', 'color': BLUE, 'moved': False}

# Game state
selected = None
legal_moves = []
special_moves = {}  # Track special moves (castling, en passant)
turn = RED
castling_rights = {
    'red_kingside': True,
    'red_queenside': True,
    'blue_kingside': True,
    'blue_queenside': True
}
en_passant_target = None  # Square where en passant is possible
last_move = None

# -----------------------
# Main loop
# -----------------------
clock = pygame.time.Clock()
running = True
while running:
    clock.tick(60)
    for event in pygame.event.get():
        if event.type == pygame.QUIT: running = False; break

        if event.type == pygame.MOUSEBUTTONDOWN:
            mx, my = pygame.mouse.get_pos()
            # Only process clicks on the board area (not the score area)
            if my < HEIGHT - 40:
                c, r = mx // SQUARE_SIZE, my // SQUARE_SIZE
                clicked = (r, c)

                if selected and clicked in legal_moves:
                    piece = pieces[selected]
                    start_pos = selected
                    end_pos = clicked
                    
                    # Handle castling
                    if piece['type'] == 'K' and abs(selected[1] - clicked[1]) == 2:
                        # Kingside castling
                        if clicked[1] == 6:
                            rook_pos = (selected[0], 7)
                            rook = pieces[rook_pos]
                            del pieces[rook_pos]
                            pieces[(selected[0], 5)] = rook
                        # Queenside castling
                        else:
                            rook_pos = (selected[0], 0)
                            rook = pieces[rook_pos]
                            del pieces[rook_pos]
                            pieces[(selected[0], 3)] = rook
                    
                    # Handle en passant
                    if piece['type'] == 'P' and clicked == en_passant_target:
                        # Remove the captured pawn
                        capture_row = selected[0]  # The row of the capturing pawn
                        capture_col = clicked[1]   # The column of the captured pawn
                        del pieces[(capture_row, capture_col)]
                    
                    # Move the piece
                    if clicked in pieces: 
                        del pieces[clicked]
                    del pieces[selected]
                    pieces[clicked] = piece
                    
                    # Update moved status
                    pieces[clicked]['moved'] = True
                    
                    # Update castling rights
                    if piece['type'] == 'K':
                        if piece['color'] == RED:
                            castling_rights['red_kingside'] = False
                            castling_rights['red_queenside'] = False
                        else:
                            castling_rights['blue_kingside'] = False
                            castling_rights['blue_queenside'] = False
                    elif piece['type'] == 'R':
                        if piece['color'] == RED:
                            if selected == (7, 0):
                                castling_rights['red_queenside'] = False
                            elif selected == (7, 7):
                                castling_rights['red_kingside'] = False
                        else:
                            if selected == (0, 0):
                                castling_rights['blue_queenside'] = False
                            elif selected == (0, 7):
                                castling_rights['blue_kingside'] = False
                    
                    # Set en passant target if pawn moved two squares
                    if piece['type'] == 'P' and abs(start_pos[0] - end_pos[0]) == 2:
                        direction = -1 if piece['color'] == RED else 1
                        en_passant_target = (start_pos[0] + direction, start_pos[1])
                    else:
                        en_passant_target = None
                    
                    # Update last move
                    last_move = (start_pos, end_pos)
                    
                    # Check for promotion
                    maybe_promote(clicked, piece)
                    
                    # Switch turns
                    turn = BLUE if turn == RED else RED
                    
                    # Check for check and checkmate
                    if is_in_check(pieces, turn):
                        has_legal_move = False
                        for pos, p in pieces.items():
                            if p['color'] == turn:
                                if p['type'] == 'P': 
                                    moves = get_pawn_moves(pos, pieces, p['color'], en_passant_target)
                                elif p['type'] == 'R': moves = get_rook_moves(pos, pieces, p['color'])
                                elif p['type'] == 'B': moves = get_bishop_moves(pos, pieces, p['color'])
                                elif p['type'] == 'N': moves = get_knight_moves(pos, pieces, p['color'])
                                elif p['type'] == 'Q': moves = get_queen_moves(pos, pieces, p['color'])
                                elif p['type'] == 'K': 
                                    moves = get_king_moves(pos, pieces, p['color'], castling_rights)
                                else: moves = []
                                
                                for m in moves:
                                    if not is_in_check(move_piece_on_copy(pieces, pos, m), turn):
                                        has_legal_move = True
                                        break
                                if has_legal_move:
                                    break
                        
                        if not has_legal_move:
                            print("✅ CHECKMATE! Game over.")
                            running = False
                    
                    selected = None
                    legal_moves = []
                    special_moves = {}

                elif clicked in pieces and pieces[clicked]['color'] == turn:
                    selected = clicked
                    piece = pieces[clicked]
                    
                    if piece['type'] == 'P': 
                        moves = get_pawn_moves(clicked, pieces, piece['color'], en_passant_target)
                    elif piece['type'] == 'R': moves = get_rook_moves(clicked, pieces, piece['color'])
                    elif piece['type'] == 'B': moves = get_bishop_moves(clicked, pieces, piece['color'])
                    elif piece['type'] == 'N': moves = get_knight_moves(clicked, pieces, piece['color'])
                    elif piece['type'] == 'Q': moves = get_queen_moves(clicked, pieces, piece['color'])
                    elif piece['type'] == 'K': 
                        moves = get_king_moves(clicked, pieces, piece['color'], castling_rights)
                        # Identify castling moves
                        special_moves = {}
                        for move in moves:
                            if abs(clicked[1] - move[1]) == 2:
                                special_moves[move] = 'castle'
                    else: moves = []
                    
                    # Filter moves that would put or leave the king in check
                    legal_moves = []
                    for m in moves:
                        if not is_in_check(move_piece_on_copy(pieces, clicked, m), piece['color']):
                            legal_moves.append(m)
                else:
                    selected = None
                    legal_moves = []
                    special_moves = {}

    # Calculate scores
    red_score, blue_score = calculate_score(pieces)
    
    # Draw everything
    draw_board()
    if selected: draw_selected_square(selected)
    draw_pieces(pieces)
    draw_move_dots(legal_moves, special_moves)
    draw_score(red_score, blue_score)
    
    pygame.display.flip()

pygame.quit()
sys.exit()