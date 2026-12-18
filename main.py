import random 

def perguntar(pergunta, opcoes):
    while True:
        resposta = input(pergunta + " (" + "/".join(opcoes) + "): ")
        resposta = resposta.lower().strip()
        if resposta in opcoes:
            return resposta
        print("Opção inválida, tente de novo!")
        
def final_ruim(nome, motivo, vida):
    print("\n--- FIM DE JOGO ---")
    print(nome.upper() + ", " + motivo)
    print("Vida final:", vida, "/100")

def final_bom(nome, vida, item):
    print("\n--- VOCÊ VENCEU! ---")
    print(nome.upper() + " escapou da masmorra com " + str(vida) + " de vida!")
    print("Itens conquistados:", item)
    
def final_secreto(nome, vida):
    print("\n--- VOCÊ VENCEU! ---")
    print(nome.upper() + " escapou da masmorra com " + str(vida) + " de vida!")
    print("O dragão agora é seu familiar e andará com você!")
    

def jogar():

    nome = input("digite o nome da bruxa: ").strip().title()
    print("\nNo horizonte, uma masmorra antiga se ergue...")
    print(f"Havia uma bruxa chamada {nome}.")
    print("Ainda era uma iniciante, mas sonhava com grandes feitos.")
    print("E hoje, muito empolgada, ela começa a sua aventura em busca dos tesouros antigos!")

    vida = 100
    tem_item = False
    tem_flor = False
    
    print("\n" + nome + " entra na masmorra escura com sua varinha...")
    
    caminho1 = perguntar("Qual caminho a bruxa segue?", ["1", "2", "3"])
    
    if caminho1 == "1":
        print("Você encontra dois itens, escolha um.")
        escolha1 = perguntar("Qual item você deseja?", ["colar", "chave"])
        if escolha1 == "colar":
            tem_item = True
            print("\nVocê equipou o colar! ele aumenta seu poder mágico.")     
        else:
            vida = vida - 40
            print(f"\nAi! A chave estava amaldiçoada. Vida: {vida}/100")
    elif caminho1 == "2":
        print("você encontra vários goblins se reunindo")
        escolha2 = perguntar("O que deseja fazer?", ["lutar", "emboscar", "fugir"])
        if escolha2 == "lutar":
            vida = 0
            final_ruim(nome,"Você é fraca demais para derrotar os goblins", vida)
            return
        elif escolha2 == "emboscar":
            print("\nVocê conseguiu! os goblins foram emboscados")
            print("Conseguiu o tesouro deles um cajado lendário")
            tem_item = True
        else:
            print("\nVocê fugiu para fora da masmorra.")
            final_ruim(nome, "você fugiu e ficou sem o tesouro.", vida)
            return
    else:
        vida = vida - 60
        print(f"Você caiu em uma armadilha. Vida: {vida}/100, e encontrou dois itens, escolha um.")
        escolha3 = perguntar("Qual você deseja?", ["livro de feitiços", "flor"])
        if escolha3 == "livro de feitiços":
            print("\nO livro de feitiços estava em branco.")
        else:
            print("\nvocê obteve uma linda flor!")
            tem_flor = True
    
    caminho2 = perguntar("\nVocê vê dois corredores. Qual segue?", ["esquerda", "direita"])
    
    if caminho2 == "esquerda":
        escolha4 = perguntar("\nVocê encontrou um altar com dois itens, escolha um.", ["calice", "poção"])
        if escolha4 == "calice":
            print("\nVocê bebeu o liquido que estava no calice.")
            vida = vida - 30
            print(f"O liquido era veneno, Vida: {vida}/100.")
        else:
            print("\nVocê bebeu a poção. ela aumentou sua mana")
            tem_item = True
    else:
        print("\nVocê encontrou uma sala sem saida. tente a sorte em um desafio e a passagem se abrirá.")
        print("No centro há um pedestal com duas opções de recompensa")
        
        tentar = True
        while tentar:
            escolha5 = perguntar("tentar a sorte?", ["sim", "não"])
            if escolha5 == "sim":
                sorte = random.choice(["sorte", "azar"])

                if sorte == "sorte":
                    print("\nParabéns! Você encontrou um livro de feitiços antigo com vários feitiços!")
                    tem_item = True
                else:
                    print("\nQue azar! Você encontrou uma Poção sem Efeito.")
                    
                print("\nA passagem se abriu! Você conseguiu atravessar a sala.")
                tentar = False
            else:
                print("\nVocê não conseguirá avançar sem participar do desafio.")
                
    print("\nAvançando você encontra uma fonte mágica que cura ferimentos, mas sua magia está instável.")  
    
    escolha6 = perguntar("Deseja beber?", ["sim", "não"])
    if escolha6 == "sim":
        sorte = random.choice(["sorte", "azar"])

        if sorte == "sorte":
            vida = 100
            print(f"\nA água brilha intensamente! Seus ferimentos foram curados. Vida: {vida}/100")
        else:
            print("\nA água perdeu sua magia. Você não recebeu nenhum efeito.")
    else:
        print("\nVocê decidiu não beber da fonte")
    
    
    print("\nseguindo adiante para próxima sala...")
    print("\nO guardião da masmorra aparece um poderoso dragão.")
    
    opcoes = ["lutar", "fugir"]
    if tem_flor:
        opcoes.append("flor")
    acao = perguntar("O que a bruxa faz?", opcoes)
    
    if acao == "lutar":
        if tem_item and vida >= 50:
            print("\nParabéns você derrotou o dragão e obteve seu tesouro!")
            final_bom(nome, vida, "o tesouro do dragão")
        elif tem_item and vida < 50:
            vida = 0
            print("\nSua vida estava muito baixa...")
            final_ruim(nome, "Você estava ferido demais para lutar.", vida)
        else:
            vida = 0
            print("\nVocê não era forte o bastante...")
            final_ruim(nome, "o dragão foi forte demais para você.", vida)
    elif acao == "flor":
            print("\nO dragão adorou e te deu o tesouro dele.")
            final_secreto(nome, vida)
    else:
        print("\nVocê fugiu para fora da masmorra.")
        final_ruim(nome, "você fugiu e ficou sem o tesouro.", vida)

jogando = True
while jogando:
    jogar()
    de_novo = perguntar("\nQuer jogar de novo?", ["sim", "não"])
    if de_novo == "não":
        jogando = False
 
print("Obrigada por jogar!")
            
            
            
        
        

