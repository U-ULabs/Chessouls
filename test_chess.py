import unittest
from tablero import Tablero, GestorRecursos
from ai import AI
import chess
import pygame

# Mock GestorRecursos to avoid loading images
class MockGestorRecursos:
    def __init__(self):
        self.imagenes = {}
    def obtener_imagen(self, piece):
        return None

class TestChess(unittest.TestCase):
    def setUp(self):
        pygame.init()
        self.gestor = MockGestorRecursos()
        self.tablero = Tablero(self.gestor)
        self.ai = AI(depth=1)

    def test_initial_state(self):
        self.assertEqual(self.tablero.obtener_turno(), "Blancas")
        self.assertEqual(self.tablero.obtener_estado(), "Jugando")
        # Check piece at e2 (pawn)
        # e2 is file 4 (e), rank 1 (2).
        # In our grid (x, y): x=4, y=6 (since y=0 is rank 8)
        # Let's verify our coordinate system in tablero.py
        # obtener_pieza_en(x, y) -> file=x, rank=7-y
        # e2: file=4, rank=1. So x=4, y=6.
        piece = self.tablero.obtener_pieza_en(4, 6)
        self.assertIsNotNone(piece)
        self.assertEqual(piece.piece_type, chess.PAWN)
        self.assertEqual(piece.color, chess.WHITE)

    def test_move_execution(self):
        # Move e2 to e4
        # e2: (4, 6) -> e4: (4, 4)
        success = self.tablero.realizar_movimiento((4, 6), (4, 4))
        self.assertTrue(success)
        self.assertEqual(self.tablero.obtener_turno(), "Negras")
        
        # Check piece at e4
        piece = self.tablero.obtener_pieza_en(4, 4)
        self.assertIsNotNone(piece)
        self.assertEqual(piece.piece_type, chess.PAWN)

    def test_ai_move(self):
        move = self.ai.get_best_move(self.tablero.board)
        self.assertIsNotNone(move)
        self.assertIn(move, self.tablero.board.legal_moves)

if __name__ == '__main__':
    unittest.main()
