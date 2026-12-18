# Witch Path: O Caminho da Bruxa

Uma pequena aventura de escolhas. Você controla uma bruxa iniciante que entra numa masmorra antiga em busca de tesouros. Cada decisão muda o caminho, e você pode terminar vitoriosa, derrotada ou descobrir um final secreto.

![Tela de título](imagens/titulo.png)

O jogo tem duas versões com a mesma história:

| Versão | Arquivo | Como é |
|---|---|---|
| Pixel art | `jogo_pixel.py` | Janela com gráficos, animações e sons em estilo retrô |
| Terminal | `main.py` | Só texto, jogado direto no terminal |

## Como jogar

Você precisa ter o [Python 3](https://www.python.org/downloads/) instalado.

### Versão pixel art

```
pip install -r requirements.txt
python jogo_pixel.py
```

**Controles**

| Tecla | Ação |
|---|---|
| Setas ou WASD | Escolher uma opção |
| Enter, Espaço ou Z | Confirmar ou avançar o texto |
| Mouse | Passar por cima da opção e clicar |
| F11 | Tela cheia |
| Esc | Sair |

### Versão de terminal

Não precisa instalar nada além do Python:

```
python main.py
```

Digite a opção desejada e aperte Enter.

## A aventura

![Escolha do caminho](imagens/portas.png)

Logo na entrada, a bruxa precisa escolher entre três portas. Pelo caminho ela pode encontrar itens mágicos (alguns amaldiçoados), goblins, armadilhas, um desafio de sorte e uma fonte mágica instável. No fim, ela enfrenta o guardião da masmorra.

![O dragão guardião](imagens/dragao.png)

São quatro finais possíveis. Para vencer o dragão, a bruxa precisa chegar até ele forte e preparada... ou encontrar outro jeito.

## Sobre a versão pixel art

- Feita com [pygame](https://www.pygame.org/)
- Todos os gráficos (personagens, cenários, fonte com acentos) e sons são gerados pelo próprio código, sem arquivos de imagem ou áudio
- A tela tem 320×180 pixels e é ampliada sem borrar, para manter o visual de pixel art

## Licença

Distribuído sob a licença MIT. Veja o arquivo [LICENSE](LICENSE).
