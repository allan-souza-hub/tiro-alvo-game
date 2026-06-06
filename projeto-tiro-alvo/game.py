import pygame
import math
import json
import os
import random
import copy
from obstaculos import object
from rede_neural import rede

pygame.init()
tamanho  = (1000,950)
tela = pygame.display.set_mode(tamanho)
clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial",22)

cores= {
    "Black": (0,0,0),
    "White": (200,200,200),
    "Red": (240,140,140),
    "Blue": (140,140,240),
    "Green": (140,240,140)
}
obj1 = object("Bomba",1,2,5,0.002)
obj2 = object("caixa de munição",2,3,5,0.00012)
obj3 = object("Caixa de vida",3,2,10,0.000008)
li=[obj1,obj2,obj3]
class Bombardier:
    def __init__(self,display):
        self.view = display
        self.pos =[500,860]
        self.angle = 90
        self.bullets = []
        self.ele = []
        self.score = 0
        self.vidas= 3
        self.speed = 10
        self.ammo = 1200
        self.ia = rede(4,12,3)
        #carregando arquivo dos pesos da rede
        
        
        if os.path.exists("pesos.json") and os.path.getsize("pesos.json") > 0:
            try:
                self.ia.carregar_dados("pesos.json")
                print("Pesos carregados com sucesso.")
            except json.JSONDecodeError:
                print("Arquivo de pesos inválido, iniciando do zero.")
        else:
            print("Nenhum treinamento encontrado, iniciando do zero.")

    #métricas
        self.angle = max(0,min(180,self.angle))
        self.recompensa = []
        self.record = 0
        self.med = 0
        self.queda  = 0.6
        self.rec = 0
        self.atuou = False
        self.ene_an = 0
        self.errold =0

    def criar_elementos(self):
        n = random.random()
        for i in range(len(li)):
            if n <li[i].taxa:
                self.ele.append(copy.deepcopy(li[i]))
                self.ele[-1].x = random.randint(0,976)
                self.ele[-1].y = 2
        
               
                    

    def reiniciar(self):
        if self.vidas <=0:
            # print(self.recompensa[-1])
            if sum(self.recompensa) > self.record:
                self.record = sum(self.recompensa[:])
                print(f"Recorde de recompensa: {self.record}")
            self.med = sum(self.recompensa[:])
            self.bullets.clear()
            self.score = 0
            self.ammo = 1200
            self.ele = []
            self.pos = [500,860]
            self.vidas = 3
            
            self.ia.learn(self.recompensa)
            self.ia.salvar_dados("pesos.json")
            self.recompensa.clear()
            return True
        else:
            return False

    def desenhar_elementos(self):
        if self.ele is not None:
            for a in range(len(self.ele)):
                ent= pygame.Rect(self.ele[a].x,self.ele[a].y,24,24)
                if self.ele[a].tipo ==1:
                    pygame.draw.rect(self.view,cores["Red"],ent)
                    pygame.draw.rect(self.view,cores["White"],ent,1)
                elif self.ele[a].tipo ==2:
                    pygame.draw.rect(self.view,cores["Blue"],ent)
                    pygame.draw.rect(self.view,cores["White"],ent,1)
                elif self.ele[a].tipo ==3:
                    pygame.draw.rect(self.view,cores["Green"],ent)
                    pygame.draw.rect(self.view,cores["White"],ent,1)

    def mov_elementos(self):
        if self.ele is not None:
            for i in range(len(self.ele)-1,-1,-1):
                self.ele[i].x += random.uniform(-0.5,0.5)
                self.ele[i].y +=self.queda
                # self.ele[i].x += random.uniform(-0.5,0.5)
                if self.ele[i].y+24 >=self.pos[1]:
                    if self.ele[i].tipo ==1:
                        self.vidas-=1
                        self.rec -=8
                        
                    del(self.ele[i])
                    


    def bullet_travel(self):
        if self.bullets is not None:

            for i in range(len(self.bullets)-1,-1,-1):
                if self.bullets[i][0] is not None and self.bullets[i][1] is not None:
                    rad = math.radians(self.bullets[i][2])
                    nx = 1*math.cos(rad)
                    ny = 1*math.sin(rad)
                    self.bullets[i][0]+= nx*self.speed
                    self.bullets[i][1]-= ny*self.speed+random.uniform(-1,1)
                
                    #Colisão com limites
                    

                    if self.bullets[i][0] <0 or self.bullets[i][0] >tamanho[0] or self.bullets[i][1] <0 or self.bullets[i][1] >tamanho[1]:
                            del(self.bullets[i])
                            continue
                    #colisão com elementos
                    for j in range(len(self.ele)-1,-1,-1):
                        if self.bullets[i][0] >=self.ele[j].x and self.bullets[i][0]<=self.ele[j].x+24 and self.bullets[i][1] >=self.ele[j].y and self.bullets[i][1]<=self.ele[j].y+24:
                            idade = self.bullets[i][3]
                            if (0<= idade)and (idade <len(self.recompensa)):
                                self.recompensa[-idade] +=2.5
                            
                            del(self.bullets[i])
                            
                            if self.ele[j].dano():
                                if self.ele[j].tipo ==2:
                                    self.ammo +=500
                                elif self.ele[j].tipo ==3:
                                    self.vidas +=1
                                self.score+=self.ele[j].score
                               
                                del(self.ele[j])
                                
                            break

    
    def controle_ia(self):
        #fazendo um for para pegar os dados de cada inimigo e usar como entrada
        if len(self.ele) !=0 :
            # xn = self.pos[0] /tamanho[0]
            # yn = self.pos[1] / tamanho[1]
            
            ang_norm = (self.angle-90)/90
            elem = min(self.ele, key=lambda e: abs(self.pos[1] - e.y))
            #calculando a distancia do inimigo e o angulo a partir da posição do personagem
            dx =  elem.x+12-   self.pos[0]
            # dy = abs(self.pos[1] -  elem.y+12)
            # cat1 = (self.pos[0] - elem.x+12)
            # cat2 = (self.pos[1] - elem.y+12)
            # hip = math.hypot(cat1,cat2)
            # hip_norm = hip/tamanho[1]
            
            # enemie_ang_norm = math.degrees(math.atan2(dx,dy))/90
            # oldang = abs(enemie_ang_norm -ang_norm)
            # #calculando  o tempo para a bala acertar o alvo
            # tempo_tiro = hip/self.speed
            
            # dyf=elem.y +(tempo_tiro*self.queda)
            # cat2_futuro =(self.pos[1]-dyf)
            # hipf = math.hypot(cat1,cat2_futuro)
            # delta_hip = (hipf-hip)/hip
            # ang_futuro = math.degrees(math.asin(cat2_futuro/hipf))/90

            
            time_impact = (self.pos[1]-elem.y)/self.queda
            
            time_impact = max(0,min(2,(time_impact/(tamanho[1]/self.queda))))
            
            ele_norm = elem.tipo /3
            robo = self.ia.action([ele_norm,time_impact,dx,self.ammo/1200])
            
            act = robo
            act = max(0,min(2,act))
            self.atuou = True #Dizendo que a ia agiu


            olds =abs(dx/tamanho[0]) 
            #punindo por repetição
            if len(self.ia.act_index) >2:
                if self.ia.act_index[-1] == self.ia.act_index[-2]:
                    self.rec+=-0.001
        

            
            if act ==0:
                if self.pos[0]>8:
                    self.pos[0] -=4
            if act ==1:
                if self.pos[0] <988:
                    self.pos[0]+=4
            if  act == 2:
                if self.ammo> 0:
                    self.ammo -=1
                    
                    if olds <0.02:
                        
                        self.rec+=(time_impact/10)+0.025
                      
                        
                    else:
                        self.rec+=(time_impact/10)-0.025
                    if self.atuou:
                        self.bullets.append([self.pos[0],self.pos[1],self.angle,len(self.recompensa)])
                else:
                    self.rec -=0.4
            
            # if act ==2:
            #     if self.angle>= 18 and self.angle <159:
            #         self.angle +=3
                
            # if  act ==3:
            #     if self.angle> 18 and self.angle <=159:
            #         self.angle -=3
                
        
                
            
            #calculando distancia e angulo atuais
            dx2 =  elem.x+12 - self.pos[0]
            dy2 = self.pos[1] -  elem.y+12
            enemie_ang_norm2 = math.degrees(math.atan2(dx2,dy2))/90
            ang_norm2 = (self.angle-90)/90

            newang = abs(enemie_ang_norm2-ang_norm2)
            news = abs((dx2)/tamanho[0])
            deltas = olds-news
            # deltaang = oldang-newang
            self.rec += 0.01*(1-abs(dx2/(tamanho[0])))
            
          
        else:
            self.atuou = False
            act = random.randint(0,3)
            if act ==0:
                if self.pos[0]>8:
                    self.pos[0] -=4
            if act ==1:
                if self.pos[0] <988:
                    self.pos[0]+=4
        


        


    

    def controle(self):
        press = pygame.key.get_pressed()
        if press[pygame.K_LEFT]:
            if self.pos[0]>8:
                self.pos[0] -=4
        if press[pygame.K_RIGHT]:
            if self.pos[0] <988:
                self.pos[0]+=4
        if press[pygame.K_UP]:
            if self.angle>= 18 and self.angle <159:
                self.angle +=3
              
        if press[pygame.K_DOWN]:
            if self.angle> 18 and self.angle <=159:
                self.angle -=3
                
        if press[pygame.K_SPACE]:
            if self.ammo> 0:
                self.ammo -=1
                self.bullets.append([self.pos[0],self.pos[1],self.angle,len(self.recompensa)-1])

    def visu(self):
        #desenhando o canhão
        self.view.fill(cores["Black"])
        canon = pygame.Surface((50,50),pygame.SRCALPHA)
       
        art = pygame.Surface((20,20),pygame.SRCALPHA)
        pygame.draw.circle(art,cores["White"],(10,10),10)
        ret2 = pygame.Surface((35,10),pygame.SRCALPHA)
        pygame.draw.rect(ret2,cores["White"],(0,0,35,10))
        canon.blit(ret2,(25,20))
        canon.blit(art,(15,15))

        #rotacionando o canhão
        rot  = pygame.transform.rotozoom(canon,self.angle,1.0)
        rot_rect = rot.get_rect(center=(self.pos[0],self.pos[1]))
        self.view.blit(rot,rot_rect)
        #borda inferior 
        pygame.draw.rect(self.view,cores["White"],(0,860,1000,15))

        #desenhando os elementos
        self.desenhar_elementos()
        #bala
        for a in range(len(self.bullets)-1,-1,-1):
            bala = pygame.Surface((5,5),pygame.SRCALPHA)
            pygame.draw.circle(bala,cores["White"],(2.5,2.5),5)
            met_bala = bala.get_rect(center=(self.bullets[a][0],self.bullets[a][1]))
            self.view.blit(bala,met_bala)

        #Rodapé do jogo com informações
        vida = font.render(f"Vidas: {self.vidas}",True,cores["White"])
        municao = font.render(f"Munição: {self.ammo}",True,cores["White"])
        score = font.render(f"Pontuação: {self.score}",True,cores["White"])
        self.view.blit(vida,(10,900))
        self.view.blit(municao,(120,900))
        self.view.blit(score,(400,900))

jogo = Bombardier(tela)
jogo.visu()
end = False
#Funcionamento do controle do jogador
# while end == False:
#     for evento in pygame.event.get():
#         if evento.type == pygame.QUIT:
#             end = True
#     jogo.criar_elementos()
#     jogo.controle()
#     jogo.bullet_travel()
#     jogo.mov_elementos()
#     jogo.visu()
#     pygame.display.flip()
#     clock.tick(30)
    

#controle da ia
i = 1
while i <80000:
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            end = True
        if evento.type == pygame.KEYDOWN:
            if evento.key == pygame.K_i:
                print(f"Informações\nW1:\n{jogo.ia.w1}\n \nb1:\n{jogo.ia.b1}\n \nw2:\n{jogo.ia.w2}\n \nb2:\n{jogo.ia.b2}")
            if evento.key == pygame.K_s:
                jogo.ia.learn(jogo.recompensa)
                jogo.ia.salvar_dados("pesos.json")
                jogo.recompensa.clear()
                print("Dados do agente salvos")
    if jogo.atuou == True:
        jogo.recompensa.append(jogo.rec)
        
        jogo.rec = 0
    
    
    jogo.criar_elementos()
    jogo.controle_ia()
    jogo.mov_elementos()
    jogo.bullet_travel()
    
    jogo.visu()
    
    
    if jogo.reiniciar():
        if i%3 == 0:
            print(f"gen : {i}")
            print(f"Média das 3 ultimas jogadas: {jogo.med/3}")
            jogo.med = 0
        i+=1
        
    pygame.display.flip()
    clock.tick(400)