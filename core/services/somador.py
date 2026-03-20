import os
from datetime import datetime

class CNABProcessor:
    def __init__(self):
        # Constantes baseadas no seu VBA
        self.POS_VALOR_DETALHE = 119 # Em Python começa em 0, então 120-1
        self.TAM_VALOR_DETALHE = 15
        self.POS_VALOR_TOTAL_LOTE = 23
        self.TAM_VALOR_TOTAL_LOTE = 18
        self.TAM_CHAVE_CONTA = 13
        self.POS_QTD_REG_LOTE = 17
        self.TAM_QTD_REG_LOTE = 6
        self.POS_QTD_REG_ARQ = 23
        self.TAM_QTD_REG_ARQ = 6

    def replace_at(self, original, start, length, new_text):
        # Garante que o texto novo tenha o tamanho exato preenchendo com zeros à esquerda
        new_text = str(new_text).zfill(length)
        if len(new_text) > length:
            new_text = new_text[-length:]
        return original[:start] + new_text + original[start + length:]

    def processar(self, caminho_origem, pasta_saida):
        header_arq = ""
        header_lote = ""
        trailer_lote = ""
        trailer_arq = ""
        
        contas_valores = {} # Equivalente ao Dictionary 'contas'
        linhas_b = {}       # Guarda Segmento B e a linha base do A

        with open(caminho_origem, 'r') as f:
            lines = f.readlines()

        mover_prox_b = False
        ultima_conta = ""

        # --- LEITURA E AGRUPAMENTO ---
        for linha in lines:
            linha = linha.strip('\n')
            if not linha.strip(): continue

            tipo = linha[7] # Posição 8 no VBA

            if tipo != "3":
                if tipo == "0": header_arq = linha
                elif tipo == "1": header_lote = linha
                elif tipo == "5": trailer_lote = linha
                elif tipo == "9": trailer_arq = linha
            else:
                seg = linha[13] # Posição 14 no VBA
                if seg == "A":
                    conta = linha[29:29+self.TAM_CHAVE_CONTA].strip()
                    valor_str = linha[self.POS_VALOR_DETALHE : self.POS_VALOR_DETALHE + self.TAM_VALOR_DETALHE]
                    valor_real = int(valor_str) # CNAB usa inteiros (centavos)

                    if conta in contas_valores:
                        contas_valores[conta] += valor_real
                    else:
                        contas_valores[conta] = valor_real
                        linhas_b[f"{conta}_A"] = linha
                    
                    ultima_conta = conta
                    mover_prox_b = True
                
                elif seg == "B" and mover_prox_b:
                    linhas_b[f"{ultima_conta}_B"] = linha
                    mover_prox_b = False

        # --- GRAVAÇÃO ---
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        nome_final = f"CNAB_PROCESSADO_{timestamp}.TXT"
        caminho_final = os.path.join(pasta_saida, nome_final)

        sequencial = 0
        soma_total = 0

        with open(caminho_final, 'w') as out:
            out.write(header_arq + "\n")
            out.write(header_lote + "\n")

            for conta in contas_valores:
                # Processa Segmento A
                sequencial += 1
                linha_a = linhas_b[f"{conta}_A"]
                valor_somado = contas_valores[conta]
                
                linha_a = self.replace_at(linha_a, self.POS_VALOR_DETALHE, self.TAM_VALOR_DETALHE, valor_somado)
                # Atualiza sequencial do registro no lote (pos 9 a 13)
                linha_a = linha_a[:8] + str(sequencial).zfill(5) + linha_a[13:]
                out.write(linha_a + "\n")
                
                soma_total += valor_somado

                # Processa Segmento B se existir
                if f"{conta}_B" in linhas_b:
                    sequencial += 1
                    linha_b = linhas_b[f"{conta}_B"]
                    linha_b = linha_b[:8] + str(sequencial).zfill(5) + linha_b[13:]
                    out.write(linha_b + "\n")

            # --- TRAILERS ---
            # Qtd registros lote: Sequencial + Header Lote + Trailer Lote
            qtd_lote = str(sequencial + 2).zfill(self.TAM_QTD_REG_LOTE)
            tmp_trailer_lote = self.replace_at(trailer_lote, self.POS_QTD_REG_LOTE, self.TAM_QTD_REG_LOTE, qtd_lote)
            tmp_trailer_lote = self.replace_at(tmp_trailer_lote, self.POS_VALOR_TOTAL_LOTE, self.TAM_VALOR_TOTAL_LOTE, soma_total)
            out.write(tmp_trailer_lote + "\n")

            # Qtd registros arquivo: Sequencial + 2 (lote) + Header Arq + Trailer Arq
            if trailer_arq:
                qtd_arq = str(sequencial + 4).zfill(self.TAM_QTD_REG_ARQ)
                tmp_trailer_arq = self.replace_at(trailer_arq, self.POS_QTD_REG_ARQ, self.TAM_QTD_REG_ARQ, qtd_arq)
                out.write(tmp_trailer_arq + "\n")

        return caminho_final