import pygame
import sys
from tablero import Tablero, GestorRecursos
from ai import AI

class InterfazUsuario:
    def __init__(self):
        pygame.init()
        self.ancho = 600
        self.alto = 650
        self.pantalla = pygame.display.set_mode((self.ancho, self.alto))
        pygame.display.set_caption('Ajedrez Kaggle Edition')
        self.gestor_recursos = GestorRecursos()
        self.tablero = Tablero(self.gestor_recursos)
        print("Inicializando AI con Árbol de Decisiones...")
        self.ai = AI(depth=2)
        self.ai_activo = False # AI plays Black if active
        self.cuadrado_tamano = self.ancho // 8
        self.colores = {
            'claro': (240, 217, 181),
            'oscuro': (180, 136, 99),
            'seleccionado': (100, 249, 83),
            'jaque': (255, 0, 0),
            'texto': (50, 50, 50),
            'fondo_info': (220, 220, 220)
        }
        pygame.font.init()
        self.fuente = pygame.font.SysFont('Arial', 24)
         
    def manejar_eventos(self):
        try:
            for evento in pygame.event.get():
                if evento.type == pygame.QUIT:
                    return False, None
                elif evento.type == pygame.KEYDOWN:
                    if evento.key == pygame.K_a:
                        self.ai_activo = not self.ai_activo
                        print(f"AI Activo: {self.ai_activo}")
                    elif evento.key == pygame.K_r:
                        self.tablero = Tablero(self.gestor_recursos) # Reset
                        print("Juego reiniciado")
                elif evento.type == pygame.MOUSEBUTTONDOWN:
                    x = evento.pos[0] // self.cuadrado_tamano
                    y = evento.pos[1] // self.cuadrado_tamano
                    # Ensure click is within board
                    if 0 <= x < 8 and 0 <= y < 8:
                        return True, (x, y)
            return True, None
        except Exception as e:
            print(f"Error en manejar_eventos: {e}")
            return True, None
        
    def dibujar_tablero(self, seleccionado=None):
        self.pantalla.fill(self.colores['fondo_info'])
        
        for i in range(8):
            for j in range(8):
                color = self.colores['claro'] if (i+j)%2 == 0 else self.colores['oscuro']
                
                if seleccionado and seleccionado == (i, j):
                    color = self.colores['seleccionado']
                    
                pygame.draw.rect(self.pantalla, color, 
                               (i*self.cuadrado_tamano, j*self.cuadrado_tamano, 
                                self.cuadrado_tamano, self.cuadrado_tamano))
                
                # Dibujar piezas
                pieza = self.tablero.obtener_pieza_en(i, j)
                imagen = self.gestor_recursos.obtener_imagen(pieza)
                if imagen:
                    rect = imagen.get_rect()
                    rect.center = (
                        i * self.cuadrado_tamano + self.cuadrado_tamano // 2,
                        j * self.cuadrado_tamano + self.cuadrado_tamano // 2
                    )
                    self.pantalla.blit(imagen, rect)
        
        self.dibujar_informacion()
    
    def dibujar_informacion(self):
        pygame.draw.rect(self.pantalla, self.colores['fondo_info'], 
                       (0, 600, self.ancho, 50))
        
        turno_texto = f"Turno: {self.tablero.obtener_turno()}"
        texto_superficie = self.fuente.render(turno_texto, True, self.colores['texto'])
        self.pantalla.blit(texto_superficie, (20, 610))
        
        estado_texto = f"Estado: {self.tablero.obtener_estado()}"
        texto_superficie = self.fuente.render(estado_texto, True, self.colores['texto'])
        self.pantalla.blit(texto_superficie, (300, 610))
        
        ai_texto = f"AI: {'ON' if self.ai_activo else 'OFF'} (Press 'A')"
        texto_superficie = self.fuente.render(ai_texto, True, self.colores['texto'])
        self.pantalla.blit(texto_superficie, (450, 610))

def main():
    try:
        interfaz = InterfazUsuario()
        ejecutando = True
        seleccionado = None
        
        while ejecutando:
            # AI Logic
            if interfaz.ai_activo and interfaz.tablero.board.turn == False: # False is Black in python-chess? No, chess.BLACK is False.
                # Wait, chess.WHITE is True, chess.BLACK is False.
                # So if turn is False (Black) and AI active
                pygame.event.pump() # Keep window responsive
                move = interfaz.ai.get_best_move(interfaz.tablero.board)
                if move:
                    interfaz.tablero.board.push(move)
                    seleccionado = None
                
            continuar, click = interfaz.manejar_eventos()
            if not continuar:
                break
                
            if click and (not interfaz.ai_activo or interfaz.tablero.board.turn == True): # Only handle clicks if human turn
                if seleccionado is None:
                    # Select if piece exists and is own color
                    pieza = interfaz.tablero.obtener_pieza_en(click[0], click[1])
                    if pieza and pieza.color == interfaz.tablero.board.turn:
                        seleccionado = click
                else:
                    # Try to move
                    if interfaz.tablero.realizar_movimiento(seleccionado, click):
                        seleccionado = None
                    else:
                        # If invalid move, check if selecting another own piece
                        pieza = interfaz.tablero.obtener_pieza_en(click[0], click[1])
                        if pieza and pieza.color == interfaz.tablero.board.turn:
                            seleccionado = click
                        else:
                            seleccionado = None
                        
            interfaz.dibujar_tablero(seleccionado)
            pygame.display.flip()
            
    except Exception as e:
        print(f"Error inesperado: {e}")
        import traceback
        traceback.print_exc()
    finally:
        pygame.quit()

if __name__ == "__main__":
    main()