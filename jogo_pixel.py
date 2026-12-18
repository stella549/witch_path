"""
WITCH PATH - versão com interface em pixel art.

Como rodar:
    pip install pygame
    python jogo_pixel.py

Controles:
    Setas / WASD .......... escolher opção
    ENTER / ESPAÇO / Z .... confirmar / avançar texto
    Mouse ................. também funciona (passar por cima e clicar)
    F11 ................... tela cheia
    ESC ................... sair

Tudo (sprites, fonte, cenários e sons) é gerado pelo próprio código,
então não precisa de nenhum arquivo de imagem ou áudio.
"""
import math
import random
import sys
from array import array

import pygame

# ============================================================
#  CONFIGURAÇÕES DA TELA
# ============================================================
LARGURA, ALTURA = 320, 180      # resolução "de verdade" do pixel art
HUD_H = 14                      # barra de cima (nome, itens, vida)
CENA_Y = HUD_H
CENA_H = 106                    # área do cenário
CAIXA_Y = CENA_Y + CENA_H       # caixa de texto embaixo
CHAO = 78                       # y (dentro da cena) onde começa o chão
PE = 97                         # y (dentro da cena) dos pés dos personagens
FPS = 60

COR_PRETO = (12, 10, 20)
COR_CONTORNO = (26, 20, 35)
COR_TEXTO = (244, 240, 232)
COR_DESTAQUE = (245, 209, 74)
COR_OPCAO = (178, 166, 210)
COR_CAIXA = (28, 22, 52)
COR_BORDA = (138, 92, 199)
COR_HUD = (20, 16, 36)
COR_PEDRA = (110, 104, 130)
COR_PEDRA_ESC = (70, 64, 88)

PALETA = {
    'k': COR_CONTORNO,
    'p': (91, 58, 140),   'P': (138, 92, 199),   # roxo
    's': (242, 199, 165),                        # pele
    'o': (224, 112, 58),                         # cabelo laranja
    'g': (95, 160, 78),   'G': (47, 107, 58),    # verde
    'r': (194, 59, 59),   'R': (122, 31, 43),    # vermelho
    'y': (245, 209, 74),  'Y': (201, 154, 46),   # amarelo / ouro
    'w': (244, 240, 232),                        # branco
    'b': (79, 164, 216),  'B': (42, 79, 138),    # azul
    'c': (143, 227, 240),                        # ciano
    'n': (122, 74, 42),   'N': (74, 44, 26),     # marrom
    'e': (139, 139, 158), 'E': (75, 75, 94),     # cinza
    'l': (184, 184, 200),                        # cinza claro
    'm': (255, 127, 191), 'M': (190, 60, 140),   # rosa
}


def clarear(c, v):
    return tuple(max(0, min(255, x + v)) for x in c[:3])


def misturar(a, b, k):
    return tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3))


# ============================================================
#  FONTE BITMAP (5x7, maiúsculas, com acentos)
# ============================================================
FONTE_DADOS = {
    'A': ".###. #...# #...# ##### #...# #...# #...#",
    'B': "####. #...# #...# ####. #...# #...# ####.",
    'C': ".###. #...# #.... #.... #.... #...# .###.",
    'D': "####. #...# #...# #...# #...# #...# ####.",
    'E': "##### #.... #.... ####. #.... #.... #####",
    'F': "##### #.... #.... ####. #.... #.... #....",
    'G': ".###. #...# #.... #.### #...# #...# .####",
    'H': "#...# #...# #...# ##### #...# #...# #...#",
    'I': "### .#. .#. .#. .#. .#. ###",
    'J': "..### ...#. ...#. ...#. #..#. #..#. .##..",
    'K': "#...# #..#. #.#.. ##... #.#.. #..#. #...#",
    'L': "#.... #.... #.... #.... #.... #.... #####",
    'M': "#...# ##.## #.#.# #.#.# #...# #...# #...#",
    'N': "#...# #...# ##..# #.#.# #..## #...# #...#",
    'O': ".###. #...# #...# #...# #...# #...# .###.",
    'P': "####. #...# #...# ####. #.... #.... #....",
    'Q': ".###. #...# #...# #...# #.#.# #..#. .##.#",
    'R': "####. #...# #...# ####. #.#.. #..#. #...#",
    'S': ".#### #.... #.... .###. ....# ....# ####.",
    'T': "##### ..#.. ..#.. ..#.. ..#.. ..#.. ..#..",
    'U': "#...# #...# #...# #...# #...# #...# .###.",
    'V': "#...# #...# #...# #...# #...# .#.#. ..#..",
    'W': "#...# #...# #...# #.#.# #.#.# #.#.# .#.#.",
    'X': "#...# #...# .#.#. ..#.. .#.#. #...# #...#",
    'Y': "#...# #...# .#.#. ..#.. ..#.. ..#.. ..#..",
    'Z': "##### ....# ...#. ..#.. .#... #.... #####",
    '0': ".###. #...# #..## #.#.# ##..# #...# .###.",
    '1': "..#.. .##.. ..#.. ..#.. ..#.. ..#.. .###.",
    '2': ".###. #...# ....# ...#. ..#.. .#... #####",
    '3': "####. ....# ....# .###. ....# ....# ####.",
    '4': "...#. ..##. .#.#. #..#. ##### ...#. ...#.",
    '5': "##### #.... ####. ....# ....# #...# .###.",
    '6': ".###. #.... #.... ####. #...# #...# .###.",
    '7': "##### ....# ...#. ..#.. .#... .#... .#...",
    '8': ".###. #...# #...# .###. #...# #...# .###.",
    '9': ".###. #...# #...# .#### ....# ....# .###.",
    '.': ". . . . . . #",
    ',': ".. .. .. .. .# .# #.",
    '!': "# # # # # . #",
    '?': ".###. #...# ....# ...#. ..#.. ..... ..#..",
    ':': ". # . . . # .",
    ';': ".. .# .. .. .. .# #.",
    '-': "... ... ... ### ... ... ...",
    '+': "..... ..#.. ..#.. ##### ..#.. ..#.. .....",
    '/': "....# ...#. ...#. ..#.. .#... .#... #....",
    '(': ".# #. #. #. #. #. .#",
    ')': "#. .# .# .# .# .# #.",
    "'": "# # . . . . .",
    '"': "#.# #.# ... ... ... ... ...",
    '_': "..... ..... ..... ..... ..... ..... #####",
    '>': "#... .#.. ..#. ...# ..#. .#.. #...",
    '<': "...# ..#. .#.. #... .#.. ..#. ...#",
}

# acentos: pixels relativos ao centro da letra (x) e linha absoluta (y)
ACENTOS = {
    'agudo': [(1, 0), (0, 1)],
    'grave': [(-1, 0), (0, 1)],
    'circ': [(0, 0), (-1, 1), (1, 1)],
    'til': [(-1, 0), (0, 0), (2, 0), (-2, 1), (0, 1), (1, 1)],
    'trema': [(-1, 1), (1, 1)],
    'cedilha': [(0, 9), (-1, 10)],
}
ACENTUADAS = {
    'Á': ('A', 'agudo'), 'À': ('A', 'grave'), 'Â': ('A', 'circ'), 'Ã': ('A', 'til'),
    'É': ('E', 'agudo'), 'Ê': ('E', 'circ'), 'Í': ('I', 'agudo'),
    'Ó': ('O', 'agudo'), 'Ô': ('O', 'circ'), 'Õ': ('O', 'til'),
    'Ú': ('U', 'agudo'), 'Ü': ('U', 'trema'), 'Ç': ('C', 'cedilha'),
}


class FontePixel:
    ALTURA = 11          # 2 linhas de acento + 7 de letra + 2 de cedilha
    LINHA = 11

    def __init__(self):
        self.glifos = {' ': (3, [])}
        for ch, dados in FONTE_DADOS.items():
            self.glifos[ch] = self._montar(dados)
        for ch, (base, acento) in ACENTUADAS.items():
            w, pts = self.glifos[base]
            c = w // 2
            extra = [(c + dx, y) for dx, y in ACENTOS[acento]]
            self.glifos[ch] = (w, pts + extra)
        self.cache = {}
        self.cache_txt = {}

    @staticmethod
    def _montar(dados):
        linhas = dados.split(' ')
        pts = [(x, y + 2) for y, l in enumerate(linhas)
               for x, c in enumerate(l) if c == '#']
        mn = min(p[0] for p in pts)
        mx = max(p[0] for p in pts)
        return mx - mn + 1, [(x - mn, y) for x, y in pts]

    def suporta(self, ch):
        return ch.upper() in self.glifos

    def _glifo(self, ch, cor):
        chave = (ch, cor)
        s = self.cache.get(chave)
        if s is None:
            w, pts = self.glifos.get(ch, self.glifos['?'])
            s = pygame.Surface((max(w, 1), self.ALTURA), pygame.SRCALPHA)
            for p in pts:
                s.set_at(p, cor)
            self.cache[chave] = s
        return s

    def largura(self, texto):
        texto = texto.upper()
        if not texto:
            return 0
        return sum(self.glifos.get(c, self.glifos['?'])[0] + 1 for c in texto) - 1

    def desenhar(self, surf, texto, x, y, cor, sombra=None):
        texto = texto.upper()
        if sombra:
            self.desenhar(surf, texto, x + 1, y + 1, sombra)
        for c in texto:
            w = self.glifos.get(c, self.glifos['?'])[0]
            if c != ' ':
                surf.blit(self._glifo(c, cor), (x, y))
            x += w + 1
        return x

    def render(self, texto, cor, escala=1, contorno=None):
        """Texto grande (escalado sem suavizar) com contorno opcional."""
        chave = (texto, cor, escala, contorno)
        s = self.cache_txt.get(chave)
        if s is None:
            w = self.largura(texto) + 2
            base = pygame.Surface((w, self.ALTURA + 2), pygame.SRCALPHA)
            if contorno:
                for dx, dy in ((0, 1), (2, 1), (1, 0), (1, 2), (0, 0), (2, 2), (0, 2), (2, 0)):
                    self.desenhar(base, texto, dx, dy, contorno)
            self.desenhar(base, texto, 1, 1, cor)
            s = pygame.transform.scale(base, (base.get_width() * escala,
                                              base.get_height() * escala))
            self.cache_txt[chave] = s
        return s

    def quebrar(self, texto, largura_max):
        linhas, atual = [], ''
        for palavra in texto.split():
            teste = (atual + ' ' + palavra) if atual else palavra
            if self.largura(teste) <= largura_max:
                atual = teste
            else:
                if atual:
                    linhas.append(atual)
                atual = palavra
        if atual:
            linhas.append(atual)
        return linhas


# ============================================================
#  SPRITES (desenhados com caracteres -> cores da PALETA)
# ============================================================
DESENHOS = {
    'bruxa': [
        "........kk.....",
        ".......kPk.....",
        "......kPpk.....",
        "......kPpk.....",
        ".....kPppk.....",
        "....kPpppk.....",
        "....kyyyyk.....",
        ".kkkkkkkkkkkk..",
        "..koooosssk....",
        "..kooosskskk...",
        "..kooossssk....",
        "..koookssk.....",
        "..kook.kk......",
        "..kokppppk.....",
        "...kpPppppkk...",
        "...kpPpppkssk..",
        "..kpPpppppkk...",
        "..kpPppppppk...",
        ".kpPpppppppk...",
        ".kpPppppppppk..",
        "kpPpppppppppk..",
        "kkkkkkkkkkkkkk.",
        "...kNk..kNk....",
        "...kk...kk.....",
    ],
    'chapeu': [
        ".......kk.....",
        "......kPk.....",
        ".....kPpk.....",
        ".....kPppk....",
        "....kPpppk....",
        "....kyyyyyk...",
        "kkkkkkkkkkkkkk",
        ".kkkkkkkkkkkk.",
    ],
    'goblin': [
        "kk.......kk",
        "kgkk...kkgk",
        ".kggkkkggk.",
        "..kgggggk..",
        "..kyggygk..",
        "..kgggggk..",
        "..kgwkwgk..",
        "...kkkkk...",
        "..kNNNNNk..",
        ".kgkNNNkgk.",
        ".kgkNNNkgk.",
        "..kkNNNkk..",
        "...kNkNk...",
        "...kk.kk...",
    ],
    'coracao': [
        ".kk.kk.",
        "krwkrrk",
        "krrrrrk",
        ".krrrk.",
        "..krk..",
        "...k...",
    ],
    'coracao_p': [
        ".m.m.",
        "mmmmm",
        ".mmm.",
        "..m..",
    ],
    'seta': ["y..", "yy.", "yyy", "yy.", "y.."],
    'seta_baixo': ["yyyyy", ".yyy.", "..y.."],
    'estrela1': [".y.", "ywy", ".y."],
    'estrela2': ["y.y", ".w.", "y.y"],
    'chama0': ["..w..", ".wy..", ".yyy.", "yyoyy", "yoroy", ".yry.", "..r.."],
    'chama1': ["...w.", "..yy.", ".yyy.", "yyoyy", "yorry", ".yry.", "..r.."],
    'chama2': ["..w..", "..yw.", ".yyy.", "yyyoy", "yoroy", ".ory.", "..r.."],
    # ---- itens ----
    'item_colar': [
        ".Y.....Y.",
        ".Y.....Y.",
        "..Y...Y..",
        "...Y.Y...",
        "...kkk...",
        "..krwrk..",
        "..kRrrk..",
        "...kkk...",
    ],
    'item_chave': [
        ".kkk.",
        "kYyYk",
        "kY.Yk",
        "kYyYk",
        ".kYk.",
        ".kYk.",
        ".kYYk",
        ".kYk.",
        ".kYYk",
        "..k..",
    ],
    'item_cajado': [
        "..kkk..",
        ".kbcbk.",
        ".kbbbk.",
        "..kkk..",
        "..knk..",
        "..knk..",
        "..kNk..",
        "..knk..",
        "..knk..",
        "..kNk..",
        "..kkk..",
    ],
    'item_livro': [
        ".kkkkkkk.",
        "kPpppppPk",
        "kpPyyyPpk",
        "kpPyPyPpk",
        "kpPyyyPpk",
        "kppppppPk",
        "kwwwwwwwk",
        ".kkkkkkk.",
    ],
    'item_livro_antigo': [
        ".kkkkkkk.",
        "kRrrrrrRk",
        "krYyyyYrk",
        "krYyryYrk",
        "krYyyyYrk",
        "krrrrrrRk",
        "kYYYYYYYk",
        ".kkkkkkk.",
    ],
    'item_flor': [
        "..kmk..",
        ".kmMmk.",
        "kmMyMmk",
        ".kmMmk.",
        "..kmk..",
        "...g...",
        ".g.g...",
        ".ggg.g.",
        "...gg..",
        "...g...",
    ],
    'item_calice': [
        "kkkkkkkkk",
        "kYgggggYk",
        "kYGggggYk",
        ".kYYYYYk.",
        "..kYYYk..",
        "...kYk...",
        "...kYk...",
        "..kYYYk..",
        ".kkkkkkk.",
    ],
    'item_pocao': [
        "..kkk..",
        "..knk..",
        "..kwk..",
        ".kwcbk.",
        "kbcbbbk",
        "kbbbbbk",
        "kBbbbBk",
        ".kkkkk.",
    ],
    'item_pocao_vazia': [
        "..kkk..",
        "..knk..",
        "..kwk..",
        ".kwlek.",
        "kelEeek",
        "keeeeek",
        "kEeeeEk",
        ".kkkkk.",
    ],
}

SPR = {}


def sprite(linhas):
    w = max(len(l) for l in linhas)
    s = pygame.Surface((w, len(linhas)), pygame.SRCALPHA)
    for y, l in enumerate(linhas):
        for x, ch in enumerate(l):
            if ch in PALETA:
                s.set_at((x, y), PALETA[ch])
    return s


def contorno(s, cor=COR_CONTORNO):
    """Adiciona 1px de contorno escuro em volta de um sprite."""
    w, h = s.get_size()
    out = pygame.Surface((w + 2, h + 2), pygame.SRCALPHA)
    sil = pygame.mask.from_surface(s).to_surface(setcolor=cor + (255,),
                                                 unsetcolor=(0, 0, 0, 0))
    for dx, dy in ((0, 1), (2, 1), (1, 0), (1, 2)):
        out.blit(sil, (dx, dy))
    out.blit(s, (1, 1))
    return out


def criar_dragao(asa=0, feliz=False):
    """O dragão é desenhado com formas simples e depois recebe contorno."""
    s = pygame.Surface((74, 58), pygame.SRCALPHA)
    ver, esc, cla = (194, 59, 59), (130, 34, 48), (232, 106, 80)
    bar, bar_e = (240, 190, 90), (200, 140, 60)
    asa_c, asa_m = (110, 30, 56), (150, 46, 70)
    chifre = (236, 226, 200)
    k = COR_CONTORNO
    dy = -4 if asa else 0
    # asa (atrás de tudo)
    pts = [(40, 32), (34, 8 + dy), (44, 1 + dy), (58, 4 + dy), (72, 16 + dy),
           (66, 24 + dy), (60, 21), (56, 30), (50, 26), (46, 34)]
    pygame.draw.polygon(s, asa_c, pts)
    pygame.draw.polygon(s, asa_m, [(42, 30), (44, 7 + dy), (56, 8 + dy),
                                   (67, 17 + dy), (58, 23), (50, 28)])
    for p in [(44, 1 + dy), (58, 4 + dy), (72, 16 + dy)]:
        pygame.draw.line(s, esc, (41, 31), p)
    # cauda
    pygame.draw.polygon(s, ver, [(52, 40), (62, 40), (70, 46), (72, 53),
                                 (67, 56), (66, 50), (60, 47), (54, 50)])
    pygame.draw.polygon(s, esc, [(66, 52), (73, 49), (72, 57)])
    # perna de trás
    pygame.draw.ellipse(s, esc, (44, 40, 16, 14))
    s.fill(esc, (44, 52, 14, 4))
    # corpo
    pygame.draw.ellipse(s, ver, (22, 28, 38, 24))
    pygame.draw.ellipse(s, cla, (30, 29, 22, 5))
    # barriga
    pygame.draw.ellipse(s, bar, (22, 36, 22, 16))
    for yy in range(39, 51, 3):
        pygame.draw.line(s, bar_e, (25, yy), (39, yy))
    # perna da frente
    s.fill(ver, (27, 44, 8, 9))
    s.fill(esc, (23, 52, 13, 4))
    s.fill(chifre, (23, 55, 1, 1))
    s.fill(chifre, (26, 55, 1, 1))
    # pescoço
    pygame.draw.polygon(s, ver, [(24, 38), (37, 31), (26, 12), (16, 16)])
    pygame.draw.polygon(s, bar, [(22, 37), (26, 35), (18, 19), (15, 21)])
    # cabeça
    cabeca = [(1, 17), (5, 11), (14, 7), (24, 9), (28, 15), (24, 22), (14, 24), (3, 22)]
    pygame.draw.polygon(s, ver, cabeca)
    pygame.draw.polygon(s, cla, [(6, 12), (14, 8), (22, 10), (14, 11)])
    pygame.draw.line(s, esc, (3, 20), (18, 21))
    for x in (6, 10, 14):
        s.fill((244, 240, 232), (x, 21, 1, 1))
    # chifres
    pygame.draw.polygon(s, chifre, [(18, 9), (24, 0), (23, 10)])
    pygame.draw.polygon(s, chifre, [(22, 10), (30, 4), (27, 12)])
    # espinhos nas costas
    for (x, y) in [(28, 16), (31, 21), (35, 26), (42, 28), (49, 30)]:
        pygame.draw.polygon(s, esc, [(x - 2, y + 2), (x + 1, y - 3), (x + 2, y + 2)])
    # olho
    if feliz:
        for p in [(11, 13), (12, 12), (13, 12), (14, 13)]:
            s.set_at(p, k)
    else:
        s.fill((255, 230, 80), (11, 11, 4, 3))
        s.fill(k, (13, 11, 1, 3))
    s.fill(esc, (4, 15, 2, 1))
    return contorno(s)


def carregar_sprites():
    for nome, linhas in DESENHOS.items():
        SPR[nome] = sprite(linhas)
    SPR['chama'] = [SPR['chama0'], SPR['chama1'], SPR['chama2']]
    SPR['dragao'] = [criar_dragao(0), criar_dragao(1)]
    SPR['dragao_feliz'] = [criar_dragao(0, True), criar_dragao(1, True)]
    SPR['goblin_caido'] = pygame.transform.rotate(SPR['goblin'], 90)
    SPR['goblin_esq'] = pygame.transform.flip(SPR['goblin'], True, False)
    SPR['brilho_tocha'] = [criar_brilho(22, (70, 42, 12)), criar_brilho(19, (64, 38, 10))]
    SPR['brilho_item'] = criar_brilho(12, (40, 36, 20))
    SPR['brilho_magico'] = [criar_brilho(30, (40, 50, 80)), criar_brilho(40, (70, 100, 110))]
    SPR['brilho_fogo'] = [criar_brilho(36, (80, 46, 12)), criar_brilho(32, (74, 42, 10))]


def criar_brilho(raio, cor, passos=4):
    """Círculos em degraus (estilo pixel) para somar luz no cenário."""
    s = pygame.Surface((raio * 2 + 1, raio * 2 + 1))
    s.fill((0, 0, 0))
    for i in range(passos):
        r = int(raio * (1 - i / passos))
        k = (i + 1) / passos
        pygame.draw.circle(s, tuple(int(c * k) for c in cor), (raio, raio), r)
    return s


def somar_luz(surf, brilho, cx, cy):
    surf.blit(brilho, (cx - brilho.get_width() // 2, cy - brilho.get_height() // 2),
              special_flags=pygame.BLEND_RGB_ADD)


# ============================================================
#  SONS (ondas quadradas geradas na hora, estilo 8 bits)
# ============================================================
class Sons:
    def __init__(self):
        self.sons = {}
        try:
            init = pygame.mixer.get_init()
            if not init:
                return
            self.freq, _, self.canais = init
            self.sons = {
                'blip': self._onda([(1100, 1100, 0.018)], 0.05),
                'mover': self._onda([(600, 900, 0.04)], 0.12),
                'ok': self._onda([(660, 660, 0.05), (990, 990, 0.09)], 0.14),
                'dano': self._onda([(0, 0, 0.28)], 0.28, 'ruido'),
                'cura': self._onda([(523, 523, .07), (659, 659, .07), (784, 784, .07), (1046, 1046, .18)], 0.13),
                'item': self._onda([(784, 784, .06), (988, 988, .06), (1318, 1318, .16)], 0.13),
                'vitoria': self._onda([(523, 523, .12), (659, 659, .12), (784, 784, .12),
                                       (1046, 1046, .12), (784, 784, .1), (1046, 1046, .35)], 0.14),
                'derrota': self._onda([(392, 380, .25), (330, 320, .25), (262, 200, .5)], 0.14),
                'porta': self._onda([(120, 60, 0.3)], 0.2),
            }
        except Exception:
            self.sons = {}

    def _onda(self, notas, vol, forma='quadrada'):
        buf = array('h')
        for f0, f1, dur in notas:
            n = int(self.freq * dur)
            fase = 0.0
            for i in range(n):
                f = f0 + (f1 - f0) * i / n
                fase += f / self.freq
                if forma == 'ruido':
                    v = random.uniform(-1, 1)
                else:
                    v = 1 if (fase % 1) < 0.5 else -1
                a = int(v * (1 - i / n) * vol * 32767)
                for _ in range(self.canais):
                    buf.append(a)
        return pygame.mixer.Sound(buffer=buf.tobytes())

    def tocar(self, nome):
        s = self.sons.get(nome)
        if s:
            s.play()


# ============================================================
#  PARTÍCULAS
# ============================================================
class Particulas:
    def __init__(self):
        self.lista = []

    def emitir(self, x, y, vx, vy, vida, cores, g=0.0):
        self.lista.append([x, y, vx, vy, vida, vida, cores, g])

    def atualizar(self, dt):
        vivas = []
        for p in self.lista:
            p[4] -= dt
            if p[4] > 0:
                p[0] += p[2] * dt
                p[1] += p[3] * dt
                p[3] += p[7] * dt
                vivas.append(p)
        self.lista = vivas

    def desenhar(self, s):
        for x, y, vx, vy, v, vm, cores, g in self.lista:
            c = cores[min(len(cores) - 1, int((1 - v / vm) * len(cores)))]
            s.fill(c, (int(x), int(y), 1, 1))


# ============================================================
#  PEÇAS DE CENÁRIO
# ============================================================
def parede_tijolos(s, rect, base, seed=1):
    rnd = random.Random(seed)
    x0, y0, w, h = rect
    s.fill(clarear(base, -30), rect)
    bh, bw = 8, 16
    for lin in range(h // bh + 1):
        off = bw // 2 if lin % 2 else 0
        for col in range(-1, w // bw + 2):
            r = pygame.Rect(x0 + col * bw - off + 1, y0 + lin * bh + 1, bw - 1, bh - 1)
            r = r.clip(pygame.Rect(rect))
            if r.w <= 0 or r.h <= 0:
                continue
            c = clarear(base, rnd.randint(-8, 8))
            s.fill(c, r)
            s.fill(clarear(c, 14), (r.x, r.y, r.w, 1))
            s.fill(clarear(c, -12), (r.x, r.bottom - 1, r.w, 1))
            if rnd.random() < 0.12:   # musgo
                for _ in range(rnd.randint(2, 5)):
                    s.fill((60, 96, 60), (r.x + rnd.randint(0, r.w - 1), r.bottom - 1 - rnd.randint(0, 2), 1, 1))
            if rnd.random() < 0.08:   # rachadura
                cx, cy = r.x + rnd.randint(3, max(3, r.w - 4)), r.y + 1
                for i in range(4):
                    s.fill(clarear(base, -34), (cx + rnd.choice((-1, 0, 1)), cy + i, 1, 1))


def chao_pedra(s, y, base, seed=2):
    rnd = random.Random(seed)
    w, h = s.get_size()
    s.fill(base, (0, y, w, h - y))
    s.fill(clarear(base, 24), (0, y, w, 1))
    s.fill(clarear(base, -30), (0, y + 1, w, 1))
    yy, alt, lin = y + 2, 5, 0
    while yy < h:
        off = rnd.randint(0, 20)
        larg = 20 + lin * 6
        for x in range(-off, w, larg):
            c = clarear(base, rnd.randint(-10, 10))
            s.fill(c, (x + 1, yy, larg - 1, alt))
            s.fill(clarear(c, 10), (x + 1, yy, larg - 1, 1))
        s.fill(clarear(base, -26), (0, yy + alt, w, 1))
        yy += alt + 1
        alt += 2
        lin += 1


def vinheta(s, forte=1.0):
    w, h = s.get_size()
    esc = (8, 6, 14)
    larg = int(22 * forte)
    for y in range(h):
        for x in list(range(0, larg)) + list(range(w - larg, w)):
            d = min(x, w - 1 - x)
            if d < larg * 0.2 or (d < larg * 0.55 and (x + y) % 2 == 0) or \
               (d < larg and x % 2 == 0 and y % 2 == 0):
                s.set_at((x, y), esc)
    for y in range(0, 6):
        for x in range(w):
            if y < 2 or (y < 4 and (x + y) % 2 == 0) or (x % 2 == 0 and y % 2 == 0):
                s.set_at((x, y), esc)


def porta_arco(s, cx, base_y, w, h, numero=None, fonte=None):
    x, topo = cx - w // 2, base_y - h
    r = w // 2
    pygame.draw.circle(s, COR_PEDRA_ESC, (cx, topo + r), r + 4)
    s.fill(COR_PEDRA_ESC, (x - 4, topo + r, w + 8, h - r))
    pygame.draw.circle(s, COR_PEDRA, (cx, topo + r), r + 3)
    s.fill(COR_PEDRA, (x - 3, topo + r, w + 6, h - r))
    for yy in range(topo + r, base_y, 6):      # juntas das pedras
        s.fill(COR_PEDRA_ESC, (x - 3, yy, 3, 1))
        s.fill(COR_PEDRA_ESC, (x + w, yy + 3, 3, 1))
    pygame.draw.circle(s, (8, 6, 14), (cx, topo + r), r)
    s.fill((8, 6, 14), (x, topo + r, w, h - r))
    for yy in range(topo + r + 4, base_y, 2):   # névoa no fundo da porta
        if yy > base_y - 12:
            for xx in range(x, x + w):
                if (xx + yy) % 2 == 0:
                    s.set_at((xx, yy), (26, 20, 40))
    if numero is not None:
        pl = pygame.Rect(cx - 6, topo - 13, 12, 10)
        s.fill(COR_CONTORNO, pl.inflate(2, 2))
        s.fill(PALETA['n'], pl)
        s.fill(clarear(PALETA['n'], 25), (pl.x, pl.y, pl.w, 1))
        txt = str(numero)
        fonte.desenhar(s, txt, cx - fonte.largura(txt) // 2, pl.y - 2, COR_DESTAQUE)


def desenhar_tocha(s, x, y, t):
    somar_luz(s, SPR['brilho_tocha'][int(t * 7 + x) % 2], x, y)
    s.fill(COR_PEDRA_ESC, (x - 2, y + 2, 5, 2))
    s.fill(PALETA['N'], (x, y + 4, 1, 5))
    s.fill(COR_CONTORNO, (x - 2, y + 4, 5, 1))
    s.blit(SPR['chama'][int(t * 9 + x) % 3], (x - 2, y - 5))


def pedestal(s, cx, base_y, alt=20):
    topo = base_y - alt
    s.fill(COR_CONTORNO, (cx - 9, topo - 1, 18, alt + 1))
    s.fill(COR_PEDRA, (cx - 8, topo, 16, 4))
    s.fill(clarear(COR_PEDRA, 25), (cx - 8, topo, 16, 1))
    s.fill(COR_CONTORNO, (cx - 9, topo + 4, 18, 1))
    s.fill(COR_PEDRA_ESC, (cx - 5, topo + 5, 10, alt - 8))
    s.fill(COR_PEDRA, (cx - 4, topo + 5, 3, alt - 8))
    s.fill(COR_PEDRA, (cx - 8, base_y - 3, 16, 3))
    s.fill(COR_CONTORNO, (cx - 9, base_y - 4, 18, 1))
    return topo


# ============================================================
#  CENAS
# ============================================================
class CenaBase:
    mostrar_bruxa = True
    bruxa_x = 30
    som_entrada = None

    def __init__(self, jogo, altura=CENA_H, **p):
        self.j = jogo
        self.p = p
        self.h = altura
        self.chao = altura - (CENA_H - CHAO)
        self.pe = altura - (CENA_H - PE)
        self.part = Particulas()
        self.itens = {}          # nome -> (x centro, y base) dentro da cena
        self.acoes = {}          # nome -> instante em que aconteceu
        self.rnd = random.Random(3)
        if 'bruxa' in p:
            self.mostrar_bruxa = p['bruxa']
        self.fundo = pygame.Surface((LARGURA, altura))
        self.construir(self.fundo)

    # --- para as subclasses ---
    def construir(self, s):
        s.fill(COR_PRETO)

    def animar(self, s, t):
        pass

    def frente(self, s, t):
        pass

    def atualizar(self, dt, t):
        self.part.atualizar(dt)
        for nome, (x, y) in self.itens.items():
            if self.rnd.random() < dt * 4:
                self.part.emitir(x + self.rnd.randint(-6, 6), y - self.rnd.randint(2, 12),
                                 0, -10, 0.7, [COR_TEXTO, COR_DESTAQUE, PALETA['Y']])

    def acao(self, nome):
        self.acoes[nome] = self.j.t

    def remover_item(self, nome):
        return self.itens.pop(nome, None)

    # --- desenho ---
    def desenhar_itens(self, s, t):
        for nome, (x, y) in self.itens.items():
            bob = round(math.sin(t * 2.5 + x) * 1.5)
            somar_luz(s, SPR['brilho_item'], x, y - 6 + bob)
            spr = SPR['item_' + nome]
            s.blit(spr, (x - spr.get_width() // 2, y - spr.get_height() + bob))

    def desenhar(self, s, t):
        s.blit(self.fundo, (0, 0))
        self.animar(s, t)
        self.desenhar_itens(s, t)
        if self.mostrar_bruxa:
            self.j.desenhar_bruxa(s, self.bruxa_x, self.pe, t)
        self.frente(s, t)
        self.part.desenhar(s)
        banner = self.p.get('banner')
        if banner:
            cor = self.p.get('banner_cor', COR_DESTAQUE)
            img = self.j.fonte.render(banner, cor, 2, COR_CONTORNO)
            pulo = round(math.sin(t * 3) * 1.5)
            s.blit(img, (LARGURA // 2 - img.get_width() // 2, 6 + pulo))


class CenaExterior(CenaBase):
    """Noite estrelada com a masmorra no horizonte."""

    def construir(self, s):
        w, h, chao = LARGURA, self.h, self.chao
        faixas = [(18, 14, 42), (28, 22, 62), (44, 30, 86), (66, 42, 110), (92, 56, 128)]
        fh = chao / len(faixas)
        for i, c in enumerate(faixas):
            s.fill(c, (0, int(i * fh), w, int(fh) + 1))
        for i in range(1, len(faixas)):           # transição pontilhada entre faixas
            y = int(i * fh)
            for yy in range(y - 3, y):
                for x in range(w):
                    if (x + yy) % 2 == 0 and (yy > y - 2 or x % 4 == 0):
                        s.set_at((x, yy), faixas[i])
        rnd = random.Random(11)
        self.estrelas = [(rnd.randint(0, w - 1), rnd.randint(0, int(chao * 0.7)),
                          rnd.random() * 6, rnd.random() < 0.15) for _ in range(55)]
        # lua
        lx, ly = 282, 22
        pygame.draw.circle(s, (120, 100, 150), (lx, ly), 12)
        pygame.draw.circle(s, (244, 236, 210), (lx, ly), 10)
        pygame.draw.circle(s, (214, 204, 186), (lx + 3, ly + 2), 7)
        pygame.draw.circle(s, (244, 236, 210), (lx + 1, ly), 6)
        for cx, cy, r in [(lx - 3, ly - 3, 2), (lx + 4, ly + 4, 1), (lx - 4, ly + 4, 1)]:
            pygame.draw.circle(s, (200, 190, 172), (cx, cy), r)
        # montanhas
        pts = [(0, chao)]
        for x in range(0, w + 20, 20):
            pts.append((x, chao - 14 - int(10 * abs(math.sin(x * 0.05))) - rnd.randint(0, 6)))
        pts.append((w, chao))
        pygame.draw.polygon(s, (52, 36, 82), pts)
        pts2 = [(0, chao)] + [(x, chao - 6 - int(6 * abs(math.sin(x * 0.09 + 1)))) for x in range(0, w + 16, 16)] + [(w, chao)]
        pygame.draw.polygon(s, (38, 28, 62), pts2)
        # masmorra (silhueta)
        cor_m = (24, 18, 40)
        bx = 200
        s.fill(cor_m, (bx, chao - 34, 70, 34))
        s.fill(cor_m, (bx - 8, chao - 50, 18, 50))
        s.fill(cor_m, (bx + 62, chao - 46, 18, 46))
        for tx, ty, tw in [(bx - 8, chao - 50, 18), (bx + 62, chao - 46, 18), (bx, chao - 34, 70)]:
            for cx in range(tx, tx + tw, 6):
                s.fill(cor_m, (cx, ty - 4, 3, 4))
        pygame.draw.circle(s, (8, 6, 14), (bx + 35, chao - 14), 9)
        s.fill((8, 6, 14), (bx + 26, chao - 14, 19, 14))
        self.janelas = [(bx - 2, chao - 42), (bx + 68, chao - 38), (bx + 12, chao - 26), (bx + 54, chao - 26)]
        # chão
        s.fill((30, 52, 44), (0, chao, w, h - chao))
        s.fill((44, 72, 56), (0, chao, w, 1))
        for _ in range(140):
            x, y = rnd.randint(0, w - 1), rnd.randint(chao + 2, h - 1)
            s.fill(rnd.choice([(40, 66, 52), (24, 42, 36), (54, 86, 62)]), (x, y, 1, 1 + (y % 2)))
        # trilha até a porta
        for y in range(chao + 1, h):
            k = (y - chao) / max(1, h - chao)
            x0 = int(bx + 30 - k * 170)
            s.fill((70, 56, 54), (x0, y, int(12 + k * 40), 1))
        vinheta(s, 0.6)

    def animar(self, s, t):
        for x, y, fase, grande in self.estrelas:
            v = (math.sin(t * 2 + fase) + 1) / 2
            c = misturar((90, 80, 140), (255, 250, 220), v)
            s.fill(c, (x, y, 1, 1))
            if grande and v > 0.6:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    s.fill(misturar((60, 50, 100), c, 0.6), (x + dx, y + dy, 1, 1))
        for i, (x, y) in enumerate(self.janelas):
            if math.sin(t * 3 + i * 2) > -0.6:
                s.fill((245, 190, 80), (x, y, 2, 3))

    def atualizar(self, dt, t):
        super().atualizar(dt, t)
        if self.rnd.random() < dt * 2:   # vaga-lumes
            self.part.emitir(self.rnd.randint(10, 310), self.rnd.randint(self.chao, self.h - 4),
                             self.rnd.uniform(-6, 6), self.rnd.uniform(-8, -2), 2.0,
                             [(140, 230, 120), (200, 250, 140), (100, 180, 90), (40, 80, 50)])


class CenaFuga(CenaExterior):
    bruxa_x = 110


class CenaMasmorra(CenaBase):
    cor_parede = (58, 48, 78)
    cor_chao = (56, 50, 70)
    tochas = ()

    def construir(self, s):
        parede_tijolos(s, (0, 0, LARGURA, self.chao), self.cor_parede, seed=hash(type(self).__name__) % 100)
        chao_pedra(s, self.chao, self.cor_chao)
        self.decorar(s)
        vinheta(s)

    def decorar(self, s):
        pass

    def animar(self, s, t):
        for (x, y) in self.tochas:
            desenhar_tocha(s, x, y, t)


class CenaPortas(CenaMasmorra):
    tochas = ((145, 40), (215, 40), (80, 40))

    def decorar(self, s):
        for i, cx in enumerate((110, 180, 250)):
            porta_arco(s, cx, self.chao + 1, 24, 42, i + 1, self.j.fonte)

    def animar(self, s, t):
        super().animar(s, t)
        # dicas: olhos brilhando na porta 2, brilho na porta 1
        if int(t * 1.3) % 4 != 0:
            for dx in (-4, 2):
                s.fill((240, 210, 60), (180 + dx, self.chao - 22, 2, 1))
        if int(t * 4) % 3 == 0:
            s.fill(COR_DESTAQUE, (106 + int(t * 3) % 8, self.chao - 14 - int(t * 5) % 10, 1, 1))


class CenaItens(CenaMasmorra):
    tochas = ((205, 36),)

    def __init__(self, jogo, **p):
        super().__init__(jogo, **p)
        nomes = p.get('itens', ())
        if p.get('altar'):
            self.itens = {nomes[0]: (180, self.pe - 22), nomes[1]: (230, self.pe - 22)}
        else:
            self.itens = {nomes[0]: (170, self.topo_ped - 3), nomes[1]: (240, self.topo_ped - 3)}

    def decorar(self, s):
        self.topo_ped = self.pe - 20
        if self.p.get('altar'):
            topo = self.pe - 21
            s.fill(COR_CONTORNO, (149, topo - 1, 112, 6))
            s.fill(COR_PEDRA, (150, topo, 110, 4))
            s.fill(clarear(COR_PEDRA, 25), (150, topo, 110, 1))
            for lx in (156, 244):
                s.fill(COR_CONTORNO, (lx - 1, topo + 4, 12, self.pe - topo - 3))
                s.fill(COR_PEDRA_ESC, (lx, topo + 4, 10, self.pe - topo - 4))
            s.fill(PALETA['R'], (170, topo + 4, 70, 10))       # pano
            s.fill(PALETA['r'], (170, topo + 4, 70, 8))
            s.fill(PALETA['Y'], (170, topo + 12, 70, 1))
            for x in range(172, 240, 6):
                s.fill(PALETA['Y'], (x, topo + 14, 2, 1))
            pygame.draw.circle(s, PALETA['Y'], (205, topo + 8), 3)
            pygame.draw.circle(s, PALETA['r'], (205, topo + 8), 1)
        else:
            pedestal(s, 170, self.pe)
            pedestal(s, 240, self.pe)
        if self.p.get('armadilha'):
            for x in range(52, 136, 6):
                base = self.pe
                pygame.draw.polygon(s, COR_CONTORNO, [(x - 3, base), (x, base - 9), (x + 3, base)])
                pygame.draw.polygon(s, PALETA['l'], [(x - 2, base - 1), (x, base - 8), (x + 2, base - 1)])
                s.fill(COR_TEXTO, (x, base - 7, 1, 2))


class CenaGoblins(CenaMasmorra):
    tochas = ((120, 34), (300, 34))

    def __init__(self, jogo, **p):
        super().__init__(jogo, **p)
        self.itens = {'cajado': (292, self.pe - 6)}
        self.goblins = [(188, 0.0, True), (214, 1.3, True), (252, 2.1, False), (270, 0.7, True)]

    def decorar(self, s):
        # pilha de ouro do tesouro
        pygame.draw.ellipse(s, COR_CONTORNO, (276, self.pe - 9, 34, 12))
        pygame.draw.ellipse(s, PALETA['Y'], (277, self.pe - 8, 32, 10))
        rnd = random.Random(5)
        for _ in range(16):
            s.fill(PALETA['y'], (rnd.randint(281, 304), rnd.randint(self.pe - 7, self.pe - 1), 2, 1))
        # lenha da fogueira
        s.fill(PALETA['N'], (224, self.pe - 3, 18, 3))
        s.fill(PALETA['n'], (226, self.pe - 5, 14, 2))

    def atualizar(self, dt, t):
        super().atualizar(dt, t)
        for _ in range(3):    # fogueira feita de partículas
            if self.rnd.random() < dt * 40:
                self.part.emitir(233 + self.rnd.uniform(-6, 6), self.pe - 5,
                                 self.rnd.uniform(-4, 4), self.rnd.uniform(-34, -20), self.rnd.uniform(0.3, 0.7),
                                 [COR_TEXTO, PALETA['y'], (245, 160, 60), PALETA['o'], PALETA['r'], (80, 40, 50)])

    def animar(self, s, t):
        super().animar(s, t)
        somar_luz(s, SPR['brilho_fogo'][int(t * 8) % 2], 233, self.pe - 8)

    def frente(self, s, t):
        emboscados = 'emboscar' in self.acoes
        for i, (x, fase, esq, ) in enumerate(self.goblins):
            if emboscados:
                spr = SPR['goblin_caido']
                s.blit(spr, (x - 7, self.pe - spr.get_height()))
                for k in range(3):   # estrelinhas de tontura
                    a = t * 4 + k * 2.1 + i
                    s.fill(COR_DESTAQUE, (x - 3 + int(math.cos(a) * 5), self.pe - 16 + int(math.sin(a) * 2), 1, 1))
            else:
                spr = SPR['goblin_esq'] if esq else SPR['goblin']
                pulo = int(abs(math.sin(t * 4 + fase)) * 2)
                s.blit(spr, (x - 5, self.pe - spr.get_height() - pulo))


class CenaCorredores(CenaMasmorra):
    tochas = ((170, 36),)

    def decorar(self, s):
        f = self.j.fonte
        for cx, seta in ((110, '<'), (230, '>')):
            porta_arco(s, cx, self.chao + 1, 26, 44)
            pl = pygame.Rect(cx - 8, self.chao - 58, 16, 11)
            s.fill(COR_CONTORNO, pl.inflate(2, 2))
            s.fill(PALETA['n'], pl)
            f.desenhar(s, seta, cx - f.largura(seta) // 2, pl.y - 1, COR_TEXTO)


class CenaDesafio(CenaMasmorra):
    tochas = ((120, 36), (240, 36))

    def __init__(self, jogo, **p):
        super().__init__(jogo, **p)
        self.itens = {'?': (180, self.topo - 3)}
        self.cache_interrogacao = {}

    def decorar(self, s):
        self.topo = pedestal(s, 180, self.pe, 22)
        porta_arco(s, 290, self.chao + 1, 24, 42)

    def remover_item(self, nome):
        return self.itens.pop('?', None) or (180, self.topo - 3)

    def desenhar_itens(self, s, t):
        if '?' in self.itens:
            x, y = self.itens['?']
            k = round((math.sin(t * 3) + 1) / 2 * 6) / 6      # poucas cores -> cache pequeno
            cor = misturar(COR_DESTAQUE, (255, 140, 220), k)
            img = self.cache_interrogacao.get(cor)
            if img is None:
                img = self.cache_interrogacao[cor] = contorno(self.j.fonte.render('?', cor, 3))
            somar_luz(s, SPR['brilho_item'], x, y - 10)
            s.blit(img, (x - img.get_width() // 2 + 1, y - 30 + round(math.sin(t * 2.5) * 2)))

    def animar(self, s, t):
        super().animar(s, t)
        # grades da porta: sobem quando a passagem abre
        sub = 0
        if 'abrir' in self.acoes:
            sub = min(44, int((self.j.t - self.acoes['abrir']) * 40))
        altura = 42 - sub
        if altura > 0:
            for x in range(279, 302, 4):
                s.fill(COR_CONTORNO, (x, self.chao + 1 - 42, 2, altura))
                s.fill(PALETA['e'], (x, self.chao + 1 - 42, 1, altura))
            s.fill(PALETA['E'], (277, self.chao + 1 - 42 + altura - 2, 26, 2))


class CenaFonte(CenaMasmorra):
    tochas = ((110, 36), (270, 36))
    cor_parede = (46, 56, 80)

    def decorar(self, s):
        cx, base = 190, self.pe
        pygame.draw.ellipse(s, COR_CONTORNO, (147, base - 20, 86, 18))
        pygame.draw.ellipse(s, COR_PEDRA, (148, base - 19, 84, 16))
        s.fill(COR_CONTORNO, (147, base - 12, 86, 13))
        s.fill(COR_PEDRA, (148, base - 12, 84, 11))
        s.fill(clarear(COR_PEDRA, 20), (148, base - 12, 84, 1))
        for x in range(152, 230, 12):
            s.fill(COR_PEDRA_ESC, (x, base - 11, 1, 10))
        s.fill(COR_PEDRA_ESC, (148, base - 2, 84, 1))
        s.fill(COR_CONTORNO, (cx - 6, base - 46, 12, 30))
        s.fill(COR_PEDRA, (cx - 5, base - 46, 10, 30))
        s.fill(clarear(COR_PEDRA, 20), (cx - 5, base - 46, 2, 30))
        pygame.draw.ellipse(s, COR_CONTORNO, (cx - 19, base - 52, 38, 12))
        pygame.draw.ellipse(s, COR_PEDRA, (cx - 18, base - 51, 36, 10))

    def cor_agua(self, t):
        if 'apagar' in self.acoes:
            return (96, 96, 116)
        if 'brilho' in self.acoes and self.j.t - self.acoes['brilho'] < 3:
            return misturar((220, 255, 255), (143, 227, 240), (math.sin(t * 20) + 1) / 2)
        return misturar((90, 200, 240), (200, 100, 230), (math.sin(t * 2.3) + 1) / 2)

    def animar(self, s, t):
        super().animar(s, t)
        cx, base = 190, self.pe
        cor = self.cor_agua(t)
        apagada = 'apagar' in self.acoes
        if not apagada:
            somar_luz(s, SPR['brilho_magico'][1 if 'brilho' in self.acoes else 0], cx, base - 30)
        pygame.draw.ellipse(s, cor, (152, base - 17, 76, 10))
        pygame.draw.ellipse(s, clarear(cor, -40), (152, base - 17, 76, 10), 1)
        pygame.draw.ellipse(s, cor, (cx - 15, base - 50, 30, 7))
        if apagada:
            return
        for lado in (-17, 16):          # água caindo
            for y in range(base - 46, base - 14):
                if (y + int(t * 30)) % 4 < 2:
                    s.fill(clarear(cor, 30), (cx + lado, y, 1, 1))
        for i in range(6):               # jato no topo
            fase = (t * 1.5 + i / 6) % 1
            yy = base - 52 - int(math.sin(fase * math.pi) * 10)
            s.fill(COR_TEXTO, (cx + int((fase - 0.5) * 8), yy, 1, 1))
        for i in range(8):               # brilhos na água
            a = t * 2 + i
            if math.sin(a * 3) > 0.7:
                s.fill(COR_TEXTO, (160 + (i * 9) % 60, base - 15 + (i % 3) * 2, 1, 1))

    def atualizar(self, dt, t):
        super().atualizar(dt, t)
        if 'apagar' not in self.acoes and self.rnd.random() < dt * 6:
            c = self.cor_agua(t)
            self.part.emitir(190 + self.rnd.randint(-30, 30), self.pe - 16, 0, -14, 1.2,
                             [COR_TEXTO, clarear(c, 30), c])


class CenaDragao(CenaMasmorra):
    tochas = ((140, 32),)
    cor_parede = (72, 38, 50)
    cor_chao = (58, 42, 52)
    bruxa_x = 60

    def decorar(self, s):
        pygame.draw.ellipse(s, COR_CONTORNO, (196, self.pe - 22, 120, 30))
        pygame.draw.ellipse(s, PALETA['Y'], (197, self.pe - 21, 118, 28))
        rnd = random.Random(9)
        for _ in range(60):
            s.fill(rnd.choice([PALETA['y'], (255, 240, 160), (170, 120, 30)]),
                   (rnd.randint(205, 305), rnd.randint(self.pe - 18, self.pe - 2), 2, 1))

    def animar(self, s, t):
        super().animar(s, t)
        amigo = self.p.get('amigo') or 'flor' in self.acoes
        quadros = SPR['dragao_feliz'] if amigo else SPR['dragao']
        spr = quadros[int(t * 1.6) % 2]
        respira = int(t * 1.6) % 2
        self.drag_xy = (214, self.pe - spr.get_height() + 1 + respira)
        s.blit(spr, self.drag_xy)
        if 'flor' in self.acoes:
            fl = SPR['item_flor']
            s.blit(fl, (self.drag_xy[0] - 4, self.drag_xy[1] + 22))

    def atualizar(self, dt, t):
        super().atualizar(dt, t)
        if not hasattr(self, 'drag_xy'):
            return
        dx, dy = self.drag_xy
        amigo = self.p.get('amigo') or 'flor' in self.acoes
        if amigo:
            if self.rnd.random() < dt * 3:
                self.part.emitir(dx + self.rnd.randint(4, 24), dy + 6, self.rnd.uniform(-4, 4), -12, 1.6,
                                 [PALETA['m'], PALETA['M']])
        elif self.rnd.random() < dt * 5:   # fumaça das narinas
            self.part.emitir(dx + 4, dy + 15, self.rnd.uniform(-8, -3), self.rnd.uniform(-8, -3), 1.2,
                             [(150, 140, 150), (110, 100, 120), (70, 64, 84)])

    def frente(self, s, t):
        pass

    def desenhar(self, s, t):
        super().desenhar(s, t)
        # corações por cima das partículas cor-de-rosa
        for p in self.part.lista:
            if p[6][0] == PALETA['m']:
                s.blit(SPR['coracao_p'], (int(p[0]) - 2, int(p[1]) - 2))


class CenaVitoria(CenaMasmorra):
    tochas = ((90, 34), (290, 34))
    cor_parede = (78, 64, 46)
    bruxa_x = 110
    som_entrada = 'vitoria'

    def decorar(self, s):
        cx, b = 200, self.pe
        s.fill(COR_CONTORNO, (cx - 17, b - 30, 34, 10))          # tampa aberta
        s.fill(PALETA['N'], (cx - 16, b - 29, 32, 8))
        s.fill(PALETA['Y'], (cx - 16, b - 25, 32, 1))
        pygame.draw.ellipse(s, COR_CONTORNO, (cx - 17, b - 24, 34, 10))
        pygame.draw.ellipse(s, PALETA['y'], (cx - 16, b - 23, 32, 8))  # ouro
        s.fill(COR_CONTORNO, (cx - 17, b - 18, 34, 19))
        s.fill(PALETA['n'], (cx - 16, b - 17, 32, 17))
        s.fill(PALETA['N'], (cx - 16, b - 10, 32, 1))
        for x in (cx - 16, cx + 13):
            s.fill(PALETA['Y'], (x, b - 17, 3, 17))
        s.fill(PALETA['Y'], (cx - 2, b - 15, 4, 5))
        s.fill(COR_CONTORNO, (cx - 1, b - 13, 2, 2))
        rnd = random.Random(4)
        for _ in range(25):
            s.fill(PALETA['y'], (rnd.randint(cx - 40, cx + 40), b - rnd.randint(0, 2), 2, 1))

    def animar(self, s, t):
        super().animar(s, t)
        somar_luz(s, SPR['brilho_fogo'][int(t * 6) % 2], 200, self.pe - 24)

    def atualizar(self, dt, t):
        super().atualizar(dt, t)
        if self.rnd.random() < dt * 14:
            self.part.emitir(200 + self.rnd.uniform(-12, 12), self.pe - 22, self.rnd.uniform(-20, 20),
                             self.rnd.uniform(-60, -30), 1.0, [COR_TEXTO, PALETA['y'], PALETA['Y']], g=90)


class CenaDerrota(CenaMasmorra):
    cor_parede = (34, 26, 40)
    cor_chao = (34, 30, 40)
    mostrar_bruxa = False
    som_entrada = 'derrota'

    def animar(self, s, t):
        chap = SPR['chapeu']
        s.blit(chap, (150, self.pe - chap.get_height() + 1))

    def atualizar(self, dt, t):
        super().atualizar(dt, t)
        if self.rnd.random() < dt * 6:
            self.part.emitir(157 + self.rnd.randint(-4, 4), self.pe - 6, self.rnd.uniform(-3, 3), -10, 2.0,
                             [(120, 110, 130), (90, 80, 104), (60, 54, 74)])


CENAS = {
    'exterior': CenaExterior, 'fuga': CenaFuga, 'portas': CenaPortas, 'itens': CenaItens,
    'goblins': CenaGoblins, 'corredores': CenaCorredores, 'desafio': CenaDesafio,
    'fonte': CenaFonte, 'dragao': CenaDragao, 'vitoria': CenaVitoria, 'derrota': CenaDerrota,
}


# ============================================================
#  PEDIDOS: a história "pede" coisas para a interface
# ============================================================
class Fala:
    def __init__(self, texto):
        self.texto = texto


class Pergunta:
    def __init__(self, texto, opcoes):
        self.texto = texto
        self.opcoes = opcoes      # lista de (valor, rótulo na tela)


class MudarCena:
    def __init__(self, nome, **params):
        self.nome = nome
        self.params = params


class Dano:
    def __init__(self, valor):
        self.valor = valor


class Cura:
    pass


class Item:
    def __init__(self, nome, guardar=True):
        self.nome = nome
        self.guardar = guardar


class Usar:
    def __init__(self, nome):
        self.nome = nome


class Acao:
    def __init__(self, nome):
        self.nome = nome


class PedirNome:
    def __init__(self, padrao=''):
        self.padrao = padrao


class Estado:
    def __init__(self):
        self.reiniciar()

    def reiniciar(self):
        self.nome = ''
        self.vida = 100
        self.tem_item = False
        self.tem_flor = False


# ============================================================
#  A HISTÓRIA (mesma lógica do main.py, escrita como gerador)
# ============================================================
def final_ruim(e, motivo, fuga=False):
    yield MudarCena('fuga' if fuga else 'derrota', banner="FIM DE JOGO", banner_cor=(235, 80, 80))
    yield Fala(f"{e.nome}, {motivo}")
    yield Fala(f"Vida final: {e.vida}/100")


def final_bom(e, item):
    yield MudarCena('vitoria', banner="VOCÊ VENCEU!")
    yield Fala(f"{e.nome} escapou da masmorra com {e.vida} de vida!")
    yield Fala(f"Itens conquistados: {item}")


def final_secreto(e):
    yield MudarCena('dragao', amigo=True, banner="VOCÊ VENCEU!")
    yield Fala(f"{e.nome} escapou da masmorra com {e.vida} de vida!")
    yield Fala("O dragão agora é seu familiar e andará com você!")


def aventura(e):
    nome = e.nome
    yield MudarCena('exterior')
    yield Fala("No horizonte, uma masmorra antiga se ergue...")
    yield Fala(f"Havia uma bruxa chamada {nome}. Ainda era uma iniciante, mas sonhava com grandes feitos.")
    yield Fala("E hoje, muito empolgada, ela começa a sua aventura em busca dos tesouros antigos!")

    yield MudarCena('portas')
    yield Fala(f"{nome} entra na masmorra escura com sua varinha...")
    caminho1 = yield Pergunta("Qual caminho a bruxa segue?",
                              [("1", "CAMINHO 1"), ("2", "CAMINHO 2"), ("3", "CAMINHO 3")])

    if caminho1 == "1":
        yield MudarCena('itens', itens=('colar', 'chave'))
        escolha1 = yield Pergunta("Você encontra dois itens. Qual item você deseja?",
                                  [("colar", "COLAR"), ("chave", "CHAVE")])
        if escolha1 == "colar":
            e.tem_item = True
            yield Item('colar')
            yield Fala("Você equipou o colar! Ele aumenta seu poder mágico.")
        else:
            yield Item('chave', guardar=False)
            yield Dano(40)
            yield Fala(f"Ai! A chave estava amaldiçoada. Vida: {e.vida}/100")
    elif caminho1 == "2":
        yield MudarCena('goblins')
        yield Fala("Você encontra vários goblins se reunindo.")
        escolha2 = yield Pergunta("O que deseja fazer?",
                                  [("lutar", "LUTAR"), ("emboscar", "EMBOSCAR"), ("fugir", "FUGIR")])
        if escolha2 == "lutar":
            yield Dano(e.vida)
            yield from final_ruim(e, "você é fraca demais para derrotar os goblins.")
            return
        elif escolha2 == "emboscar":
            yield Acao('emboscar')
            yield Fala("Você conseguiu! Os goblins foram emboscados.")
            e.tem_item = True
            yield Item('cajado')
            yield Fala("Você conseguiu o tesouro deles: um cajado lendário!")
        else:
            yield Fala("Você fugiu para fora da masmorra.")
            yield from final_ruim(e, "você fugiu e ficou sem o tesouro.", fuga=True)
            return
    else:
        yield MudarCena('itens', itens=('livro', 'flor'), armadilha=True)
        yield Dano(60)
        yield Fala(f"Você caiu em uma armadilha! Vida: {e.vida}/100")
        escolha3 = yield Pergunta("Você encontrou dois itens. Qual você deseja?",
                                  [("livro de feitiços", "LIVRO DE FEITIÇOS"), ("flor", "FLOR")])
        if escolha3 == "livro de feitiços":
            yield Item('livro', guardar=False)
            yield Fala("O livro de feitiços estava em branco.")
        else:
            e.tem_flor = True
            yield Item('flor')
            yield Fala("Você obteve uma linda flor!")

    yield MudarCena('corredores')
    caminho2 = yield Pergunta("Você vê dois corredores. Qual segue?",
                              [("esquerda", "ESQUERDA"), ("direita", "DIREITA")])

    if caminho2 == "esquerda":
        yield MudarCena('itens', itens=('calice', 'pocao'), altar=True)
        escolha4 = yield Pergunta("Você encontrou um altar com dois itens. Escolha um.",
                                  [("calice", "CÁLICE"), ("poção", "POÇÃO")])
        if escolha4 == "calice":
            yield Item('calice', guardar=False)
            yield Fala("Você bebeu o líquido que estava no cálice...")
            yield Dano(30)
            yield Fala(f"O líquido era veneno! Vida: {e.vida}/100")
        else:
            yield Item('pocao')
            yield Fala("Você bebeu a poção. Ela aumentou sua mana!")
            e.tem_item = True
    else:
        yield MudarCena('desafio')
        yield Fala("Você encontrou uma sala sem saída. Tente a sorte em um desafio e a passagem se abrirá.")
        yield Fala("No centro há um pedestal com duas opções de recompensa.")
        while True:
            escolha5 = yield Pergunta("Tentar a sorte?", [("sim", "SIM"), ("não", "NÃO")])
            if escolha5 == "sim":
                break
            yield Fala("Você não conseguirá avançar sem participar do desafio.")
        if random.choice(["sorte", "azar"]) == "sorte":
            yield Item('livro_antigo')
            yield Fala("Parabéns! Você encontrou um livro de feitiços antigo com vários feitiços!")
            e.tem_item = True
        else:
            yield Item('pocao_vazia', guardar=False)
            yield Fala("Que azar! Você encontrou uma poção sem efeito.")
        yield Acao('abrir')
        yield Fala("A passagem se abriu! Você conseguiu atravessar a sala.")

    yield MudarCena('fonte')
    yield Fala("Avançando, você encontra uma fonte mágica que cura ferimentos, mas sua magia está instável.")
    escolha6 = yield Pergunta("Deseja beber?", [("sim", "SIM"), ("não", "NÃO")])
    if escolha6 == "sim":
        if random.choice(["sorte", "azar"]) == "sorte":
            yield Acao('brilho')
            yield Cura()
            yield Fala(f"A água brilha intensamente! Seus ferimentos foram curados. Vida: {e.vida}/100")
        else:
            yield Acao('apagar')
            yield Fala("A água perdeu sua magia. Você não recebeu nenhum efeito.")
    else:
        yield Fala("Você decidiu não beber da fonte.")

    yield Fala("Seguindo adiante para a próxima sala...")
    yield MudarCena('dragao')
    yield Fala("O guardião da masmorra aparece: um poderoso dragão!")
    opcoes = [("lutar", "LUTAR"), ("fugir", "FUGIR")]
    if e.tem_flor:
        opcoes.append(("flor", "DAR A FLOR"))
    acao = yield Pergunta("O que a bruxa faz?", opcoes)

    if acao == "lutar":
        if e.tem_item and e.vida >= 50:
            yield Fala("Parabéns, você derrotou o dragão e obteve seu tesouro!")
            yield from final_bom(e, "o tesouro do dragão")
        elif e.tem_item and e.vida < 50:
            yield Dano(e.vida)
            yield Fala("Sua vida estava muito baixa...")
            yield from final_ruim(e, "você estava ferida demais para lutar.")
        else:
            yield Dano(e.vida)
            yield Fala("Você não era forte o bastante...")
            yield from final_ruim(e, "o dragão foi forte demais para você.")
    elif acao == "flor":
        yield Usar('flor')
        yield Fala("O dragão adorou e te deu o tesouro dele.")
        yield from final_secreto(e)
    else:
        yield Fala("Você fugiu para fora da masmorra.")
        yield from final_ruim(e, "você fugiu e ficou sem o tesouro.", fuga=True)


def roteiro(e):
    nome_anterior = ''
    while True:
        e.reiniciar()
        e.nome = yield PedirNome(nome_anterior)
        nome_anterior = e.nome
        yield from aventura(e)
        de_novo = yield Pergunta("Quer jogar de novo?", [("sim", "SIM"), ("não", "NÃO")])
        if de_novo == "não":
            break
    yield MudarCena('exterior', banner="OBRIGADA POR JOGAR!", bruxa=False)
    yield Fala("Obrigada por jogar!")


# ============================================================
#  A INTERFACE
# ============================================================
TECLAS_OK = (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE, pygame.K_z)
TECLAS_ANT = (pygame.K_LEFT, pygame.K_UP, pygame.K_a, pygame.K_w)
TECLAS_PROX = (pygame.K_RIGHT, pygame.K_DOWN, pygame.K_d, pygame.K_s)


class Jogo:
    def __init__(self):
        try:
            self.tela = pygame.display.set_mode((LARGURA, ALTURA), pygame.SCALED)
        except pygame.error:
            self.tela = pygame.display.set_mode((LARGURA, ALTURA))
        pygame.display.set_caption("Witch Path")
        carregar_sprites()
        pygame.display.set_icon(pygame.transform.scale(contorno(SPR['chapeu']), (32, 20)))
        self.fonte = FontePixel()
        self.sons = Sons()
        self.relogio = pygame.time.Clock()
        self.t = 0.0
        self.rodando = True

        self.e = Estado()
        self.gen = roteiro(self.e)
        self.titulo = CenaExterior(self, altura=ALTURA, bruxa=True)
        self.titulo.bruxa_x = 40
        self.mostrando_titulo = True
        self.cena = None

        self.modo = None             # 'fala', 'pergunta', 'nome', 'fade'
        self.linhas = []
        self.total = 0
        self.revelado = 0.0
        self.opcoes = []
        self.rects_opcoes = []
        self.sel = 0
        self.nome_digitado = ''

        self.fade = 1.0
        self.fade_fase = None
        self.fade_trocar = self.fade_fim = None
        self.tremor = 0.0
        self.flash = 0.0
        self.flash_cor = (255, 0, 0)
        self.piscar_ate = 0.0
        self.vida_mostrada = 100.0
        self.inventario = []
        self.voando = []             # itens indo para a barra de cima
        self.mostrados = []          # itens que aparecem e somem
        self.flutuantes = []         # números de dano/cura
        self.camada = pygame.Surface((LARGURA, ALTURA), pygame.SRCALPHA)

        self.avancar(None)

    # --------------------------------------------------------
    #  conversa com a história
    # --------------------------------------------------------
    def avancar(self, valor=None):
        while True:
            try:
                pedido = self.gen.send(valor)
            except StopIteration:
                self.rodando = False
                return
            valor = None
            if isinstance(pedido, Dano):
                self.aplicar_dano(pedido.valor)
            elif isinstance(pedido, Cura):
                self.aplicar_cura()
            elif isinstance(pedido, Item):
                self.pegar_item(pedido.nome, pedido.guardar)
            elif isinstance(pedido, Usar):
                if pedido.nome in self.inventario:
                    self.inventario.remove(pedido.nome)
                self.cena.acao(pedido.nome)
                self.sons.tocar('cura')
            elif isinstance(pedido, Acao):
                self.cena.acao(pedido.nome)
                self.sons.tocar({'abrir': 'porta', 'brilho': 'cura'}.get(pedido.nome, 'ok'))
            elif isinstance(pedido, MudarCena):
                self.trocar_cena(pedido)
                return
            elif isinstance(pedido, Fala):
                self.mostrar_texto(pedido.texto, [])
                return
            elif isinstance(pedido, Pergunta):
                self.mostrar_texto(pedido.texto, pedido.opcoes)
                return
            elif isinstance(pedido, PedirNome):
                self.ir_para_titulo(pedido.padrao)
                return

    def iniciar_fade(self, ao_trocar, ao_terminar):
        self.modo = 'fade'
        self.fade_fase = 'saindo'
        self.fade_trocar, self.fade_fim = ao_trocar, ao_terminar

    def trocar_cena(self, pedido):
        def trocar():
            self.mostrando_titulo = False
            self.limpar_texto()
            self.cena = CENAS[pedido.nome](self, **pedido.params)

        def fim():
            if self.cena.som_entrada:
                self.sons.tocar(self.cena.som_entrada)
            self.avancar()
        self.iniciar_fade(trocar, fim)

    def ir_para_titulo(self, padrao):
        def trocar():
            self.mostrando_titulo = True
            self.limpar_texto()
            self.inventario = []
            self.vida_mostrada = 100
            self.nome_digitado = padrao

        def fim():
            self.modo = 'nome'
        self.iniciar_fade(trocar, fim)

    def limpar_texto(self):
        self.linhas, self.opcoes, self.rects_opcoes = [], [], []
        self.total = 0
        self.revelado = 0

    def mostrar_texto(self, texto, opcoes):
        self.linhas = self.fonte.quebrar(texto.upper(), 296)
        self.total = sum(len(l) for l in self.linhas)
        self.revelado = 0.0
        self.opcoes = opcoes
        self.sel = 0
        self.modo = 'pergunta' if opcoes else 'fala'
        self.calcular_opcoes()

    def calcular_opcoes(self):
        self.rects_opcoes = []
        y = CAIXA_Y + 6 + len(self.linhas) * FontePixel.LINHA + 3
        x = 22
        for valor, rotulo in self.opcoes:
            w = self.fonte.largura(rotulo)
            if x + w > 306:
                x = 22
                y += FontePixel.LINHA
            self.rects_opcoes.append(pygame.Rect(x - 8, y, w + 10, FontePixel.LINHA))
            x += w + 20

    # --------------------------------------------------------
    #  efeitos
    # --------------------------------------------------------
    def pos_bruxa(self):
        x = self.cena.bruxa_x if self.cena else 30
        return x + 7, CENA_Y + PE - 26

    def aplicar_dano(self, n):
        if n <= 0:
            return
        self.e.vida = max(0, self.e.vida - n)
        self.tremor = 0.4
        self.flash, self.flash_cor = 0.35, (220, 40, 60)
        self.piscar_ate = self.t + 0.8
        x, y = self.pos_bruxa()
        self.flutuantes.append([f"-{n}", x, y, (255, 90, 90), 1.2])
        self.sons.tocar('dano')

    def aplicar_cura(self):
        ganho = 100 - self.e.vida
        self.e.vida = 100
        self.flash, self.flash_cor = 0.4, (120, 240, 255)
        x, y = self.pos_bruxa()
        self.flutuantes.append([f"+{ganho}", x, y, (120, 255, 160), 1.2])
        for i in range(20):
            a = i / 20 * math.tau
            self.cena.part.emitir(x + math.cos(a) * 8, y - CENA_Y + 14 + math.sin(a) * 10,
                                  math.cos(a) * 6, -18, 1.0, [COR_TEXTO, (143, 227, 240), (90, 200, 160)])
        self.sons.tocar('cura')

    def pegar_item(self, nome, guardar):
        pos = self.cena.remover_item(nome) if self.cena else None
        if pos is None:
            x, y = self.pos_bruxa()
        else:
            x, y = pos[0], pos[1] + CENA_Y - 6
        if guardar:
            self.voando.append([nome, x, y, self.t])
            self.sons.tocar('item')
        else:
            self.mostrados.append([nome, x, y, self.t])
            self.sons.tocar('ok')

    def desenhar_bruxa(self, s, x, pe, t):
        if self.t < self.piscar_ate and int(self.t * 16) % 2 == 0:
            return
        spr = SPR['bruxa']
        bob = int(t * 2.2) % 2
        y = pe - spr.get_height() + bob
        s.blit(spr, (x, y))
        # varinha + estrelinha piscando
        for i in range(3):
            s.fill(PALETA['N'], (x + 13 + i, y + 14 - i, 1, 1))
        est = SPR['estrela1'] if int(t * 5) % 2 else SPR['estrela2']
        s.blit(est, (x + 15, y + 9))

    # --------------------------------------------------------
    #  entrada do jogador
    # --------------------------------------------------------
    def confirmar(self):
        if self.modo == 'fala':
            if self.revelado < self.total:
                self.revelado = self.total
            else:
                self.sons.tocar('ok')
                self.avancar()
        elif self.modo == 'pergunta':
            if self.revelado < self.total:
                self.revelado = self.total
            else:
                self.sons.tocar('ok')
                self.avancar(self.opcoes[self.sel][0])

    def mover(self, d):
        if self.modo == 'pergunta' and self.revelado >= self.total:
            self.sel = (self.sel + d) % len(self.opcoes)
            self.sons.tocar('mover')

    def eventos(self):
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                self.rodando = False
            elif ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_ESCAPE:
                    self.rodando = False
                elif ev.key == pygame.K_F11:
                    pygame.display.toggle_fullscreen()
                elif self.modo == 'nome':
                    if ev.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                        nome = self.nome_digitado.strip().title()
                        if nome:
                            self.sons.tocar('ok')
                            self.modo = None
                            self.avancar(nome)
                    elif ev.key == pygame.K_BACKSPACE:
                        self.nome_digitado = self.nome_digitado[:-1]
                elif ev.key in TECLAS_OK:
                    self.confirmar()
                elif ev.key in TECLAS_ANT:
                    self.mover(-1)
                elif ev.key in TECLAS_PROX:
                    self.mover(1)
            elif ev.type == pygame.TEXTINPUT and self.modo == 'nome':
                for c in ev.text:
                    if len(self.nome_digitado) < 12 and (c.isalpha() or c == ' ') and self.fonte.suporta(c):
                        self.nome_digitado += c
                        self.sons.tocar('blip')
            elif ev.type == pygame.MOUSEMOTION and self.modo == 'pergunta' and self.revelado >= self.total:
                for i, r in enumerate(self.rects_opcoes):
                    if r.collidepoint(ev.pos) and i != self.sel:
                        self.sel = i
                        self.sons.tocar('mover')
            elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                if self.modo == 'pergunta' and self.revelado >= self.total:
                    for i, r in enumerate(self.rects_opcoes):
                        if r.collidepoint(ev.pos):
                            self.sel = i
                            self.confirmar()
                            break
                elif self.modo in ('fala', 'pergunta'):
                    self.confirmar()

    # --------------------------------------------------------
    #  atualização
    # --------------------------------------------------------
    def atualizar(self, dt):
        self.t += dt
        if self.modo == 'fade':
            if self.fade_fase == 'saindo':
                self.fade = min(1.0, self.fade + dt / 0.3)
                if self.fade >= 1:
                    self.fade_trocar()
                    self.fade_fase = 'entrando'
            else:
                self.fade = max(0.0, self.fade - dt / 0.3)
                if self.fade <= 0:
                    self.modo = None
                    self.fade_fim()
        if self.modo in ('fala', 'pergunta') and self.revelado < self.total:
            antes = int(self.revelado)
            self.revelado = min(self.total, self.revelado + dt * 55)
            if int(self.revelado) // 2 != antes // 2:
                self.sons.tocar('blip')
        self.tremor = max(0.0, self.tremor - dt)
        self.flash = max(0.0, self.flash - dt)
        alvo = self.e.vida
        if self.vida_mostrada > alvo:
            self.vida_mostrada = max(alvo, self.vida_mostrada - dt * 60)
        else:
            self.vida_mostrada = min(alvo, self.vida_mostrada + dt * 60)
        for f in self.flutuantes:
            f[2] -= dt * 14
            f[4] -= dt
        self.flutuantes = [f for f in self.flutuantes if f[4] > 0]
        ainda = []
        for v in self.voando:
            if self.t - v[3] >= 0.7:
                self.inventario.append(v[0])
            else:
                ainda.append(v)
        self.voando = ainda
        self.mostrados = [m for m in self.mostrados if self.t - m[3] < 1.4]
        if self.mostrando_titulo:
            self.titulo.atualizar(dt, self.t)
        elif self.cena:
            self.cena.atualizar(dt, self.t)

    # --------------------------------------------------------
    #  desenho
    # --------------------------------------------------------
    def caixa(self, s, rect, cor=COR_CAIXA):
        r = pygame.Rect(rect)
        s.fill(COR_CONTORNO, r.inflate(2, 2))
        s.fill(COR_TEXTO, r)
        s.fill(COR_BORDA, r.inflate(-2, -2))
        s.fill(cor, r.inflate(-4, -4))
        for cx, cy in ((r.left - 1, r.top - 1), (r.right, r.top - 1), (r.left - 1, r.bottom), (r.right, r.bottom)):
            s.fill(COR_PRETO, (cx, cy, 1, 1))
        for cx, cy in ((r.left, r.top), (r.right - 1, r.top), (r.left, r.bottom - 1), (r.right - 1, r.bottom - 1)):
            s.fill(COR_CONTORNO, (cx, cy, 1, 1))

    def desenhar_hud(self, s):
        s.fill(COR_HUD, (0, 0, LARGURA, HUD_H))
        s.fill(COR_BORDA, (0, HUD_H - 2, LARGURA, 1))
        s.fill(COR_CONTORNO, (0, HUD_H - 1, LARGURA, 1))
        mini = SPR['chapeu']
        s.blit(mini, (3, 3))
        self.fonte.desenhar(s, self.e.nome, 20, 0, COR_DESTAQUE, sombra=COR_CONTORNO)
        # espaços de itens
        for i in range(5):
            x = 132 + i * 14
            s.fill(COR_CONTORNO, (x, 0, 13, 12))
            s.fill((40, 32, 66), (x + 1, 1, 11, 10))
            if i < len(self.inventario):
                spr = SPR['item_' + self.inventario[i]]
                s.blit(spr, (x + 7 - spr.get_width() // 2, 6 - spr.get_height() // 2))
        # vida
        baixa = self.e.vida <= 30
        cor_x = 222
        if not (baixa and int(self.t * 4) % 2 == 0):
            s.blit(SPR['coracao'], (cor_x, 3))
        bx, bw = cor_x + 10, 56
        s.fill(COR_CONTORNO, (bx - 1, 3, bw + 2, 7))
        s.fill((60, 24, 40), (bx, 4, bw, 5))
        v = self.vida_mostrada / 100
        cor = (90, 200, 90) if v > 0.5 else (230, 190, 60) if v > 0.25 else (220, 60, 60)
        enche = int(bw * v)
        if self.e.vida < self.vida_mostrada:
            s.fill(COR_TEXTO, (bx, 4, enche, 5))
            enche = int(bw * self.e.vida / 100)
        s.fill(cor, (bx, 4, enche, 5))
        s.fill(clarear(cor, 50), (bx, 4, enche, 1))
        self.fonte.desenhar(s, str(int(round(self.vida_mostrada))), bx + bw + 4, 0, COR_TEXTO, sombra=COR_CONTORNO)

    def desenhar_caixa_texto(self, s):
        self.caixa(s, (3, CAIXA_Y + 2, LARGURA - 6, ALTURA - CAIXA_Y - 5))
        restante = int(self.revelado)
        y = CAIXA_Y + 6
        for linha in self.linhas:
            self.fonte.desenhar(s, linha[:max(0, restante)], 12, y, COR_TEXTO, sombra=(14, 10, 30))
            restante -= len(linha)
            if restante <= 0:
                break
            y += FontePixel.LINHA
        completo = self.revelado >= self.total
        if self.modo == 'fala' and completo and int(self.t * 3) % 2 == 0:
            s.blit(SPR['seta_baixo'], (LARGURA - 16, ALTURA - 12))
        if self.modo == 'pergunta' and completo:
            for i, ((valor, rotulo), r) in enumerate(zip(self.opcoes, self.rects_opcoes)):
                ativo = i == self.sel
                cor = COR_DESTAQUE if ativo else COR_OPCAO
                self.fonte.desenhar(s, rotulo, r.x + 8, r.y, cor, sombra=(14, 10, 30))
                if ativo:
                    dx = int(self.t * 4) % 2
                    s.blit(SPR['seta'], (r.x + 1 + dx, r.y + 3))

    def desenhar_titulo(self, s):
        self.titulo.desenhar(s, self.t)
        f = self.fonte
        img = f.render("WITCH PATH", COR_DESTAQUE, 3, COR_CONTORNO)
        s.blit(img, (LARGURA // 2 - img.get_width() // 2, 4 + round(math.sin(self.t * 2) * 1.5)))
        sub = "O CAMINHO DA BRUXA"
        f.desenhar(s, sub, LARGURA // 2 - f.largura(sub) // 2, 40, COR_TEXTO, sombra=COR_CONTORNO)
        if self.modo == 'nome':
            self.caixa(s, (70, 84, 180, 44))
            p = "DIGITE O NOME DA BRUXA:"
            f.desenhar(s, p, LARGURA // 2 - f.largura(p) // 2, 89, COR_OPCAO)
            nome = self.nome_digitado.upper()
            w = f.largura(nome)
            x = LARGURA // 2 - (w + 6) // 2
            s.fill((14, 10, 30), (84, 104, 152, 15))
            f.desenhar(s, nome, x, 106, COR_DESTAQUE)
            if int(self.t * 2.5) % 2 == 0:
                s.fill(COR_TEXTO, (x + w + 2, 115, 5, 1))
            if int(self.t * 1.5) % 2 == 0:
                d = "ENTER PARA COMEÇAR"
                f.desenhar(s, d, LARGURA // 2 - f.largura(d) // 2, 164, COR_TEXTO, sombra=COR_CONTORNO)

    def desenhar(self):
        s = self.tela
        s.fill(COR_PRETO)
        if self.mostrando_titulo:
            self.desenhar_titulo(s)
        else:
            self.desenhar_hud(s)
            area = s.subsurface((0, CENA_Y, LARGURA, CENA_H))
            if self.cena:
                if self.tremor > 0:
                    tmp = pygame.Surface((LARGURA, CENA_H))
                    self.cena.desenhar(tmp, self.t)
                    area.fill(COR_PRETO)
                    area.blit(tmp, (random.randint(-3, 3), random.randint(-2, 2)))
                else:
                    self.cena.desenhar(area, self.t)
            self.desenhar_caixa_texto(s)
            # itens voando até a barra de cima
            for nome, x0, y0, t0 in self.voando:
                k = min(1.0, (self.t - t0) / 0.7)
                slot = len(self.inventario) + self.voando.index([nome, x0, y0, t0])
                x1, y1 = 132 + min(slot, 4) * 14 + 6, 6
                x = x0 + (x1 - x0) * k
                y = y0 + (y1 - y0) * k - math.sin(k * math.pi) * 24
                spr = SPR['item_' + nome]
                s.blit(spr, (int(x) - spr.get_width() // 2, int(y) - spr.get_height() // 2))
            # itens que aparecem e somem (amaldiçoados / vazios)
            for nome, x, y, t0 in self.mostrados:
                k = (self.t - t0) / 1.4
                if k > 0.6 and int(self.t * 12) % 2 == 0:
                    continue
                spr = SPR['item_' + nome]
                s.blit(spr, (int(x) - spr.get_width() // 2, int(y - k * 14) - spr.get_height() // 2))
            for texto, x, y, cor, vida in self.flutuantes:
                img = self.fonte.render(texto, cor, 1, COR_CONTORNO)
                s.blit(img, (int(x) - img.get_width() // 2, int(y)))
        if self.flash > 0:
            self.camada.fill(self.flash_cor + (int(160 * self.flash / 0.4),))
            s.blit(self.camada, (0, 0))
        if self.fade > 0:
            self.camada.fill((0, 0, 0, int(255 * self.fade)))
            s.blit(self.camada, (0, 0))
        pygame.display.flip()

    def executar(self):
        while self.rodando:
            dt = min(self.relogio.tick(FPS) / 1000, 0.05)
            self.eventos()
            self.atualizar(dt)
            self.desenhar()


def main():
    pygame.mixer.pre_init(22050, -16, 1, 512)
    pygame.init()
    Jogo().executar()
    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
