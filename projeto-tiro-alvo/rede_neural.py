import math
import random
import json


class rede:
    def __init__(self, n_inputs,n_hidden,n_output=5):
        self.w1 = [[random.uniform(-1,1)  for a in range(n_inputs)] for c in range(n_hidden)]
        self.b1 = [0 for _ in range(n_hidden)]
        self.w2 = [[random.uniform(-1,1)  for a in range(n_hidden)] for c in range(n_output)]
        self.b2 = [0 for _ in range(n_output)]
        self.lr = 0.001
        self.epsilon = 0.06
        self.ini= []
        self.hid=[]
        self.out = []
        
        self.act_index = []
    #função sigmoid
    def sigmoid(self,x):
        x = max(-50, min(50, x))
        return 1/(1+math.exp(-x))
    
    
    def sample(self, probs):
        r = random.random()
        acc = 0
        for i, p in enumerate(probs):
            acc += p
            if r <= acc:
                return i
        return len(probs) - 1

    def softmax(self,z):
        e = [math.exp(v- max(z)) for v in z]
        s = sum(e)
        return[v/s for v in e]
    
    def foward(self,inp):
        self.ini.append(inp)
        hidden = []
        #calculo dos neuronio intermediarios
        for i in range(len(self.w1)):
            s_h= sum([self.w1[i][j] *inp[j] for j in range(len(self.w1[i]))])+self.b1[i]
            hidden.append(self.sigmoid(s_h))

        logits = []
        #calculo dos neuronios de saída
        for i in range(len(self.w2)):
            s_o = sum([self.w2[i][j] *hidden[j] for j in range(len(self.w2[i]))])+self.b2[i]
            logits.append(s_o)
        output = self.softmax(logits)
        self.hid.append(hidden)
        
        self.out.append(output)
        return output


    def action(self,inp):
        probs = self.foward(inp)
        if random.random()<self.epsilon:
            result= random.randint(0,len(probs)-1)
        else:
             result = self.sample(probs)
            
        self.epsilon = max(0.01, self.epsilon * 0.996)
        self.act_index.append(result)
        return result
    
    def learn(self,recompensa):

        
        gamma = 0.97
        G = 0
        retorno = []

        for r in reversed(recompensa):
            G = r + gamma * G
            retorno.insert(0, G)

        baseline = sum(retorno)/len(retorno)
        n = min(len(self.ini), len(recompensa))
        for a in range(n):
            x=self.ini[a]
            h=self.hid[a] 
            o = self.out[a]
            act = self.act_index[a]
            rec = retorno[a]-baseline
            rec = max(-10,min(10,rec))
            delta_out = []
            #definindo o delta das recompensas da saída
            for k in range(len(o)):
                    delta_out.append(((1 if k == act else 0) - o[k]) * rec)
                
            #atualizando os pesos e vieses dos neurônios ocultos
            
            for j in range(len(h)):
                grad_h = 0.0
                for k in range(len(o)):
                    grad_h += delta_out[k] * self.w2[k][j]

                delta_h = grad_h * h[j] * (1 - h[j])

                for i in range(len(x)):
                    self.w1[j][i] += self.lr * delta_h * x[i]

                self.b1[j] += self.lr * delta_h

            #atualizando os neurônios de saída
            
            for k in range(len(o)):
                grad = -o[k]
                if k == act:
                    grad += 1

                for j in range(len(h)):
                    self.w2[k][j] += self.lr * delta_out[k] *  h[j]
                    self.b2[k] += self.lr * delta_out[k] 
        self.ini.clear()
        self.hid.clear()
        self.out.clear()
        self.act_index.clear()

    def salvar_dados(self,caminho="pesos.json"):
            
            dados = {
                    "w1": self.w1,
                    "b1": self.b1,
                    "w2": self.w2,
                    "b2": self.b2
                }
            with open(caminho, "w") as f:
                json.dump(dados, f)

    def carregar_dados(self,caminho="pesos.json"):
    
        # with open(caminho, "r") as f:
        #         dados = json.load(f)

        # self.w1 = dados["w1"]
        # self.b1 = dados["b1"]
        # self.w2 = dados["w2"]
        # self.b2 = dados["b2"]

        
        with open(caminho, "r") as f:
                dados = json.load(f)

        def ajustar_matriz(matriz, linhas, colunas):
            nova_linha = []

            for i in range(linhas):
                linha = []
                for j in range(colunas):
                    if i < len(matriz) and j < len(matriz[i]):
                        linha.append(matriz[i][j])
                    else:
                        linha.append(0.0)  # preenche com zero
                nova_linha.append(linha)

            return nova_linha

        def ajustar_vetor(vetor, tamanho):
            novo = []
            for i in range(tamanho):
                if i < len(vetor):
                    novo.append(vetor[i])
                else:
                    novo.append(0.0)
            return novo

        # dimensões atuais da rede
        n_input = len(self.w1[0])
        n_hidden = len(self.w1)
        n_output = len(self.w2)

        # ajustando pesos
        self.w1 = ajustar_matriz(dados["w1"], n_hidden, n_input)
        self.w2 = ajustar_matriz(dados["w2"], n_output, n_hidden)

        # ajustando bias
        self.b1 = ajustar_vetor(dados["b1"], n_hidden)
        self.b2 = ajustar_vetor(dados["b2"], n_output)


