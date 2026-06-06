

class object:
    def __init__(self,nome,tipo,hp,score,taxa,x=0,y=0):
        self.nome = nome
        self.tipo = tipo
        self.hp = hp
        self.score = score
        self.taxa = taxa
        self.x=x
        self.y=y

    def dano(self):
        self.hp -=1
        if self.hp <=0:
            return True
        else:
            return False