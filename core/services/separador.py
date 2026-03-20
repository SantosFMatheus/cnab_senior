import os
from datetime import datetime

class CNABSeparator:
    def __init__(self):
        self.POS_VALOR_DETALHE = 119
        self.TAM_VALOR_DETALHE = 15
        self.TAM_CHAVE_CONTA = 13
        # ... outras constantes se mantêm iguais ao somador

    def replace_at(self, original, start, length, new_text):
        new_text = str(new_text).zfill(length)
        return original[:start] + new_text + original[start + length:]

    def separar(self, caminho_origem, pasta_saida):
        contas_vistas = set()
        timestamp = datetime.now().strftime("%H%M%S")
        
        path_ok = os.path.join(pasta_saida, f"CNAB_PARTE_I_UNICOS_{timestamp}.TXT")
        path_dup = os.path.join(pasta_saida, f"CNAB_PARTE_II_DUPLICADOS_{timestamp}.TXT")

        headers = [] # Para replicar nos dois arquivos
        results_summary = [] # Para a nossa "tabelinha" no front

        with open(caminho_origem, 'r') as f_in, \
             open(path_ok, 'w') as f_ok, \
             open(path_dup, 'w') as f_dup:

            lines = f_in.readlines()
            seq_ok = 0
            seq_dup = 0
            headers_gravados_dup = False
            mover_prox_b_para_dup = False

            for linha in lines:
                linha = linha.strip('\n')
                tipo = linha[7]

                if tipo != "3":
                    f_ok.write(linha + "\n")
                    if tipo in ["0", "1"]: headers.append(linha)
                    # No final do loop a gente trata os trailers
                else:
                    seg = linha[13]
                    if seg == "A":
                        conta = linha[29:29+self.TAM_CHAVE_CONTA].strip()
                        valor = int(linha[self.POS_VALOR_DETALHE:self.POS_VALOR_DETALHE+self.TAM_VALOR_DETALHE])
                        
                        if conta in contas_vistas:
                            # É DUPLICADO
                            if not headers_gravados_dup:
                                for h in headers: f_dup.write(h + "\n")
                                headers_gravados_dup = True
                            
                            seq_dup += 1
                            linha = linha[:8] + str(seq_dup).zfill(5) + linha[13:]
                            f_dup.write(linha + "\n")
                            mover_prox_b_para_dup = True
                            status = "Duplicado (Parte II)"
                        else:
                            # É ÚNICO
                            contas_vistas.add(conta)
                            seq_ok += 1
                            linha = linha[:8] + str(seq_ok).zfill(5) + linha[13:]
                            f_ok.write(linha + "\n")
                            mover_prox_b_para_dup = False
                            status = "Único (Parte I)"
                        
                        results_summary.append({"conta": conta, "valor": valor / 100, "status": status})

                    elif seg == "B":
                        if mover_prox_b_para_dup:
                            seq_dup += 1
                            linha = linha[:8] + str(seq_dup).zfill(5) + linha[13:]
                            f_dup.write(linha + "\n")
                        else:
                            seq_ok += 1
                            linha = linha[:8] + str(seq_ok).zfill(5) + linha[13:]
                            f_ok.write(linha + "\n")

            # Nota: Para simplificar o MVP, os trailers precisam ser recalculados aqui 
            # similar ao que fizemos no