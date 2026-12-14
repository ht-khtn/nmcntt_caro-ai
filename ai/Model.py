#cai nay chi la mo hinh hoi quy tuyen tinh thoi nen con hoi ga :(((
import json
from pathlib import Path
class linear_caro:
    def __init__(self):
        self.bias=0
        self.weight=[0]*12
        self.model_path = Path(__file__).resolve().with_name("model.json")
        self.load_parameter()
    
    def predict(self,list_state):
        V=0
        for i in range (len(list_state)):
            V=V+self.weight[i]*list_state[i]
        V=V+self.bias
        return V
    
    def training(self,list_state,target):
        V=self.predict(list_state)
        for i in range (len(list_state)):
            self.weight[i]=self.weight[i] + 0.00000006767*(target - V)*list_state[i]
        self.bias = self.bias + 0.00000006767*(target - V)
    
    def save_parameter(self):
        data = {
            "weight":self.weight,
            "bias":self.bias
        }
        with self.model_path.open("w", encoding="utf-8") as file:
            json.dump(data,file)
    
    def load_parameter(self):
        try:
            with self.model_path.open("r", encoding="utf-8") as file:
                data = json.load(file)
                self.weight = data["weight"]
                self.bias   = data["bias"]
        except FileNotFoundError:
            self.weight = [0]*12
            self.bias = 0

    def loss_calculate(self, data):
        total=0
        for feature,target in data:
            V=self.predict(feature)
            total =total + (target - V) ** 2
        if len(data)==0:
            return None 
        return total/len(data)

    def comb(self, data, max_epo=10000):
        if len(data) == 0:
            return
        loss_unchanged_count = 0
        best_loss = self.loss_calculate(data)
        best_weight = self.weight.copy()
        best_bias = self.bias
        for epoch in range(max_epo):
            for feature,target in data:
                self.training(feature,target)
            loss = self.loss_calculate(data)
            if loss is not None and loss < best_loss:
                best_loss = loss
                loss_unchanged_count = 0
                best_weight = self.weight.copy()
                best_bias = self.bias
            else:
                loss_unchanged_count += 1
                if loss_unchanged_count >= 10:
                    break
        self.weight = best_weight
        self.bias = best_bias
        self.save_parameter()
