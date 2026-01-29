import chess
import random
import numpy as np
from sklearn.tree import DecisionTreeClassifier

class AI:
    def __init__(self, depth=2):
        self.depth = depth
        self.model = DecisionTreeClassifier()
        self.is_trained = False
        # Train with dummy data initially so it doesn't crash
        self._train_dummy()

    def _board_to_features(self, board: chess.Board):
        # Convert board to 64-element array
        # 0: Empty, 1: White Pawn, -1: Black Pawn, etc.
        piece_map = {
            chess.PAWN: 1, chess.KNIGHT: 3, chess.BISHOP: 3,
            chess.ROOK: 5, chess.QUEEN: 9, chess.KING: 100
        }
        features = []
        for square in chess.SQUARES:
            piece = board.piece_at(square)
            if piece:
                val = piece_map.get(piece.piece_type, 0)
                features.append(val if piece.color == chess.WHITE else -val)
            else:
                features.append(0)
        return np.array(features).reshape(1, -1)

    def _train_dummy(self):
        # Create some random boards and random labels (0: Bad, 1: Good)
        X = np.random.randint(-10, 10, size=(10, 64))
        y = np.random.randint(0, 2, size=(10,))
        self.model.fit(X, y)
        self.is_trained = True
        print("AI: Decision Tree initialized with dummy data.")

    def get_best_move(self, board: chess.Board) -> chess.Move:
        best_move = None
        best_value = -float('inf')
        alpha = -float('inf')
        beta = float('inf')
        
        moves = list(board.legal_moves)
        if not moves:
            return None
            
        random.shuffle(moves)
        
        for move in moves:
            board.push(move)
            value = -self._minimax(board, self.depth - 1, -beta, -alpha)
            board.pop()
            
            if value > best_value:
                best_value = value
                best_move = move
            
            alpha = max(alpha, value)
            
        return best_move

    def _minimax(self, board: chess.Board, depth: int, alpha: float, beta: float) -> float:
        if depth == 0 or board.is_game_over():
            return self._evaluate(board)
            
        max_eval = -float('inf')
        for move in board.legal_moves:
            board.push(move)
            eval = -self._minimax(board, depth - 1, -beta, -alpha)
            board.pop()
            
            max_eval = max(max_eval, eval)
            alpha = max(alpha, eval)
            if beta <= alpha:
                break
                
        return max_eval

    def _evaluate(self, board: chess.Board) -> float:
        if board.is_checkmate():
            return -9999
        if board.is_stalemate():
            return 0
            
        # Use Decision Tree for evaluation
        # The model predicts class 1 (Good for White) or 0 (Bad for White)
        # We need a continuous score. Let's use predict_proba.
        features = self._board_to_features(board)
        # Prob of class 1 (Good for White)
        prob_white_wins = self.model.predict_proba(features)[0][1] 
        
        # Convert prob (0-1) to score (-100 to 100)
        score = (prob_white_wins - 0.5) * 200
        
        # Adjust for turn
        if board.turn == chess.BLACK:
            return -score
        return score

