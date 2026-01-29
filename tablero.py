import pygame
import chess
from typing import List, Tuple, Optional, Dict
from enum import Enum
import os

class Color(Enum):
    BLANCO = True
    NEGRO = False

class GestorRecursos:
    def __init__(self):
        self.imagenes = {}
        self.directorio_actual = os.path.dirname(os.path.abspath(__file__))
        self.cargar_imagenes()
        
    def cargar_imagenes(self):
        self.directorio_imagenes = os.path.join(self.directorio_actual, "images")
        if not os.path.exists(self.directorio_imagenes):
            os.makedirs(self.directorio_imagenes)
            
        nombres_imagenes = {
            "R_BLANCO": "torre_blanca.png",
            "N_BLANCO": "caballo_blanco.png",
            "B_BLANCO": "alfil_blanco.png",
            "Q_BLANCO": "reina_blanca.png",
            "K_BLANCO": "rey_blanco.png",
            "P_BLANCO": "peon_blanco.png",
            "R_NEGRO": "torre_negra.png",
            "N_NEGRO": "caballo_negro.png",
            "B_NEGRO": "alfil_negro.png",
            "Q_NEGRO": "reina_negra.png",
            "K_NEGRO": "rey_negro.png",
            "P_NEGRO": "peon_negro.png"
        }
        
        for nombre, archivo in nombres_imagenes.items():
            ruta_completa = os.path.join(self.directorio_imagenes, archivo)
            try:
                imagen = pygame.image.load(ruta_completa).convert_alpha()
                imagen = pygame.transform.scale(imagen, (60, 60))
                self.imagenes[nombre] = imagen
            except pygame.error:
                # Fallback: Create colored square
                self.imagenes[nombre] = pygame.Surface((60, 60), pygame.SRCALPHA)
                color = (139, 69, 19) if "NEGRO" in nombre else (240, 217, 181)
                pygame.draw.rect(self.imagenes[nombre], color, (0, 0, 60, 60))
                
    def obtener_imagen(self, piece: chess.Piece) -> pygame.Surface:
        if piece is None:
            return None
        
        tipo = piece.symbol().upper()
        color = "BLANCO" if piece.color == chess.WHITE else "NEGRO"
        nombre_imagen = f"{tipo}_{color}"
        
        return self.imagenes.get(nombre_imagen)

class Tablero:
    def __init__(self, gestor_recursos: GestorRecursos):
        self.board = chess.Board()
        self.gestor_recursos = gestor_recursos
        
    def obtener_pieza_en(self, x: int, y: int) -> Optional[chess.Piece]:
        # Convert grid coordinates (x, y) to chess square index
        # x: 0-7 (a-h), y: 0-7 (1-8, but from top in pygame usually? No, let's check main.py)
        # In main.py: 
        # (0,0) is top-left.
        # In chess: square 0 is a1 (bottom-left).
        # We need to map (x, y) from top-left to chess square.
        # x=0 -> file a (0). y=0 -> rank 8 (7).
        # square = rank * 8 + file
        # rank = 7 - y
        # file = x
        file = x
        rank = 7 - y
        square = chess.square(file, rank)
        return self.board.piece_at(square)

    def realizar_movimiento(self, origen: Tuple[int, int], destino: Tuple[int, int], promocion: Optional[chess.PieceType] = None) -> bool:
        move = self._crear_movimiento(origen, destino, promocion)
        
        if move in self.board.legal_moves:
            self.board.push(move)
            return True
        
        # Check for promotion (auto-promote to Queen for simplicity in GUI if not specified)
        if not promocion and self._es_promocion(move):
            move.promotion = chess.QUEEN
            if move in self.board.legal_moves:
                self.board.push(move)
                return True
                
        return False
    
    def _crear_movimiento(self, origen: Tuple[int, int], destino: Tuple[int, int], promocion: Optional[chess.PieceType] = None) -> chess.Move:
        from_square = chess.square(origen[0], 7 - origen[1])
        to_square = chess.square(destino[0], 7 - destino[1])
        return chess.Move(from_square, to_square, promotion=promocion)

    def _es_promocion(self, move: chess.Move) -> bool:
        piece = self.board.piece_at(move.from_square)
        if piece and piece.piece_type == chess.PAWN:
            rank = chess.square_rank(move.to_square)
            if (piece.color == chess.WHITE and rank == 7) or (piece.color == chess.BLACK and rank == 0):
                return True
        return False

    def obtener_movimientos_validos(self, origen: Tuple[int, int]) -> List[Tuple[int, int]]:
        from_square = chess.square(origen[0], 7 - origen[1])
        piece = self.board.piece_at(from_square)
        
        if not piece or piece.color != self.board.turn:
            return []
            
        movimientos = []
        for move in self.board.legal_moves:
            if move.from_square == from_square:
                # Convert back to (x, y)
                # file = square % 8, rank = square // 8
                # x = file, y = 7 - rank
                dest_file = chess.square_file(move.to_square)
                dest_rank = chess.square_rank(move.to_square)
                movimientos.append((dest_file, 7 - dest_rank))
                
        return movimientos

    def esta_en_jaque(self) -> bool:
        return self.board.is_check()

    def esta_en_jaque_mate(self) -> bool:
        return self.board.is_checkmate()
    
    def es_empate(self) -> bool:
        return self.board.is_stalemate() or self.board.is_insufficient_material() or self.board.is_seventyfive_moves() or self.board.is_fivefold_repetition()

    def obtener_turno(self) -> str:
        return "Blancas" if self.board.turn == chess.WHITE else "Negras"
        
    def obtener_estado(self) -> str:
        if self.board.is_checkmate():
            return "Jaque Mate"
        if self.board.is_check():
            return "Jaque"
        if self.es_empate():
            return "Empate"
        return "Jugando"


class InterfazUsuario:
    def __init__(self):
        pygame.init()
        self.ancho = 800
        self.alto = 800
        self.pantalla = pygame.display.set_mode((self.ancho, self.alto))
        pygame.display.set_caption('Ajedrez')
        self.gestor_recursos = GestorRecursos()
        self.tablero = Tablero(self.gestor_recursos)
        self.cuadrado_tamano = self.ancho // 8
        self.colores = {
            'claro': (240, 217, 181),
            'oscuro': (180, 136, 99),
            'seleccionado': (100, 249, 83),
            'jaque': (255, 0, 0)
        }
         
    def manejar_eventos(self) -> Tuple[bool, Optional[Tuple[int, int]]]:
        try:
            for evento in pygame.event.get():
                if evento.type == pygame.QUIT:
                    return False, None
                elif evento.type == pygame.MOUSEBUTTONDOWN:
                    x = evento.pos[0] // self.cuadrado_tamano
                    y = evento.pos[1] // self.cuadrado_tamano
                    return True, (x, y)
            return True, None
        except Exception as e:
            print(f"Error en manejar_eventos: {e}")
            return True, None
        
    def dibujar_tablero(self):
        for i in range(8):
            for j in range(8):
                color = self.colores['claro'] if (i+j)%2 == 0 else self.colores['oscuro']
                pygame.draw.rect(self.pantalla, color, 
                               (i*self.cuadrado_tamano, j*self.cuadrado_tamano, 
                                self.cuadrado_tamano, self.cuadrado_tamano))
                
                # Dibujar piezas
                casilla = self.tablero.casillas.get((i, j))
                if casilla and casilla.imagen:
                    rect = casilla.imagen.get_rect()
                    rect.center = (
                        i * self.cuadrado_tamano + self.cuadrado_tamano // 2,
                        j * self.cuadrado_tamano + self.cuadrado_tamano // 2
                    )
                    self.pantalla.blit(casilla.imagen, rect)

def main():
    try:
        interfaz = InterfazUsuario()
        ejecutando = True
        seleccionado = None
        
        while ejecutando:
            continuar, click = interfaz.manejar_eventos()
            if not continuar:
                break
                
            if click:
                if seleccionado is None:
                    seleccionado = click
                else:
                    if interfaz.tablero.realizar_movimiento(seleccionado, click):
                        seleccionado = None
                    else:
                        seleccionado = click
                        
            interfaz.dibujar_tablero()
            pygame.display.flip()
            
    except pygame.error as e:
        print(f"Error de Pygame: {e}")
    except Exception as e:
        print(f"Error inesperado: {e}")
    finally:
        pygame.quit()

if __name__ == "__main__":
    main()